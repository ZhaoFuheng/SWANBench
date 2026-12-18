"""The Palimpzest system hands each AI call to its server as one semantic-operator request and reads the answers back."""

import json
import os
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from swan_bench import palimpzest_ops_server as server
from swan_bench.systems import load_system
from swan_bench.systems.palimpzest import DEFAULT_PYTHON, PalimpzestOps, PalimpzestSystem


class FakeProc:
    """Stands in for the Palimpzest server: records requests, answers from a script."""

    def __init__(self, answers):
        self.requests, self.answers = [], answers
        self.stdin, self.stdout = self, self

    def write(self, line):
        self.requests.append(json.loads(line))

    def flush(self):
        pass

    def readline(self):
        return json.dumps(self.answers[len(self.requests) - 1]) + "\n"

    def close(self):
        pass

    def wait(self, timeout=None):
        pass


def _ops(answers):
    ops = PalimpzestOps.__new__(PalimpzestOps)
    ops.proc = FakeProc(answers)
    return ops


def test_registered():
    assert load_system("palimpzest") is PalimpzestSystem


def test_filter_request_and_answers():
    ops = _ops([{"answers": [True, False]}])
    assert ops.filter("Is it big?", "name", ["a", "b"]) == [True, False]
    assert ops.proc.requests == [{"op": "filter", "name": "name", "question": "Is it big?", "values": ["a", "b"]}]


def test_classify_carries_labels_and_complete_the_suffix():
    ops = _ops([{"answers": ["red"]}, {"answers": ["7"]}])
    assert ops.classify("Which colour?", "name", ["red", "blue"], ["x"]) == ["red"]
    assert ops.proc.requests[0]["labels"] == ["red", "blue"]
    assert ops.complete("How many?", "name", " Answer with the number only.", ["x"]) == ["7"]
    assert ops.proc.requests[1]["suffix"] == " Answer with the number only."


def test_server_error_becomes_the_query_error():
    ops = _ops([{"error": "ValueError: boom"}])
    with pytest.raises(RuntimeError, match="boom"):
        ops.filter("Q?", "name", ["x"])


# ---- the real server: one request per operator, answered through Palimpzest's own prompts ----
def _palimpzest_python():
    python = os.environ.get("SWAN_PALIMPZEST_PYTHON") or str(DEFAULT_PYTHON)
    return python if Path(python).exists() else None


class _Model(BaseHTTPRequestHandler):
    """Stands in for the model: keeps every request, answers in the form Palimpzest reads."""

    def log_message(self, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(body)
        asked = json.dumps([m for m in body["messages"] if m["role"] == "user"])
        answer = "TRUE\n---" if "FILTER CONDITION" in asked else '{"answer": "x"}\n---'
        data = json.dumps({"id": "x", "object": "chat.completion", "created": 0, "model": body["model"],
                           "choices": [{"index": 0, "finish_reason": "stop",
                                        "message": {"role": "assistant", "content": answer}}],
                           "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


@pytest.mark.slow
def test_the_real_server_answers_every_operator():
    python = _palimpzest_python()
    if python is None:
        pytest.skip("needs Palimpzest's interpreter (scripts/setup_palimpzest.sh)")
    model = ThreadingHTTPServer(("127.0.0.1", 0), _Model)
    model.requests = []
    threading.Thread(target=model.serve_forever, daemon=True).start()
    proc = subprocess.Popen([python, server.__file__, "stub-model", f"http://127.0.0.1:{model.server_address[1]}", "2"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                            env={**os.environ, "OPENAI_API_KEY": "unused", "PYTHONHASHSEED": "0"})
    try:
        assert json.loads(proc.stdout.readline()) == {"ready": True}
        asked = [{"op": "filter", "name": "text", "question": "The row names a superhero.", "values": ["Batman", "a pencil"]},
                 {"op": "complete", "name": "text", "question": "Name the country.", "suffix": " One word.", "values": ["Paris"]},
                 {"op": "classify", "name": "text", "question": "Which kind?", "labels": ["a", "b"], "values": ["thing"]},
                 {"op": "agg", "name": "text", "instruction": "Summarise.", "values": ["one", "two"]}]
        for request in asked:
            proc.stdin.write(json.dumps(request) + "\n")
            proc.stdin.flush()
            assert "answers" in json.loads(proc.stdout.readline()), request
    finally:
        proc.stdin.close()
        proc.wait(timeout=60)
        model.shutdown()
    assert len(model.requests) == 5  # two filter rows, one row each for the two maps, one aggregate
    for body in model.requests:
        system = [m for m in body["messages"] if m["role"] == "system"]
        assert len(system) == 1 and system[0]["content"].startswith("You are a helpful assistant whose job is to ")
