"""The DuckDB shells the adapters start (SWAN-AISQL, PLOP, Sema) run what the adapter gives them and nothing of the
user's, and the latency read from a shell is the query's."""

import inspect
import os
import re
import subprocess
import sys

import pytest

from swan_bench import harness
from swan_bench.data import load_questions
from swan_bench.systems import aisql, plop, sema
from swan_bench.systems.aisql import shell_seconds

QUESTION = load_questions()[0]
TIMER = "Run Time (s): real {} user 0.010000 sys 0.001000\n"


def test_the_querys_timing_is_the_last_one_the_shell_printed():
    assert shell_seconds(TIMER.format("12.345")) == 12.345
    # a shell whose timer was on before the script turned it on has timed the settings and the DESCRIBE too
    assert shell_seconds(TIMER.format("0.000") + TIMER.format("0.002") + TIMER.format("12.345")) == 12.345
    assert shell_seconds("") is None and shell_seconds(None) is None and shell_seconds("n\n5\n") is None


def _fake_shell(tmp_path, timings):
    """A stand-in for a shell: it keeps its arguments and its script, answers the DESCRIBE and the query through
    their `.once` files and prints `timings` the way a shell's timer does."""
    shell, seen = tmp_path / "duckdb", tmp_path / "seen.txt"
    shell.write_text(f"#!{sys.executable}\nimport re, sys\nargs, script = sys.argv[1:], sys.stdin.read()\n"
                     f"open({str(seen)!r}, 'w').write(repr(args) + '\\n' + script)\n"
                     "once = re.findall(r'^\\.once (.+)$', script, re.M)\n"
                     "open(once[0], 'w').write('[{\"column_name\": \"n\", \"column_type\": \"BIGINT\"}]')\n"
                     "open(once[1], 'w').write('[{\"n\": 7}]')\n"
                     f"for seconds in {timings!r}:\n"
                     "    print('Run Time (s): real %s user 0.010000 sys 0.001000' % seconds)\n")
    shell.chmod(0o755)
    return str(shell), seen


def _system(name, shell, tmp_path, monkeypatch):
    if name == "aisql":
        monkeypatch.setattr(aisql, "ensure_duckdb", lambda db, binary, **_: tmp_path / "db.duckdb")
        return aisql.AISQLSystem("gpt-5.6-luna", "http://127.0.0.1:9", duckdb_bin=shell)
    if name == "plop":
        monkeypatch.setattr(plop, "ensure_parquet", lambda db, binary: tmp_path)
        return plop.PLOPSystem("gpt-5.6-luna", "http://127.0.0.1:9", plop_bin=shell, duckdb_bin=shell)
    monkeypatch.setattr(sema, "ensure_duckdb", lambda db, binary, target=None: tmp_path / "db.duckdb")
    return sema.SemaSystem("gpt-5.6-luna", "http://127.0.0.1:9", sema_bin=shell)


@pytest.mark.parametrize("name", ["aisql", "plop", "sema"])
def test_a_query_shell_starts_without_the_users_startup_file_and_reports_the_querys_time(name, tmp_path, monkeypatch):
    """~/.duckdbrc is the user's: a shell that reads it can get another setting than the run records, and one
    that finds `.timer on` there times every statement of the script. The adapters start their shells without it;
    and of several timings the latency is the query's, the last, never a setting's."""
    shell, seen = _fake_shell(tmp_path, ["0.000", "0.001", "3.250"])
    system = _system(name, shell, tmp_path, monkeypatch)
    rows, seconds = harness.timed(system, QUESTION, "SELECT 7 AS n;\n")
    assert rows == [(7,)] and seconds == 3.25, (rows, seconds)
    args, script = seen.read_text().split("\n", 1)
    assert args.startswith(repr(["-init", os.devnull])[:-1] + ", "), args
    # the timer is on for the query statement alone, and off again before anything else runs
    assert re.search(r"^\.timer on\n\.once \S+\nSELECT 7 AS n;\n\.timer off\n", script, re.M), script
    assert script.count(".timer on") == 1 and script.index("DESCRIBE") < script.index(".timer on")


def test_every_shell_an_adapter_starts_leaves_the_startup_file_out():
    """The shells that convert or export a database included: the export reads the table names from a shell's
    output, where a timer line would be taken for one."""
    assert aisql._NO_RC == ("-init", os.devnull)
    for module, shells in ((aisql, 3), (plop, 3), (sema, 1)):
        launches = re.findall(r"subprocess\.run\(\[([^\]]+)\]", inspect.getsource(module))
        assert len(launches) == shells, (module.__name__, launches)
        for launch in launches:
            assert launch.split(",")[1].strip() == "*_NO_RC", (module.__name__, launch)


def test_the_aisql_shell_times_the_query_whatever_the_startup_file_holds(tmp_path, monkeypatch):
    """With the real shell: a start-up file that turns the timer on and changes the output mode changes neither
    the rows nor the latency of a query."""
    binary = os.environ.get("SWAN_AISQL_DUCKDB")
    if not binary or not os.path.isfile(binary):
        pytest.skip("set SWAN_AISQL_DUCKDB to the SWAN-AISQL duckdb binary")
    home, db = tmp_path / "home", tmp_path / "db.duckdb"
    home.mkdir()
    (home / ".duckdbrc").write_text(".timer on\n.mode csv\nSET threads = 1;\n")
    made = subprocess.run([binary, "-init", os.devnull, str(db)], input="CREATE TABLE t AS SELECT 1 AS x;\n", text=True,
                          capture_output=True)
    assert made.returncode == 0, made.stderr
    monkeypatch.setattr(aisql, "ensure_duckdb", lambda db_name, binary, **_: db)
    monkeypatch.setattr(aisql, "_NO_AGENT_ENV", {**aisql._NO_AGENT_ENV, "HOME": str(home)})
    system = aisql.AISQLSystem("gpt-5.6-luna", None, duckdb_bin=binary, mock=True)
    rows, seconds = harness.timed(system, QUESTION, "SELECT count(*) AS n FROM range(300000000) t(i) WHERE i % 7 = 3")
    assert rows == [(42857143,)], rows
    assert 0.02 < seconds < 60, seconds  # the query's own time: a setting's would be 0.000
