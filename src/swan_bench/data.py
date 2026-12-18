"""Loaders for the benchmark's questions, the systems' queries, and the masking metadata."""

import csv
import json
from dataclasses import dataclass
from pathlib import Path

from . import paths

@dataclass(frozen=True)
class Question:
    qid: str
    db: str
    question: str
    evidence: str
    difficulty: str
    gold_sql: str
    """Answers the question on the original database."""
    shape: str = ""
    """The SWAN 2.0 query shape (docs/SWAN2_AUTHORING.md), e.g. `multi_filter`."""


def load_questions(db: str | None = None) -> list[Question]:
    questions = []
    for name in ([db] if db else paths.DATABASES):
        with open(paths.QUESTIONS_DIR / f"{name}.csv", newline="") as f:
            questions += [Question(**row) for row in csv.DictReader(f)]
    return questions


#: the systems whose query for a question is a program, not a SQL statement
_PROGRAMS = ("lotus", "palimpzest")


def query_path(kind: str, qid: str) -> Path:
    """`queries/<kind>/<qid>.sql` (`.py` for a LOTUS or Palimpzest program): kind is a system's name ("aisql",
    "blendsql", "plop", "sema", "thalamusdb", "lotus", "palimpzest") or "oracle"."""
    return paths.QUERIES / kind / f"{qid}{'.py' if kind in _PROGRAMS else '.sql'}"


def has_query(kind: str, qid: str) -> bool:
    """False when the system's dialect cannot express the question: it has no file for it."""
    return query_path(kind, qid).is_file()


def load_query(kind: str, qid: str) -> str:
    """Question `qid`'s query as system `kind` runs it, or its oracle query."""
    return query_path(kind, qid).read_text()


def load_masked_columns() -> dict[str, dict[str, list[str]]]:
    """database -> table -> columns hidden from the system under test."""
    return json.load(open(paths.MASKED_COLUMNS_JSON))

