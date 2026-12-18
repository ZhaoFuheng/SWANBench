"""Write each system's query files (`queries/<system>/`) from the AISQL queries.

This is the authoring step. Running a question reads the system's own file and translates nothing: a query is
translated once, here, and what was written is checked in and is what runs. `swan-bench translate` rewrites the
files after an AISQL query changes; `swan-bench translate --check` (and the test suite) says whether the files
on disk are what the translators write today.

A system whose dialect cannot express a question has no file for it, and the harness counts the question as
unsupported for that system.
"""

import sqlite3

from . import paths
from .aisql import Unsupported
from .data import load_query, load_questions, query_path

#: the systems whose queries are written from the AISQL query (SWAN-AISQL runs `queries/aisql/` as written)
TRANSLATED = ("blendsql", "plop", "sema", "thalamusdb", "lotus", "palimpzest")


def _quote(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def database_labels(db: str):
    """`resolve(table, column)`: the labels a classification reads from the masked database, sorted."""
    source = paths.require_database(db, masked=True)

    def resolve(table: str, column: str) -> list[str]:
        con = sqlite3.connect(f"file:{source}?mode=ro", uri=True)
        try:
            return [str(r[0]) for r in con.execute(
                f"SELECT DISTINCT {_quote(column)} FROM {_quote(table)} WHERE {_quote(column)} IS NOT NULL ORDER BY 1")]
        finally:
            con.close()
    return resolve


def translate(system: str, question, query: str) -> str | None:
    """The text of `queries/<system>/<qid>.*` for a question's AISQL query; None when the dialect cannot express it."""
    sql = query.strip().rstrip(";")
    try:
        if system == "blendsql":
            from .translate_blendsql import to_blendsql
            text = to_blendsql(query)
        elif system == "plop":
            from .translate_plop import to_plop
            text = to_plop(sql)
        elif system == "sema":
            from .translate_sema import to_sema
            text = to_sema(sql, database_labels(question.db))
        elif system == "thalamusdb":
            from .translate_thalamusdb import to_thalamusdb
            text = to_thalamusdb(sql)
        elif system in ("lotus", "palimpzest"):
            from .compile_program import to_program
            text = to_program(query, paths.require_database(question.db, masked=True), system, question.qid)
        else:
            raise ValueError(f"no translation for {system!r}; expected one of {', '.join(TRANSLATED)}")
    except Unsupported:
        return None
    return text.rstrip("\n") + "\n"


def write(systems=TRANSLATED, check: bool = False) -> dict[str, list[str]]:
    """Write every question's file for `systems`. Returns, per system, the files that changed (or, with `check`,
    the files that differ from what would be written; nothing is written)."""
    changed: dict[str, list[str]] = {}
    for system in systems:
        changed[system] = []
        for q in load_questions():
            path = query_path(system, q.qid)
            text = translate(system, q, load_query("aisql", q.qid))
            old = path.read_text() if path.is_file() else None
            if old == text:
                continue
            changed[system].append(str(path.relative_to(paths.ROOT)))
            if check:
                continue
            if text is None:
                path.unlink()
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
    return changed
