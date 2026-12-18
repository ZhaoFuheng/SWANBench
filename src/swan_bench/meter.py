"""A local forwarder that meters the LLM traffic of the system under test.

Every system talks to an OpenAI-compatible endpoint. The runner points the system at a `Meter` instead,
which forwards each request to the real endpoint and counts it the same way for every system: requests,
tokens (from the response's `usage`) and cost (from litellm's `x-litellm-response-cost` header, which the
SWAN-AISQL cache proxy replays on a cache hit). Both OpenAI envelopes count: a chat completion
(`/chat/completions`) and a Responses API call (`/responses`, which SWAN-AISQL uses for its prefix-cache
writes and warm reads). A Responses `usage` (input_tokens, output_tokens, input_tokens_details.cached_tokens,
output_tokens_details.reasoning_tokens) is folded into the chat-completion counters, so a system's totals
do not depend on which envelope it chose. A streamed response carries no cost header: its cost is
priced from the token usage in its last chunk with `PRICES`, the provider's list prices, which are also the
ones behind the header: input, cached input, cache-write and output tokens each have their own. A TypeSafe System One
call (`/systemone`, which SWAN-AISQL sends for `ai_filter` / `ai_classify` under `SET ai_typesafe`) counts as a
request too: its `usage` has the Responses shape and it carries no cost header, so it is priced with `PRICES`.
An answer that can be priced neither way (no cost header, and no usage in its body or no listed price for its
model) has a cost nobody knows: the counters then give `cost_usd` as None, never a sum that leaves it out.
The runner reads and resets the counters around each query. `errors` counts every failed attempt, including one
the system then retried successfully; `unanswered` counts the request bodies no attempt of which succeeded, which
certainly got no answer. That is a lower bound: when two calls send the same body, one that failed for good cannot
be told on the wire from one that was retried, so a result that must not rest on a missing answer has to treat any
failed attempt as one (the harness does, for a system that fills in a default of its own).

With `upstream=None` the meter answers every chat or Responses request itself with a deterministic 'True'
or 'False'.
That checks that a system's queries parse and run without any model.
"""

import hashlib
import json
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

COST_HEADER = "x-litellm-response-cost"
_DROP_REQUEST_HEADERS = {"host", "content-length", "connection", "accept-encoding"}
_KEEP_RESPONSE_HEADERS = ("Content-Type", COST_HEADER)

#: USD per token: (input, cached input, cache write, output), the provider's list prices, as in litellm's model
#: cost map. jev-latest is TypeSafe's System One model: input tokens only, at the price the SWAN-AISQL cache proxy
#: books for a recorded call
PRICES = {"gpt-5.6-luna": (2e-07, 2e-08, 2.5e-07, 1.2e-06), "jev-latest": (4.2e-08, 4.2e-08, 4.2e-08, 0.0)}

COUNTERS = ("requests", "errors", "prompt_tokens", "completion_tokens", "reasoning_tokens", "cost_usd")

#: paths whose POSTs are LLM calls (both OpenAI envelopes, and a TypeSafe System One call); embeddings and
#: anything else are not metered
METERED_PATHS = ("/chat/completions", "/responses", "/systemone")


def is_responses_request(body: dict) -> bool:
    """A Responses API body (`input`/`instructions`) rather than a chat completion (`messages`)."""
    return isinstance(body, dict) and "input" in body and "messages" not in body


def responses_request_as_chat(body: dict) -> dict:
    """The chat-completion body of a Responses request: instructions become the system message, the input
    items (role/content, or a bare string) the messages. A content array passes through unchanged."""
    messages = []
    if body.get("instructions"):
        messages.append({"role": "system", "content": body["instructions"]})
    items = body.get("input") or []
    if isinstance(items, str):
        items = [{"role": "user", "content": items}]
    for item in items:
        if isinstance(item, dict) and "role" in item:
            messages.append({"role": item["role"], "content": item.get("content", "")})
    chat = {k: v for k, v in body.items() if k not in ("input", "instructions", "text", "store", "reasoning",
                                                       "prompt_cache_options")}
    chat["messages"] = messages
    return chat


def chat_completion_as_responses(completion: dict) -> dict:
    """A chat completion as the Responses body the same request would have received."""
    text = completion["choices"][0]["message"]["content"]
    u = completion.get("usage") or {}
    return {"id": completion.get("id", "stub"), "object": "response", "created_at": completion.get("created"),
            "model": completion.get("model"), "status": "completed",
            "output": [{"type": "message", "role": "assistant", "status": "completed",
                        "content": [{"type": "output_text", "text": text, "annotations": []}]}],
            "usage": {"input_tokens": u.get("prompt_tokens", 0), "output_tokens": u.get("completion_tokens", 0),
                      "total_tokens": u.get("total_tokens", 0),
                      "input_tokens_details": {"cached_tokens": 0}, "output_tokens_details": {"reasoning_tokens": 0}}}


def _stub_completion(body: dict, responder=None) -> dict:
    if is_responses_request(body):
        body = responses_request_as_chat(body)
    if responder is not None:
        answer = responder(body)
    else:
        text = json.dumps(body.get("messages", ""), sort_keys=True)
        answer = "True" if hashlib.sha256(text.encode()).digest()[0] % 2 == 0 else "False"
    return {
        "id": "stub", "object": "chat.completion", "created": int(time.time()), "model": body.get("model", "stub"),
        "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": answer}}],
        "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
    }


def sse_data(text: str):
    """The data of each event of a server-sent event stream, in order. A line is a field (`data:`, `event:`,
    `id:`, `retry:`) or, when it begins with a colon, a comment; an event ends at a blank line, and its `data:`
    lines are one value, joined by newlines. Every event is read, whatever the stream begins with: a keep-alive
    comment or an `id:` before the first `data:` is as valid a start as the `data:` itself. Lines end as the
    format says (CR LF, LF or CR) and nowhere else, so a line separator inside a JSON string breaks nothing."""
    data: list[str] = []
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = line.strip(" \t")
        if not line:
            if data:
                yield data
                data = []
        elif line.startswith("data:"):
            data.append(line[5:].strip(" \t"))
    if data:
        yield data


def _as_stream(completion: dict) -> bytes:
    """A completion as server-sent events, for clients that ask for a stream (BlendSQL)."""
    base = {k: completion[k] for k in ("id", "created", "model")} | {"object": "chat.completion.chunk"}
    content = completion["choices"][0]["message"]["content"]
    chunks = [base | {"choices": [{"index": 0, "delta": {"role": "assistant", "content": content}}]},
              base | {"choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]},
              base | {"choices": [], "usage": completion["usage"]}]
    return b"".join(b"data: " + json.dumps(c).encode() + b"\n\n" for c in chunks) + b"data: [DONE]\n\n"


class _Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 1024  # the listen backlog: a system may open hundreds of connections at once


class Meter:
    def __init__(self, upstream: str | None, timeout: float = 900.0, responder=None):
        """`responder(body) -> content`: with no upstream, answers chat requests (e.g. the shadow model);
        without one, the stub answers 'True' or 'False'."""
        self.upstream = upstream.rstrip("/") if upstream else None
        self.responder = responder
        self.timeout = timeout
        self._lock = threading.Lock()
        self._drained = threading.Condition(self._lock)
        self._in_flight = 0  # requests received and not yet recorded
        self._counts = dict.fromkeys(COUNTERS, 0)
        self._answered, self._failed = set(), set()  # digests of the request bodies that got / were refused an answer
        self._unpriced = 0  # answers with no cost header and no usage (or model) the price list covers
        self._server = _Server(("127.0.0.1", 0), self._handler())
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self._server.server_address[1]}"

    def __enter__(self) -> "Meter":
        self._thread.start()
        return self

    def __exit__(self, *exc) -> None:
        self._server.shutdown()
        self._server.server_close()

    def _wait_drained(self) -> None:
        # A system returns its rows while a request of its can still be in flight (a hedge, an asynchronous
        # straggler); its usage must land in THIS question's counters, not the next one's or nowhere. Waits
        # as long as the proxy would for the response itself.
        deadline = time.time() + self.timeout
        while self._in_flight > 0:
            remaining = deadline - time.time()
            if remaining <= 0:
                break
            self._drained.wait(remaining)

    def reset(self) -> None:
        with self._lock:
            self._wait_drained()
            self._counts = dict.fromkeys(COUNTERS, 0)
            self._answered, self._failed = set(), set()
            self._unpriced = 0

    def snapshot(self) -> dict:
        """The counters since the last reset. `cost_usd` is None when an answer among them could not be priced
        (`unpriced` says how many): the sum of the others would be a cost that is too low."""
        with self._lock:
            self._wait_drained()
            counts = dict(self._counts)
            counts["unanswered"] = len(self._failed - self._answered)
            unpriced = self._unpriced
        counts["cost_usd"] = None if unpriced else round(counts["cost_usd"], 6)
        return counts

    @property
    def unpriced(self) -> int:
        """The answers since the last reset whose cost is not known: no cost header came with them, and their
        body has no usage or their model no listed price."""
        with self._lock:
            return self._unpriced

    def upstream_misses(self) -> int | None:
        """Cache misses so far at the upstream, when it is the SWAN-AISQL cache proxy (else None)."""
        if not self.upstream:
            return None
        try:
            with urllib.request.urlopen(self.upstream + "/cache/stats", timeout=10) as r:
                return int(json.load(r)["misses"])
        except Exception:  # noqa: BLE001 -- not a cache proxy
            return None

    @staticmethod
    def normalize_usage(usage: dict) -> dict:
        """A Responses API `usage` in chat-completion terms (prompt/completion tokens, cached and reasoning
        details); a chat-completion usage passes through unchanged."""
        if not isinstance(usage, dict) or "input_tokens" not in usage:
            return usage if isinstance(usage, dict) else {}
        in_det = usage.get("input_tokens_details") or {}
        out_det = usage.get("output_tokens_details") or {}
        return {"prompt_tokens": usage.get("input_tokens") or 0, "completion_tokens": usage.get("output_tokens") or 0,
                "total_tokens": usage.get("total_tokens") or 0,
                "prompt_tokens_details": {"cached_tokens": in_det.get("cached_tokens") or 0,
                                          "cache_write_tokens": in_det.get("cache_write_tokens") or 0},
                "completion_tokens_details": {"reasoning_tokens": out_det.get("reasoning_tokens") or 0}}

    @staticmethod
    def _usage_in(obj) -> dict:
        """The usage carried by one JSON body or stream event: a completion's `usage`, or the `usage` of the
        `response` inside a Responses stream event (response.completed)."""
        if not isinstance(obj, dict):
            return {}
        usage = obj.get("usage")
        if not usage and isinstance(obj.get("response"), dict):
            usage = obj["response"].get("usage")
        return usage if isinstance(usage, dict) else {}

    @classmethod
    def usage_of(cls, body: bytes) -> dict:
        """The `usage` of a chat completion or Responses call, plain or streamed (server-sent events; usage in
        the last chunk or the response.completed event), in chat-completion terms; {} when the body has none."""
        text = body.decode("utf-8", "replace").lstrip("\ufeff \t\r\n")
        if text.startswith("{"):
            try:
                return cls.normalize_usage(cls._usage_in(json.loads(text)))
            except ValueError:
                return {}
        usage = {}
        for lines in sse_data(text):
            # one JSON value per event; a stream that puts an event on each line without the blank line between
            # them is read line by line
            for piece in (["\n".join(lines)] if len(lines) == 1 else ["\n".join(lines)] + lines):
                if '"usage"' not in piece:
                    continue
                try:
                    usage = cls._usage_in(json.loads(piece)) or usage
                except ValueError:
                    pass
        return cls.normalize_usage(usage)

    @staticmethod
    def price(model: str, usage: dict) -> float | None:
        """USD of one answer's `usage` at the list prices of `model`; None when it cannot be priced: the usage
        has no count of prompt tokens (an answer that carried no usage), or the model no listed price. A usage
        of no tokens costs nothing at any price (the answers the meter gives itself, with no upstream)."""
        if usage.get("prompt_tokens") is None:
            return None
        if not usage["prompt_tokens"] and not usage.get("completion_tokens"):
            return 0.0
        prices = PRICES.get(model.split("/")[-1])
        if not prices:
            return None
        details = usage.get("prompt_tokens_details") or {}
        cached, written = details.get("cached_tokens") or 0, details.get("cache_write_tokens") or 0
        prompt = usage.get("prompt_tokens") or 0   # cached and cache-write tokens are part of it
        return ((prompt - cached - written) * prices[0] + cached * prices[1] + written * prices[2]
                + (usage.get("completion_tokens") or 0) * prices[3])

    def _record(self, status: int, body: bytes, headers: dict, model: str, request: bytes = b"") -> None:
        usage = self.usage_of(body)
        details = usage.get("completion_tokens_details") or {}
        cost = None
        if 200 <= status < 300:
            try:
                cost = float(headers[COST_HEADER]) if headers.get(COST_HEADER) else self.price(model, usage)
            except ValueError:
                pass  # a cost header that is no number: not known
        digest = hashlib.sha256(request).digest()[:16]
        with self._lock:
            self._counts["requests"] += 1
            if not 200 <= status < 300:
                self._counts["errors"] += 1
                self._failed.add(digest)
                return
            self._answered.add(digest)
            self._counts["prompt_tokens"] += usage.get("prompt_tokens") or 0
            self._counts["completion_tokens"] += usage.get("completion_tokens") or 0
            self._counts["reasoning_tokens"] += details.get("reasoning_tokens") or 0
            if cost is None:
                self._unpriced += 1
            else:
                self._counts["cost_usd"] += cost

    def _handler(self):
        meter = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def _reply(self, status: int, body: bytes, headers: dict) -> None:
                self.send_response(status)
                for k, v in headers.items():
                    self.send_header(k, v)
                self.send_header("Content-Length", str(len(body)))
                try:
                    self.end_headers()
                    self.wfile.write(body)
                except (BrokenPipeError, ConnectionResetError):
                    pass  # the client gave up on this request (e.g. SWAN-AISQL's hedged duplicate lost the race)

            def _forward(self, method: str, raw: bytes | None):
                req = urllib.request.Request(meter.upstream + self.path, data=raw, method=method)
                for k, v in self.headers.items():
                    if k.lower() not in _DROP_REQUEST_HEADERS:
                        req.add_header(k, v)
                try:
                    with urllib.request.urlopen(req, timeout=meter.timeout) as r:
                        return r.status, r.read(), dict(r.headers.items())
                except urllib.error.HTTPError as e:
                    return e.code, e.read(), dict((e.headers or {}).items())
                except Exception as e:  # noqa: BLE001 -- upstream unreachable
                    return 502, json.dumps({"error": {"message": f"meter: {e}"}}).encode(), {}

            def do_GET(self):
                if meter.upstream is None:
                    return self._reply(404, b"{}", {"Content-Type": "application/json"})
                status, body, headers = self._forward("GET", None)
                self._reply(status, body, {k: headers[k] for k in _KEEP_RESPONSE_HEADERS if k in headers})

            def do_POST(self):
                metered = self.path.split("?")[0].endswith(METERED_PATHS)
                if metered:
                    with meter._lock:
                        meter._in_flight += 1
                try:
                    self._post(metered)
                finally:
                    if metered:
                        with meter._lock:
                            meter._in_flight -= 1
                            meter._drained.notify_all()

            def _post(self, metered: bool):
                raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
                if meter.upstream is None:
                    request = json.loads(raw or b"{}")
                    status, headers = 200, {"Content-Type": "application/json"}
                    try:
                        completion = _stub_completion(request, meter.responder)
                    except Exception as ex:  # noqa: BLE001 -- a responder bug is an HTTP 500 (a failed request), not a dead thread
                        status = 500
                        body = json.dumps({"error": {"message": f"responder: {type(ex).__name__}: {ex}"}}).encode()
                    else:
                        if is_responses_request(request):
                            body = json.dumps(chat_completion_as_responses(completion)).encode()
                        elif request.get("stream"):
                            body, headers = _as_stream(completion), {"Content-Type": "text/event-stream"}
                        else:
                            body = json.dumps(completion).encode()
                else:
                    status, body, headers = self._forward("POST", raw)
                    headers = {k: headers[k] for k in _KEEP_RESPONSE_HEADERS if k in headers}
                if metered:
                    try:
                        model = json.loads(raw or b"{}").get("model") or ""
                    except ValueError:
                        model = ""
                    meter._record(status, body, headers, model, raw or b"")
                self._reply(status, body, headers)

        return Handler
