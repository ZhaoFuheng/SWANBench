"""BlendSQL (0.1.x): runs the question's BlendSQL query (`queries/blendsql/`).

BlendSQL's prompts are sent as it writes them: its LLMMap prompt carries one built-in example ("Is this city
in the California Bay Area? ... True").

Needs the extra: `uv sync --extra blendsql`.
"""

import os

from .. import paths


class BlendSQLSystem:
    name = "blendsql"

    def __init__(self, model: str, endpoint: str | None, api_key: str | None = None, concurrency: int = 20, **_):
        # BlendSQL's in-flight request limit (its default is 32); the same 20 as the other systems
        os.environ["BLENDSQL_ASYNC_LIMIT"] = str(concurrency)
        try:
            from blendsql import BlendSQL
            from blendsql.ingredients import LLMJoin, LLMMap, LLMQA
            from blendsql.models import OpenAI
        except ImportError as ex:
            raise SystemExit("BlendSQL is not installed: run `uv sync --extra blendsql`") from ex
        base_url = endpoint.rstrip("/") + "/v1" if endpoint else None

        self._engine = BlendSQL
        self.llm = OpenAI(model, api_key=api_key or "unused", base_url=base_url)
        self.ingredients = {LLMMap, LLMQA, LLMJoin}

    def prepare(self, question, query: str) -> None:
        # a fresh engine per query: an engine keeps the temporary tables of the queries it ran, and a later
        # query with a CTE of the same name would read them
        masked = str(paths.require_database(question.db, masked=True))
        self._ready = (question.qid, self._engine(masked, model=self.llm, ingredients=self.ingredients))

    def execute(self, question, query: str) -> list[tuple]:
        if getattr(self, "_ready", (None,))[0] != question.qid:
            self.prepare(question, query)
        engine, self._ready = self._ready[1], (None, None)
        smoothie = engine.execute(query.strip())
        return [tuple(r) for r in smoothie.pl().iter_rows()]
