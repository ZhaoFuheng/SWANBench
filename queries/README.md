# Queries

Every SWAN 2.0 question has one file per system here, and running a question runs that file: nothing is
translated while a system is being measured.

| directory | what | runs on |
|---|---|---|
| `aisql/<qid>.sql` | the question's query in DuckDB SQL with AI functions, written the way a user would write it. SWAN-AISQL runs it as written, and every other system's query is written from it | the masked database |
| `blendsql/<qid>.sql` | the query in BlendSQL (`{{LLMMap(...)}}` ingredients over sqlite) | the masked database |
| `plop/<qid>.sql` | the query in Morrila's `semantic()` dialect | the masked database |
| `sema/<qid>.sql` | the query in Sema's `s'...'` dialect | the masked database |
| `thalamusdb/<qid>.sql` | the query in ThalamusDB's `NLfilter` dialect, for the 69 questions that dialect can express; a question without a file counts as unsupported | the masked database |
| `lotus/<qid>.py` | the LOTUS program: the query's steps in the order it writes them, each AI call one LOTUS operator over the rows that reach it (`src/swan_bench/program.py` is what `db` is) | the masked database |
| `palimpzest/<qid>.py` | the same steps, each AI call one Palimpzest operator | the masked database |
| `oracle/<qid>.sql` | the AISQL query with each AI call replaced by the true hidden value; it returns the gold answer | the original database |

The six other systems' files are written from the AISQL query by `swan-bench translate`, so no author shapes a
system's plan. After editing an AISQL query, run `swan-bench translate` and commit the files it rewrites;
`swan-bench translate --check` and the test suite fail when a file is not what its translator writes.

The rules for writing an AISQL query are in `docs/SWAN2_AUTHORING.md`. `swan-bench lint` checks the prompt form,
and `swan-bench check` proves that the SWAN-AISQL, BlendSQL and LOTUS files ask the same thing (PLOP's and
ThalamusDB's prompts carry their own frames, so the shadow model does not cover them).

The SWAN 1.x queries (one hand-written query per system) are in `swan1/queries/`.
