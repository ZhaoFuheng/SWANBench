"""LOTUS: semantic operators on pandas DataFrames. Runs the question's LOTUS program (`queries/lotus/`), which
follows the AISQL query's written order (`program.py` is what a program runs on).

Every LLM call goes through LOTUS's operators (`sem_filter`, `sem_map`, `sem_agg`). LOTUS's in-process cache
is on (its own `enable_cache` setting) and emptied before each question: the benchmark rule is that one
query's answers never serve another, and that cache has no query boundary of its own. Cross-run reuse is
the cache proxy's job, which still reports the recorded cost and latency. `LOTUS_CACHE=0` turns LOTUS's
cache off, as in every run before 2026-11-19; `LOTUS_CACHE_SIZE` sets the entries it holds (default
1,000,000, so that it holds a whole question; LOTUS's own default keeps the last 1,024 answers).

Needs the extra: `uv sync --extra lotus`. Prompt rendering depends on set order, so the runner pins
PYTHONHASHSEED=0 to keep the prompts, and so the proxy's cache keys, stable across runs.
"""

import os

from .. import paths


class LotusSystem:
    name = "lotus"

    def __init__(self, model: str, endpoint: str | None, concurrency: int = 20, api_key: str | None = None, **_):
        try:
            import lotus
            from lotus.models import LM
        except ImportError as ex:
            raise SystemExit("LOTUS is not installed: run `uv sync --extra lotus`") from ex
        lotus.settings.configure(enable_cache=os.environ.get("LOTUS_CACHE", "1") != "0")
        self.cache_size = int(os.environ.get("LOTUS_CACHE_SIZE", "1000000"))
        # litellm needs the provider; the request body still carries the bare model name
        lm_model = model if "/" in model else f"openai/{model}"
        kwargs = {"api_base": endpoint.rstrip("/") + "/v1"} if endpoint else {}
        self.lm = LM(model=lm_model, api_key=api_key or "unused", max_batch_size=concurrency, **kwargs)
        lotus.settings.configure(lm=self.lm)

    def prepare(self, question, query: str) -> None:
        from ..program import Database, LotusOps, load_program

        self.lm.reset_cache(self.cache_size)  # query-scoped: an earlier question's answers never serve this one
        self._ready = (question.qid, load_program(query, f"queries/lotus/{question.qid}.py"),
                       Database(paths.require_database(question.db, masked=True), LotusOps()))

    def execute(self, question, query: str) -> list[tuple]:
        from ..program import rows_of

        if getattr(self, "_ready", (None,))[0] != question.qid:
            self.prepare(question, query)
        (_, run, db), self._ready = self._ready, (None, None, None)
        try:
            return rows_of(run(db))
        finally:
            db.close()
