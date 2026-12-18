"""Run one query on ThalamusDB and print the result as JSON. Runs in ThalamusDB's own interpreter
(`.venv-thalamusdb`, see scripts/setup_thalamusdb.sh), so it imports nothing from swan_bench.

    python thalamusdb_runner.py DB_FILE MODELS_JSON DOP < query.sql

DB_FILE is a DuckDB file ThalamusDB's DuckDB can open (column names identifier-safe, see the system
adapter); MODELS_JSON its model configuration; DOP the number of requests in flight.

ThalamusDB (0.1.x) evaluates `NLfilter` over a base table named by its alias and knows no CTEs, so the
runner prepares the query for it, without changing what is asked:
- a table used under another name (`superhero AS T1`) is copied into a temporary table called `T1`;
- a CTE without semantic predicates is materialised as a temporary table;
- a CTE with semantic predicates is run through ThalamusDB first and its result materialised, so every
  semantic predicate is evaluated exactly once, in order;
- the remaining query runs through ThalamusDB (or plain DuckDB when it has no semantic predicate left).
ThalamusDB's stop conditions (default: 1,000 calls, 600 s) are lifted so that it processes every row and
its result is exact (its own `max_error = 0`). A `LIMIT k` ThalamusDB strips to drive its progress loop:
it stops as soon as k rows are certain, which is any k passers -- right for an unordered LIMIT, wrong under
an `ORDER BY`, where the k-th certain row need not be the k-th row in order. An ordered LIMIT is therefore
hidden from ThalamusDB (it then evaluates every row) and applied to the complete, ordered result; an
unordered one is applied to the rows ThalamusDB returns. ThalamusDB's progress output goes to stderr;
stdout carries one JSON object: {"columns", "rows", "llm_calls", "input_tokens", "output_tokens",
"rows_per_filter"}.
"""
import json
import math
import sys
import time

import sqlglot
from sqlglot import exp


def _py(value):
    if hasattr(value, "item"):  # numpy scalar
        value = value.item()
    if isinstance(value, float) and math.isnan(value):
        return None
    if value is not None and type(value).__name__ in ("Timestamp", "NaTType", "Timedelta", "date", "datetime"):
        return None if str(value) == "NaT" else str(value)
    return value


def hide_ordered_limit(sql: str) -> tuple[str, int | None]:
    """`... ORDER BY x LIMIT k` -> (`... ORDER BY x`, k): the LIMIT ThalamusDB must not see, because its
    progress loop stops at the first k certain rows whatever the order asks for. A LIMIT without ORDER BY, a
    non-literal LIMIT, or an OFFSET is left in place (any k passers satisfy an unordered LIMIT)."""
    ast = sqlglot.parse_one(sql, read="duckdb")
    limit = ast.args.get("limit")
    if limit is None or ast.args.get("order") is None or ast.args.get("offset") is not None:
        return sql, None
    value = limit.expression
    if not (isinstance(value, exp.Literal) and value.this.isdecimal()):
        return sql, None
    ast.set("limit", None)
    return ast.sql(dialect="duckdb"), int(value.this)


def _has_nl(node: exp.Expression) -> bool:
    return any(isinstance(f, exp.Anonymous) and f.name.lower() in ("nlfilter", "nljoin") for f in node.find_all(exp.Anonymous))


class Runner:
    def __init__(self, db_path, config_path, dop):
        from tdb.data.relational import Database
        from tdb.execution.constraints import Constraints
        from tdb.execution.engine import ExecutionEngine

        self.db = Database(db_path)
        self.engine = ExecutionEngine(self.db, dop, config_path)
        self.constraints = Constraints(max_seconds=10**9, max_calls=10**12, max_tokens=10**15, max_error=0.0)
        self.calls = self.in_tok = self.out_tok = 0
        self.rows_per_filter: list[int] = []
        self.predicates: list[str] = []
        self.copied: dict[str, str] = {}  # alias -> the table it was copied from

    def sql(self, node: exp.Expression) -> str:
        return node.sql(dialect="duckdb")

    def normalize_aliases(self, root: exp.Expression) -> None:
        """`tbl AS alias` -> a temporary table named `alias`, referenced by that name (ThalamusDB fills its
        working table from the table name but keeps the alias in the predicates it copies)."""
        for table in list(root.find_all(exp.Table)):
            alias = table.alias
            if alias and alias.lower() != table.name.lower():
                seen = self.copied.get(alias.lower())
                if seen is not None and seen != table.name.lower():
                    raise ValueError(f"alias {alias!r} names both {seen!r} and {table.name!r}")
                if seen is None:
                    self.db.execute2list(f'CREATE TEMPORARY TABLE "{alias}" AS SELECT * FROM "{table.name}"')
                    self.copied[alias.lower()] = table.name.lower()
                table.set("this", exp.to_identifier(alias))
                table.set("alias", None)

    def run_semantic(self, sql: str):
        """One ThalamusDB execution; returns a DataFrame."""
        from tdb.queries.query import Query

        sql, ordered_k = hide_ordered_limit(sql)  # ThalamusDB evaluates every row; the LIMIT is applied below
        query = Query(self.db, sql)
        if not query.semantic_predicates:
            return self.db.execute2df(sql if ordered_k is None else f"{sql} LIMIT {ordered_k}")
        self.predicates += [p.sql for p in query.semantic_predicates]
        # The engine's retrieval result is the intersection of its candidate results, rebuilt from a set: the
        # rows are right once every row is evaluated, their order is not. Keep the operators the engine built
        # (its `_results` receives them) so the final rows can be read back through its ordered SQL rewrite.
        operators = []
        engine_results = self.engine._results

        def capturing(query_, semantic_filters):
            operators[:] = semantic_filters
            return engine_results(query_, semantic_filters)

        self.engine._results = capturing
        try:
            df, counters = self.engine.run(query, self.constraints)
        finally:
            self.engine._results = engine_results
        self.calls += counters.total_LLM_calls()
        self.in_tok += counters.total_input_tokens()
        self.out_tok += counters.total_output_tokens()
        self.rows_per_filter.append(counters.processed_tasks)
        if ordered_k is not None and operators:
            # every row is evaluated (no limit stop, max_error 0): the rewrite's defaults never apply, and the
            # rewritten query carries the ORDER BY, so this is the complete result in the order asked for
            df = self.engine._result_with_defaults(query, operators, [0] * len(operators))
        k = ordered_k if ordered_k is not None else query.limit
        if k != float("inf") and len(df) > k:
            df = df.head(k)  # ordered: the complete result's first k rows; unordered: k of the certain passers
        return df

    def run(self, sql: str):
        ast = sqlglot.parse_one(sql, read="duckdb")
        with_ = ast.args.get("with")
        if with_ is not None:
            for cte in with_.expressions:
                name, body = cte.alias, cte.this
                self.normalize_aliases(body)  # stage by stage: an alias may name a CTE materialised just before
                if _has_nl(body):
                    df = self.run_semantic(self.sql(body))
                    self.db.con.register("_tdb_stage", df)
                    self.db.execute2list(f'CREATE TEMPORARY TABLE "{name}" AS SELECT * FROM _tdb_stage')
                    self.db.con.unregister("_tdb_stage")
                else:
                    self.db.execute2list(f'CREATE TEMPORARY TABLE "{name}" AS {self.sql(body)}')
            ast.set("with", None)
        self.normalize_aliases(ast)
        main_sql = self.sql(ast)
        if _has_nl(ast):
            return self.run_semantic(main_sql)
        return self.db.execute2df(main_sql)


def main() -> None:
    db_path, config_path, dop = sys.argv[1], sys.argv[2], int(sys.argv[3])
    sql = sys.stdin.read().strip().rstrip(";")
    real_stdout = sys.stdout
    sys.stdout = sys.stderr  # ThalamusDB prints progress tables; keep stdout for the JSON result

    runner = Runner(db_path, config_path, dop)  # the database open and the engine built: the query starts here
    start = time.perf_counter()
    df = runner.run(sql)
    out = {"llm_calls": runner.calls, "input_tokens": runner.in_tok, "output_tokens": runner.out_tok,
           "rows_per_filter": runner.rows_per_filter, "predicates": runner.predicates}
    if df is not None:
        out["columns"] = [str(c) for c in df.columns]
        out["rows"] = [[_py(v) for v in row] for row in df.itertuples(index=False, name=None)]
    out["seconds"] = time.perf_counter() - start
    json.dump(out, real_stdout, default=str)
    real_stdout.write("\n")


if __name__ == "__main__":
    main()
