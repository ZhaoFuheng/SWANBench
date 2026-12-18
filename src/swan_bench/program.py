"""What a LOTUS or Palimpzest program (`queries/lotus/<qid>.py`, `queries/palimpzest/<qid>.py`) runs on.

A program is one function, `run(db)`: the steps of the question in the order its AISQL query writes them.

- `db.sql(statement)` runs a relational step in sqlite over the masked database and returns its rows as a
  DataFrame. `db.table(name, frame)` keeps a DataFrame as a temporary table a later statement reads.
- `db.sem_filter`, `db.sem_map`, `db.sem_classify` and `db.sem_agg` are the system's semantic operators: one
  call hands the operator the non-NULL values of one column (`on`) of the current rows, under the column's own
  name (`name`), and adds the answers as a new column (`into`). A NULL value gets no call and a NULL answer.
- A value a later statement needs (the rows of an AI subquery, an aggregate's answer) is written into the
  statement at `'{{name}}'`: `db.sql("... IN ('{{f2}}')", f2=db.column(f2))`.

Nothing is deduplicated, reordered or pushed down here: every row that reaches an operator is handed to it, and
what the system does with those rows is its own.
"""

import sqlite3
from pathlib import Path

import pandas as pd


def _q(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def _python(value):
    """A pandas/numpy value as a plain Python value, NaN/NA/NaT as None."""
    if hasattr(value, "item"):  # numpy scalar
        value = value.item()
    if isinstance(value, float) and value != value:
        return None
    if value is pd.NA or value is pd.NaT:
        return None
    return value


def _literal(value) -> str:
    """A Python value as a sqlite literal."""
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, (int, float)):
        return repr(value)
    return "'" + str(value).replace("'", "''") + "'"


def rows_of(result) -> list[tuple]:
    """A DataFrame, Series, list of rows or scalar as a list of plain row tuples."""
    if hasattr(result, "itertuples"):
        return [tuple(_python(v) for v in r) for r in result.itertuples(index=False, name=None)]
    if hasattr(result, "tolist"):  # a Series
        return [(_python(v),) for v in result.tolist()]
    if isinstance(result, (list, tuple)):
        return [tuple(_python(v) for v in (r if isinstance(r, (list, tuple)) else (r,))) for r in result]
    return [(_python(result),)]


class LotusOps:
    """The LOTUS operators. `values` are the non-NULL values of the column, `name` the column's name.

    The instruction names the column as `{name}`; LOTUS then shows the model the value as `[Name]: «value»`, its
    own form of the `name: value` context SWAN-AISQL and BlendSQL show."""

    SUFFIX = "_swan"

    def filter(self, question: str, name: str, values: list) -> list:
        df = pd.DataFrame({name: values})
        out = df.sem_filter(f"{question} {{{name}}}", return_all=True, suffix=self.SUFFIX)
        return [bool(v) for v in out[self.SUFFIX]]

    def complete(self, question: str, name: str, suffix: str, values: list) -> list:
        df = pd.DataFrame({name: values})
        out = df.sem_map(f"{question} {{{name}}}{suffix}", suffix=self.SUFFIX)
        return [None if v is None else str(v).strip() for v in out[self.SUFFIX]]

    def classify(self, question: str, name: str, labels: list[str], values: list) -> list:
        df = pd.DataFrame({name: values})
        instruction = f"{question} {{{name}}} Answer with exactly one of: " + ", ".join(labels) + "."
        out = df.sem_map(instruction, suffix=self.SUFFIX)
        return [None if v is None else str(v).strip() for v in out[self.SUFFIX]]

    def agg(self, instruction: str, name: str, values: list) -> str:
        df = pd.DataFrame({name: values})
        return str(df.sem_agg(f"{instruction} {{{name}}}", suffix=self.SUFFIX)[self.SUFFIX].iloc[0]).strip()


class Database:
    """The masked database and the system's semantic operators, as a program sees them."""

    def __init__(self, db_path, ops):
        self.con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        self.ops = ops

    def close(self) -> None:
        self.con.close()

    # ---- relational steps ------------------------------------------------------------------------------
    def sql(self, statement: str, **values) -> pd.DataFrame:
        for name, items in values.items():
            statement = statement.replace("'{{" + name + "}}'", ", ".join(_literal(v) for v in items) or "NULL")
        cur = self.con.execute(statement)
        return pd.DataFrame(cur.fetchall(), columns=[d[0] for d in cur.description])

    def table(self, name: str, frame: pd.DataFrame) -> None:
        self.con.execute(f"DROP TABLE IF EXISTS temp.{_q(name)}")
        cols = [str(c) for c in frame.columns]
        self.con.execute(f"CREATE TEMP TABLE {_q(name)} ({', '.join(_q(c) for c in cols)})")
        if len(frame):
            self.con.executemany(f"INSERT INTO temp.{_q(name)} VALUES ({', '.join('?' * len(cols))})",
                                 [tuple(_python(v) for v in r) for r in frame.itertuples(index=False, name=None)])

    def column(self, frame: pd.DataFrame) -> list:
        """The values of a result's first column."""
        return [_python(v) for v in frame.iloc[:, 0]] if len(frame.columns) else []

    def labels(self, table: str, column: str) -> list[str]:
        """The labels a classification chooses from, when the query reads them from a table."""
        return [r[0] for r in self.con.execute(
            f"SELECT DISTINCT {_q(column)} FROM {_q(table)} WHERE {_q(column)} IS NOT NULL ORDER BY 1")]

    # ---- semantic operators ----------------------------------------------------------------------------
    @staticmethod
    def _present(frame: pd.DataFrame, on: str) -> tuple[list, list]:
        values = frame[on].tolist() if on in frame.columns else []
        idx = [i for i, v in enumerate(values) if v is not None and v == v]
        return values, idx

    def _add(self, frame: pd.DataFrame, on: str, into: str, ask, truth: bool = False) -> pd.DataFrame:
        values, idx = self._present(frame, on)
        answers = ask([values[i] for i in idx]) if idx else []
        column = [None] * len(values)
        for i, a in zip(idx, answers):
            column[i] = (1 if a else 0) if truth else a
        frame = frame.copy()
        frame[into] = column
        return frame

    def sem_filter(self, frame, on: str, into: str, name: str, question: str) -> pd.DataFrame:
        return self._add(frame, on, into, lambda present: self.ops.filter(question, name, present), truth=True)

    def sem_map(self, frame, on: str, into: str, name: str, question: str, suffix: str = "") -> pd.DataFrame:
        return self._add(frame, on, into, lambda present: self.ops.complete(question, name, suffix, present))

    def sem_classify(self, frame, on: str, into: str, name: str, question: str, labels: list[str]) -> pd.DataFrame:
        return self._add(frame, on, into, lambda present: self.ops.classify(question, name, labels, present))

    def sem_agg(self, frame, on: str, name: str, instruction: str) -> list:
        """One answer over the column's non-NULL values, as a one-item list to write into a statement."""
        values, idx = self._present(frame, on)
        return [self.ops.agg(instruction, name, [values[i] for i in idx]) if idx else None]


def load_program(source: str, origin: str = "<program>"):
    """The `run(db)` function of a program file's text."""
    namespace: dict = {}
    exec(compile(source, origin, "exec"), namespace)  # noqa: S102 -- the benchmark's own checked-in programs
    return namespace["run"]


def run_program(source: str, db_path: str | Path, ops, origin: str = "<program>") -> list[tuple]:
    """Run a program on the masked database at `db_path` with the system's operators; its rows."""
    db = Database(db_path, ops)
    try:
        return rows_of(load_program(source, origin)(db))
    finally:
        db.close()
