"""Write the LOTUS / Palimpzest program of a SWAN 2.0 question from its AISQL query (an authoring tool: the
programs it writes are checked in under `queries/lotus/` and `queries/palimpzest/`, and running a question only
runs its program, see `program.py`).

LOTUS and Palimpzest are libraries of semantic operators, not query engines, so a program executes exactly the
order its author wrote. The program written here follows the AISQL query's written logical order, so no author
decides the plan:

1. CTEs, in order, and subqueries in FROM become DataFrames.
2. The FROM/JOIN frame is built (sqlite). AI conditions in an INNER JOIN's ON go to the front of WHERE.
3. WHERE's top-level AND conditions are applied in the order written: a plain condition filters the frame
   (sqlite); a condition with AI calls first hands every row of the current frame to the operator, then filters.
4. AI calls in SELECT, GROUP BY, HAVING and ORDER BY are evaluated on every row that passed WHERE, before
   grouping, sorting and LIMIT.
5. The rest of the query (grouping, sorting, LIMIT) runs in sqlite on the result.

Each AI call runs once per row it reaches, with no deduplication. A NULL context gives a NULL answer without a
call, as in SWAN-AISQL. The relational parts run in sqlite (transpiled from DuckDB by sqlglot), as BlendSQL's do.

The steps depend on the query and on the database's schema (which table a column belongs to, what `*` expands
to), not on its rows, so the compiler walks the query once on the masked database with a stand-in model and
writes down each step it takes.
"""

import re

from sqlglot import exp

from .aisql import ai_calls, parse
from .program import Database, _q

FRAME = "__swan_frame"
SYSTEMS = {"lotus": "LOTUS", "palimpzest": "Palimpzest"}
_MARK = re.compile(r"'\{\{(\w+)\}\}'")


def _has_ai(node: exp.Expression) -> bool:
    try:
        return bool(ai_calls(node))
    except Exception:  # noqa: BLE001 -- a malformed call still counts as AI
        return True


class _StandIn:
    """Answers of the right shape, so the walk can continue past each AI call. No model is asked."""

    def filter(self, question, name, values):
        return [True] * len(values)

    def complete(self, question, name, suffix, values):
        return ["x"] * len(values)

    def classify(self, question, name, labels, values):
        return [labels[0] if labels else "x"] * len(values)

    def agg(self, instruction, name, values):
        return "x"


def _text(value: str) -> str:
    """A Python string literal for a prompt or a name: exact."""
    return repr(value)


def _statement(sql: str, exact: bool = False) -> str:
    """A Python string literal for a sqlite statement, laid out over lines unless it must stay `exact`."""
    if exact or "\n" not in sql or '"""' in sql or "\\" in sql:
        return repr(sql)
    return '"""\n' + "\n".join("        " + line for line in sql.split("\n")) + '\n    """'


class Compiler:
    def __init__(self, db_path):
        self.db = Database(db_path, _StandIn())
        self.con = self.db.con
        self._n = 0
        self.lines: list[str] = []
        self._var: dict[int, str] = {}
        self._keep: list = []  # the frames named so far (their ids stay theirs)
        self._splice: dict[str, tuple[str, list]] = {}  # marker -> (the expression the program passes, its value now)

    def close(self) -> None:
        self.db.close()

    # ---- recording ------------------------------------------------------------------------------------
    def _name(self, prefix: str) -> str:
        self._n += 1
        return f"__swan_{prefix}_{self._n}"

    def _new(self, frame) -> str:
        self._keep.append(frame)
        self._var[id(frame)] = f"f{len(self._keep)}"
        return self._var[id(frame)]

    def register(self, name: str, frame) -> None:
        self.db.table(name, frame)
        self.lines.append(f"db.table({_text(name)}, {self._var[id(frame)]})")

    def sql(self, node: exp.Expression):
        # the laid-out form indents every line, which must not reach inside a literal that spans lines
        exact = any(lit.is_string and "\n" in lit.this for lit in node.find_all(exp.Literal))
        text = node.sql("sqlite", pretty=not exact)
        marks = list(dict.fromkeys(_MARK.findall(text)))
        frame = self.db.sql(text, **{m: self._splice[m][1] for m in marks})
        passed = "".join(f", {m}={self._splice[m][0]}" for m in marks)
        self.lines.append(f"{self._new(frame)} = db.sql({_statement(text, exact)}{passed})")
        return frame

    def columns(self, table: str) -> list[str]:
        return [r[1] for r in self.con.execute(f"PRAGMA table_info({_q(table)})")]

    # ---- the walk -------------------------------------------------------------------------------------
    def compile(self, query: str) -> list[str]:
        result = self._run(parse(query))
        return self.lines + [f"return {self._var[id(result)]}"]

    def _run(self, tree: exp.Expression):
        tree = tree.copy()
        with_ = tree.args.get("with_")
        if with_ is not None:
            for cte in with_.expressions:
                self.register(cte.alias, self._run(cte.this))
            tree.set("with_", None)
        if isinstance(tree, exp.SetOperation):
            left, right = self._name("left"), self._name("right")
            self.register(left, self._run(tree.this))
            self.register(right, self._run(tree.expression))
            tree.set("this", exp.select("*").from_(left))
            tree.set("expression", exp.select("*").from_(right))
            return self.sql(tree)
        if isinstance(tree, exp.Subquery):
            return self._run(tree.this)
        if not _has_ai(tree):
            return self.sql(tree)
        return self._run_select(tree)

    def _scalar_subqueries(self, select: exp.Select) -> None:
        """AI subqueries outside FROM (scalar, IN) are evaluated first; the statement gets their values."""
        for sub in list(select.find_all(exp.Subquery)):
            if sub.parent is None or isinstance(sub.parent, (exp.From, exp.Join)) or not _has_ai(sub):
                continue
            if sub.find_ancestor(exp.Subquery) is not None:
                continue  # nested inside another subquery: evaluated with it
            frame = self._run(sub.this)
            var = self._var[id(frame)]
            values = self.db.column(frame)
            mark = exp.Literal.string("{{" + var + "}}")
            if isinstance(sub.parent, exp.In):
                self._splice[var] = (f"db.column({var})", values)
                sub.replace(exp.Tuple(expressions=[mark]))
            else:
                self._splice[var] = (f"db.column({var})[:1]", values[:1])
                sub.replace(mark)

    def _sources(self, select: exp.Select) -> list[tuple[str, str]]:
        """(alias, table) of every FROM/JOIN source; subqueries become temp tables."""
        sources = []
        for holder in [select.args.get("from_")] + list(select.args.get("joins") or []):
            if holder is None:
                continue
            src = holder.this
            if isinstance(src, exp.Subquery):
                name = self._name("sub")
                self.register(name, self._run(src.this))
                alias = src.alias or name
                src.replace(exp.to_table(name).as_(alias))
                sources.append((alias, name))
            elif isinstance(src, exp.Table):
                sources.append((src.alias_or_name, src.name))
            else:
                raise NotImplementedError(f"unsupported FROM source: {src.sql()}")
        return sources

    def _run_select(self, select: exp.Select):
        self._scalar_subqueries(select)
        if not _has_ai(select):  # the AI was all in scalar subqueries, now values
            return self.sql(select)
        if select.args.get("from_") is None:
            raise NotImplementedError("an AI call in a SELECT without FROM")
        sources = self._sources(select)
        owner = {}  # column name -> aliases that have it
        for alias, table in sources:
            for c in self.columns(table):
                owner.setdefault(c, []).append(alias)

        # AI conditions of INNER JOIN ... ON go to the front of WHERE
        conditions = []
        for join in select.args.get("joins") or []:
            on = join.args.get("on")
            if on is None or not _has_ai(on):
                continue
            if join.side:
                raise NotImplementedError("AI in the ON of an outer join")
            keep = [c for c in _conjuncts(on) if not _has_ai(c)]
            conditions += [c for c in _conjuncts(on) if _has_ai(c)]
            join.set("on", exp.and_(*keep) if keep else exp.true())
        where = select.args.get("where")
        if where is not None:
            conditions += _conjuncts(where.this)

        # the FROM/JOIN frame, every column renamed <alias>__<column>
        frame_select = exp.select(*[exp.column(c, table=a).as_(f"{a}__{c}", quoted=True)
                                    for a, t in sources for c in self.columns(t)])
        frame_select.set("from_", select.args["from_"].copy())
        frame_select.set("joins", [j.copy() for j in select.args.get("joins") or []])
        frame = self.sql(frame_select)

        def rename(node: exp.Expression) -> exp.Expression:
            def fix(n):
                if isinstance(n, exp.Column) and not n.find_ancestor(exp.Subquery):
                    alias = n.table or (owner.get(n.name, [None])[0] if len(owner.get(n.name, [])) == 1 else None)
                    if alias and any(alias == a for a, _ in sources):
                        renamed = exp.column(f"{alias}__{n.name}", quoted=True)
                        renamed.meta["swan_name"] = n.name
                        return renamed
                return n
            return node.transform(fix)

        conditions = [rename(c) for c in conditions]
        for cond in conditions:
            if _has_ai(cond):
                holder = exp.Paren(this=cond)
                frame = self._evaluate(frame, holder)
                cond = holder.this
            self.register(FRAME, frame)
            frame = self.sql(exp.select("*").from_(FRAME).where(cond))

        rest = select.copy()
        rest.set("where", None)
        rest.set("joins", None)
        rest.set("from_", exp.From(this=exp.to_table(FRAME)))
        # output columns keep their SQL names (a CTE's reader refers to them): expand * and alias bare columns
        outputs = []
        for e in rest.expressions:
            if isinstance(e, exp.Star):
                outputs += [exp.column(c, table=a).as_(c) for a, t in sources for c in self.columns(t)]
            elif isinstance(e, exp.Column) and isinstance(e.this, exp.Star):
                outputs += [exp.column(c, table=e.table).as_(c) for a, t in sources if a == e.table
                            for c in self.columns(t)]
            elif isinstance(e, exp.Column):
                outputs.append(e.as_(e.name))
            else:
                outputs.append(e)
        rest.set("expressions", outputs)
        rest = rename(rest)
        for key in ("expressions", "group", "having", "order"):
            part = rest.args.get(key)
            nodes = part if isinstance(part, list) else [part] if part is not None else []
            for node in nodes:
                if _has_ai(node):
                    frame = self._evaluate(frame, node)
        self.register(FRAME, frame)
        return self.sql(rest)

    def _evaluate(self, frame, node: exp.Expression):
        """One operator call per AI call in `node`, over every row of `frame`; the call becomes its column."""
        for call in ai_calls(node):
            var, on = self._var[id(frame)], call.context.name
            if call.fn == "ai_agg":
                answer = self.db.sem_agg(frame, on, call.name, call.instruction)
                name = "a" + self._name("agg").rsplit("_", 1)[1]
                self.lines.append(f"{name} = db.sem_agg({var}, on={_text(on)}, name={_text(call.name)}, "
                                  f"instruction={_text(call.instruction)})")
                self._splice[name] = (name, answer)
                call.node.replace(exp.Max(this=exp.Literal.string("{{" + name + "}}")))
                continue
            into = self._name("ai")
            shared = f"on={_text(on)}, into={_text(into)}, name={_text(call.name)}, question={_text(call.question)}"
            if call.fn == "ai_filter":
                frame = self.db.sem_filter(frame, on, into, call.name, call.question)
                step = f"db.sem_filter({var}, {shared})"
            elif call.fn == "ai_complete":
                frame = self.db.sem_map(frame, on, into, call.name, call.question, call.suffix)
                step = f"db.sem_map({var}, {shared}, suffix={_text(call.suffix)})"
            else:
                if call.labels is not None:
                    labels, passed = call.labels, repr(call.labels)
                else:
                    labels = self.db.labels(*call.labels_from)
                    passed = f"db.labels({_text(call.labels_from[0])}, {_text(call.labels_from[1])})"
                frame = self.db.sem_classify(frame, on, into, call.name, call.question, labels)
                step = f"db.sem_classify({var}, {shared}, labels={passed})"
            self.lines.append(f"{self._new(frame)} = {step}")
            call.node.replace(exp.column(into, quoted=True))
        return frame


def _conjuncts(node: exp.Expression) -> list[exp.Expression]:
    if isinstance(node, exp.And):
        return _conjuncts(node.this) + _conjuncts(node.expression)
    if isinstance(node, exp.Paren) and isinstance(node.this, exp.And):
        return _conjuncts(node.this)
    return [node]


def to_program(query: str, db_path, system: str = "lotus", qid: str = "") -> str:
    """The program text of an AISQL query for `system` ("lotus" or "palimpzest"), walked on the masked database."""
    compiler = Compiler(db_path)
    try:
        steps = compiler.compile(query)
    finally:
        compiler.close()
    head = (f'"""SWAN 2.0 {qid}: the {SYSTEMS[system]} program.\n\n'
            f"The steps of queries/aisql/{qid}.sql in the order it writes them; each db.sem_* call is one\n"
            f'{SYSTEMS[system]} operator over a column of the current rows. Written by `swan-bench translate`.\n"""\n\n\n')
    return head + "def run(db):\n" + "\n".join("    " + s for s in steps) + "\n"
