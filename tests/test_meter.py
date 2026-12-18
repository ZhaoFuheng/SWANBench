"""The meter counts streamed and plain chat completions, Responses API calls and System One calls the same way."""

import json
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from swan_bench.meter import Meter


def test_streamed_usage_is_found_in_the_last_chunk():
    body = (b'data: {"choices":[{"delta":{"content":"x"}}]}\n\n'
            b'data: {"choices":[],"usage":{"prompt_tokens":100,"completion_tokens":10}}\n\ndata: [DONE]\n\n')
    assert Meter.usage_of(body) == {"prompt_tokens": 100, "completion_tokens": 10}
    assert Meter.usage_of(json.dumps({"usage": {"prompt_tokens": 3}}).encode()) == {"prompt_tokens": 3}


def test_a_stream_is_read_whatever_it_begins_with():
    """Server-sent events: a comment, an `id:` or a `retry:` field may come before the first `data:`; lines end
    with CR LF, LF or CR; an event's data may span lines. The usage is found in all of them."""
    usage = {"prompt_tokens": 1000, "completion_tokens": 40}
    first = 'data: ' + json.dumps({"choices": [{"delta": {"content": "yes"}}], "usage": None}) + "\n\n"
    last = 'data: ' + json.dumps({"choices": [], "usage": usage}) + "\n\ndata: [DONE]\n\n"
    plain = first + last
    streams = {"a keep-alive comment first": ": keep-alive\n\n" + plain, "an id first": "id: 1\n" + plain,
               "a retry first": "retry: 3000\n\n" + plain, "an event name first": "event: message\n" + plain,
               "a byte order mark first": "\ufeff" + plain, "blank lines first": "\n\n" + plain,
               "no space after the colon": plain.replace("data: ", "data:"),
               "CR LF line ends": plain.replace("\n", "\r\n"), "CR line ends": plain.replace("\n", "\r"),
               "comments between the events": first + ": ping\n\n" + last,
               "no blank line between the events": plain.replace("\n\n", "\n"),
               "data over several lines": first + "data: " + json.dumps({"choices": [], "usage": usage}, indent=1).replace("\n", "\ndata: ") + "\n\n"}
    for name, stream in streams.items():
        assert Meter.usage_of(stream.encode()) == usage, name
        assert Meter.price("gpt-5.6-luna", Meter.usage_of(stream.encode())) == Meter.price("gpt-5.6-luna", usage), name
    # a line separator inside a JSON string is no line end of the stream (the text of a Responses answer)
    completed = {"type": "response.completed", "response": {"output_text": "one\u2028two\x85three", "usage": RESPONSES_USAGE}}
    stream = ": ok\n\nevent: response.completed\ndata: " + json.dumps(completed, ensure_ascii=False) + "\n\n"
    assert Meter.usage_of(stream.encode())["prompt_tokens"] == 1000
    # no usage anywhere: nothing, and so no price
    for body in (first + "data: [DONE]\n\n", ": keep-alive\n\n", "", "not json", json.dumps({"choices": []}), "[1, 2]"):
        assert Meter.usage_of(body.encode()) == {}, body
        assert Meter.price("gpt-5.6-luna", Meter.usage_of(body.encode())) is None, body


def test_price_uses_cached_input_rate():
    usage = {"prompt_tokens": 1000, "prompt_tokens_details": {"cached_tokens": 500}, "completion_tokens": 100}
    assert abs(Meter.price("openai/gpt-5.6-luna", usage) - (500 * 2e-07 + 500 * 2e-08 + 100 * 1.2e-06)) < 1e-12
    assert Meter.price("unknown-model", usage) is None  # no listed price: not known, which is not zero
    assert Meter.price("unknown-model", {"prompt_tokens": 0, "completion_tokens": 0}) == 0.0  # no token, no cost
    assert Meter.price("gpt-5.6-luna", {}) is None  # no usage


def test_price_uses_the_cache_write_rate():
    """Cached and cache-write tokens are part of the prompt tokens; each of the three kinds has its own price."""
    usage = {"prompt_tokens": 1000, "prompt_tokens_details": {"cached_tokens": 300, "cache_write_tokens": 600},
             "completion_tokens": 100}
    assert abs(Meter.price("gpt-5.6-luna", usage) - (100 * 2e-07 + 300 * 2e-08 + 600 * 2.5e-07 + 100 * 1.2e-06)) < 1e-12
    # a streamed answer, which carries no cost header, is priced from the usage of its last chunk
    body = ("data: " + json.dumps({"choices": [], "usage": usage}) + "\n\ndata: [DONE]\n\n").encode()
    assert Meter.price("gpt-5.6-luna", Meter.usage_of(body)) == Meter.price("gpt-5.6-luna", usage)
    # the cost of an answer recorded with its cost header: 1,047 prompt tokens of which 1,044 written, 37 out
    recorded = {"prompt_tokens": 1047, "prompt_tokens_details": {"cached_tokens": 0, "cache_write_tokens": 1044},
                "completion_tokens": 37}
    assert abs(Meter.price("gpt-5.6-luna", recorded) - 0.000306) < 1e-12


def test_stub_meter_answers_and_counts():
    with Meter(None) as meter:
        req = urllib.request.Request(meter.url + "/v1/chat/completions", method="POST",
                                     data=json.dumps({"model": "m", "messages": [{"role": "user", "content": "hi"}]}).encode(),
                                     headers={"Content-Type": "application/json"})
        answer = json.load(urllib.request.urlopen(req))["choices"][0]["message"]["content"]
        assert answer in ("True", "False")
        assert meter.snapshot()["requests"] == 1
        meter.reset()
        assert meter.snapshot()["requests"] == 0


def test_unanswered_counts_the_texts_no_request_got_an_answer_for():
    # a lower bound on the calls without an answer: "flaky" below is one call that was retried, and would look the
    # same if it were two calls with the same text of which one failed for good (the harness therefore goes by errors)
    attempts = {}

    def responder(body):  # "flaky" fails once and then answers, "down" never answers
        text = body["messages"][0]["content"]
        attempts[text] = attempts.get(text, 0) + 1
        if text == "down" or (text == "flaky" and attempts[text] == 1):
            raise RuntimeError("no answer")
        return "True"

    def ask(meter, text):
        req = urllib.request.Request(meter.url + "/v1/chat/completions", method="POST",
                                     data=json.dumps({"model": "m", "messages": [{"role": "user", "content": text}]}).encode(),
                                     headers={"Content-Type": "application/json"})
        try:
            return urllib.request.urlopen(req).status
        except urllib.error.HTTPError as e:
            return e.code

    with Meter(None, responder=responder) as meter:
        assert [ask(meter, t) for t in ("fine", "flaky", "flaky", "down", "down")] == [200, 500, 200, 500, 500]
        counts = meter.snapshot()
        assert (counts["requests"], counts["errors"], counts["unanswered"]) == (5, 3, 1)  # only "down" for certain
        meter.reset()
        assert meter.snapshot()["unanswered"] == 0


def test_an_answer_that_cannot_be_priced_leaves_the_cost_unknown():
    """No cost header and no usage (or no listed price for the model): what the answer cost is not known, so
    neither is the cost of the question it belongs to. It is never counted as zero."""
    usage = {"prompt_tokens": 1000, "completion_tokens": 40}
    with_usage = "data: " + json.dumps({"choices": [], "usage": usage}) + "\n\ndata: [DONE]\n\n"
    answers = {"streamed": (with_usage, {}), "comment first": (": keep-alive\n\n" + with_usage, {}),
               "no usage": ('data: {"choices":[{"delta":{"content":"x"}}]}\n\ndata: [DONE]\n\n', {}),
               "plain, no usage": (json.dumps({"choices": []}), {}),
               "with its cost": (json.dumps({"choices": []}), {"x-litellm-response-cost": "0.5"}),
               "a cost that is no number": (json.dumps({"choices": [], "usage": usage}), {"x-litellm-response-cost": "n/a"})}

    class Upstream(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            request = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            body, headers = answers[request["messages"][0]["content"]]
            self.send_response(200)
            for k, v in headers.items():
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(body.encode())))
            self.end_headers()
            self.wfile.write(body.encode())

    def ask(meter, text, model="gpt-5.6-luna"):
        req = urllib.request.Request(meter.url + "/v1/chat/completions", method="POST",
                                     data=json.dumps({"model": model, "messages": [{"role": "user", "content": text}]}).encode(),
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req).read()
        return meter.snapshot()["cost_usd"], meter.unpriced

    upstream = ThreadingHTTPServer(("127.0.0.1", 0), Upstream)
    threading.Thread(target=upstream.serve_forever, daemon=True).start()
    one = round(1000 * 2e-07 + 40 * 1.2e-06, 6)
    try:
        with Meter(f"http://127.0.0.1:{upstream.server_address[1]}") as meter:
            assert ask(meter, "streamed") == (one, 0)
            assert ask(meter, "comment first") == (round(2 * one, 6), 0)  # priced like the same stream without it
            assert ask(meter, "with its cost") == (round(2 * one + 0.5, 6), 0)  # the header needs no usage
            assert ask(meter, "no usage") == (None, 1)
            assert ask(meter, "streamed") == (None, 1)  # the question's cost stays unknown
            counts = meter.snapshot()
            assert (counts["requests"], counts["errors"], counts["prompt_tokens"]) == (5, 0, 3000), counts
            meter.reset()
            assert ask(meter, "streamed") == (one, 0)
            for text, model in (("plain, no usage", "gpt-5.6-luna"), ("a cost that is no number", "gpt-5.6-luna"),
                                ("streamed", "a-model-with-no-listed-price")):
                meter.reset()
                assert ask(meter, text, model) == (None, 1), text
    finally:
        upstream.shutdown()
        upstream.server_close()


RESPONSES_USAGE = {"input_tokens": 1000, "input_tokens_details": {"cached_tokens": 500, "cache_write_tokens": 200},
                   "output_tokens": 100,
                   "output_tokens_details": {"reasoning_tokens": 40}, "total_tokens": 1100}


def test_responses_usage_is_folded_into_chat_counters():
    usage = Meter.usage_of(json.dumps({"object": "response", "usage": RESPONSES_USAGE}).encode())
    assert usage["prompt_tokens"] == 1000 and usage["completion_tokens"] == 100
    assert usage["prompt_tokens_details"] == {"cached_tokens": 500, "cache_write_tokens": 200}
    assert usage["completion_tokens_details"]["reasoning_tokens"] == 40
    # priced like the same chat completion
    chat = {"prompt_tokens": 1000, "prompt_tokens_details": {"cached_tokens": 500, "cache_write_tokens": 200},
            "completion_tokens": 100}
    assert Meter.price("gpt-5.6-luna", usage) == Meter.price("gpt-5.6-luna", chat)


def test_streamed_responses_usage_comes_from_the_completed_event():
    body = (b'event: response.output_text.delta\ndata: {"type":"response.output_text.delta","delta":"x"}\n\n'
            b'event: response.completed\ndata: ' + json.dumps({"type": "response.completed",
                                                              "response": {"usage": RESPONSES_USAGE}}).encode()
            + b"\n\n")
    assert Meter.usage_of(body)["prompt_tokens"] == 1000


def _post(url: str, body: dict) -> dict:
    req = urllib.request.Request(url, method="POST", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))


def test_stub_meter_answers_responses_requests_and_counts_them():
    body = {"model": "m", "instructions": "answer", "input": [{"role": "user", "content": "hi"}], "store": False}
    with Meter(None) as meter:
        answer = _post(meter.url + "/v1/responses", body)
        assert answer["object"] == "response"
        assert answer["output"][0]["content"][0]["text"] in ("True", "False")
        assert meter.snapshot()["requests"] == 1
        # the stub answers a Responses request exactly as it answers the same chat completion
        chat = {"model": "m", "messages": [{"role": "system", "content": "answer"}, {"role": "user", "content": "hi"}]}
        assert _post(meter.url + "/v1/chat/completions", chat)["choices"][0]["message"]["content"] == \
            answer["output"][0]["content"][0]["text"]
        # a forwarded Responses call is metered like a forwarded chat completion
        with Meter(None) as upstream, Meter(upstream.url) as forwarder:
            _post(forwarder.url + "/v1/responses", body)
            _post(forwarder.url + "/v1/chat/completions", chat)
            assert forwarder.snapshot()["requests"] == 2 and forwarder.snapshot()["errors"] == 0


def test_snapshot_waits_for_a_request_still_in_flight():
    # a system can return its rows while one of its requests is still being answered (a hedge, an asynchronous
    # straggler): the snapshot taken right then must still carry that request, not the next question's
    def slow(body):
        time.sleep(0.5)
        return "True"

    with Meter(None, responder=slow) as meter:
        req = urllib.request.Request(meter.url + "/v1/chat/completions", method="POST",
                                     data=json.dumps({"model": "m", "messages": [{"role": "user", "content": "hi"}]}).encode(),
                                     headers={"Content-Type": "application/json"})
        t = threading.Thread(target=lambda: urllib.request.urlopen(req).read())
        t.start()
        time.sleep(0.1)  # the request is in flight
        assert meter.snapshot()["requests"] == 1
        t.join()
        meter.reset()
        assert meter.snapshot()["requests"] == 0


SYSTEM_ONE_ANSWER = {"model": "jev-1.14.0", "answers": {"q": {"type": "noul", "probability": 0.9}},
                     "usage": {"input_tokens": 100000, "output_tokens": 17}}


def test_system_one_calls_are_metered_and_priced():
    # SWAN-AISQL under SET ai_typesafe sends ai_filter / ai_classify to TypeSafe's /v1/systemone. Each is one
    # request; no cost header comes back, so the input tokens are priced at the System One rate (output is free)
    usage = Meter.usage_of(json.dumps(SYSTEM_ONE_ANSWER).encode())
    assert usage["prompt_tokens"] == 100000 and usage["completion_tokens"] == 17
    assert abs(Meter.price("jev-latest", usage) - 100000 * 4.2e-08) < 1e-12

    class SystemOne(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            self.rfile.read(int(self.headers.get("Content-Length", 0)))
            body = json.dumps(SYSTEM_ONE_ANSWER).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    upstream = ThreadingHTTPServer(("127.0.0.1", 0), SystemOne)
    threading.Thread(target=upstream.serve_forever, daemon=True).start()
    try:
        with Meter(f"http://127.0.0.1:{upstream.server_address[1]}") as meter:
            answer = _post(meter.url + "/v1/systemone", {"model": "jev-latest", "state": "s", "questions": "{}"})
            assert answer["answers"]["q"]["probability"] == 0.9
            counts = meter.snapshot()
            assert counts["requests"] == 1 and counts["errors"] == 0
            assert counts["prompt_tokens"] == 100000 and counts["completion_tokens"] == 17
            assert counts["cost_usd"] == 0.0042
    finally:
        upstream.shutdown()
        upstream.server_close()


def test_aisql_routes_system_one_calls_through_the_meter():
    from swan_bench.systems.aisql import AISQLSystem

    binary = sys.executable  # any existing file: the preamble is built without running it
    plain = AISQLSystem("gpt-5.6-luna", "http://meter", duckdb_bin=binary, settings={"ai_concurrency": 20})
    assert "ai_typesafe" not in plain._preamble()
    jev = AISQLSystem("gpt-5.6-luna", "http://meter", duckdb_bin=binary, settings={"ai_typesafe": "filter,classify"})
    assert "SET ai_typesafe = 'filter,classify';" in jev._preamble()
    assert "SET ai_typesafe_endpoint = 'http://meter';" in jev._preamble()
    own = AISQLSystem("gpt-5.6-luna", "http://meter", duckdb_bin=binary,
                      settings={"ai_typesafe": "filter", "ai_typesafe_endpoint": "http://elsewhere"})
    assert "http://meter';" not in own._preamble().split("ai_typesafe_endpoint")[1]
