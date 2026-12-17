"""Every system's checked-in queries (`queries/<system>/`) are what its translator writes from the AISQL query
today, and running a question translates nothing."""

import ast
import inspect

import pytest

from swan_bench import paths
from swan_bench.data import has_query, load_query, load_questions, query_path
from swan_bench.translate import TRANSLATED, translate

QUESTIONS = load_questions()
#: these translations read nothing but the query text; the others also read the masked database's schema or labels
TEXT_ONLY = ("blendsql", "plop", "thalamusdb")


@pytest.mark.parametrize("system", TRANSLATED)
def test_the_files_are_what_the_translators_write(system):
    if system not in TEXT_ONLY and not all(paths.database_path(db, masked=True).is_file() for db in paths.DATABASES):
        pytest.skip("run `swan-bench prepare` first")
    stale = [q.qid for q in QUESTIONS
             if translate(system, q, load_query("aisql", q.qid)) != (load_query(system, q.qid) if has_query(system, q.qid) else None)]
    assert not stale, f"run `swan-bench translate --system {system}`: {stale[:5]}"


def test_no_file_is_left_from_a_question_that_is_gone():
    known = {q.qid for q in QUESTIONS}
    for system in TRANSLATED:
        extra = sorted(p.name for p in query_path(system, "x").parent.iterdir() if p.stem not in known)
        assert not extra, (system, extra)


def test_thalamusdb_has_a_query_for_the_questions_its_dialect_can_express():
    assert sum(has_query("thalamusdb", q.qid) for q in QUESTIONS) == 69
    assert all(has_query(s, q.qid) for s in TRANSLATED if s != "thalamusdb" for q in QUESTIONS)


@pytest.mark.parametrize("module", ["harness", "program", "systems.aisql", "systems.blendsql", "systems.lotus",
                                    "systems.palimpzest", "systems.plop", "systems.sema", "systems.thalamusdb"])
def test_running_a_question_imports_no_translator(module):
    import importlib

    tree = ast.parse(inspect.getsource(importlib.import_module("swan_bench." + module)))
    imported = {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)} | {
        a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    assert not [m for m in imported if "translate" in m or "compile_program" in m or m == "sqlglot"], imported
