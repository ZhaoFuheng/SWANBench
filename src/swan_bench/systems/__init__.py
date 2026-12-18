"""The systems under test. Each runs its own query for the question (`queries/<system>/<qid>.*`) on the MASKED
database and returns rows: SWAN-AISQL the AISQL query as written; BlendSQL, LOTUS, PLOP, ThalamusDB, Palimpzest
and Sema the query written from it for their dialect (`swan-bench translate`). No adapter translates anything.

A system is a class with a `name` (its directory under `runs/` and under `queries/`, unless `queries` names
another), a constructor taking the model name, the OpenAI-compatible endpoint the runner hands it (the meter)
and keyword options (`api_key`, `concurrency`, and the system's own), and `execute(question, query) ->
list[tuple]`, where `query` is the text of the system's file. Optionally:

- `prepare(question, query)`: everything the question needs before its query can start (a database conversion,
  an engine, a loaded program). The harness calls it before the latency clock starts (`harness.timed`).
- `seconds`: set by `execute` when the system times the query itself, in a process of its own; otherwise the
  harness times `execute`.
- `close()`, and `last_usage() -> dict` (the system's own accounting of the query it just ran).
"""

SYSTEMS = ("blendsql", "lotus", "aisql", "plop", "thalamusdb", "palimpzest", "sema")


def load_system(name: str):
    if name == "blendsql":
        from .blendsql import BlendSQLSystem
        return BlendSQLSystem
    if name == "lotus":
        from .lotus import LotusSystem
        return LotusSystem
    if name == "aisql":
        from .aisql import AISQLSystem
        return AISQLSystem
    if name == "plop":
        from .plop import PLOPSystem
        return PLOPSystem
    if name == "thalamusdb":
        from .thalamusdb import ThalamusDBSystem
        return ThalamusDBSystem
    if name == "palimpzest":
        from .palimpzest import PalimpzestSystem
        return PalimpzestSystem
    if name == "sema":
        from .sema import SemaSystem
        return SemaSystem
    raise ValueError(f"unknown system {name!r}; expected one of {', '.join(SYSTEMS)}")
