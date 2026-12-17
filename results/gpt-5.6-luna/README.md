# SWAN 2.0 on gpt-5.6-luna

The table below is the mean (± standard deviation) of three replays of the published LLM cache (fetched by
SWAN-AISQL's `serve/fetch_cache.sh`) on one machine, a MacBook Air M5, on 2026-12-12 (BlendSQL on 2026-12-16): each system ran the 120
questions three times, 20 requests in flight, through the cache proxy, which returned every recorded answer after
its recorded response time. No provider was reachable, so no figure here contains a fresh answer, and no replay
had a request the store could not answer. Quality, calls and cost therefore come from one store and reproduce
from it without a provider key; across the three replays cost varied by less than $0.01. The files in this folder
are the first of the three replays; `replays_20261212.json` has all three per system. The store holds the most
recent recording of each prompt. The recordings are fresh runs through an empty cache: LOTUS 1.2.4 and PLOP
(Morrila, DP cost-model mode) in one session on 2026-10-03; Palimpzest 1.5.3 (Abacus optimizer) on 2026-10-05;
SWAN-AISQL on 2026-10-23 (DuckDB 2.0.0, `ai_api = auto`); Sema (commit a86cb62) on 2026-11-26; BlendSQL 0.1.30 on
2026-12-16. A prompt that a later run reached for the first time
was added when it occurred, the last on 2026-12-12; a prompt SWAN-AISQL's 2026-10-23 run did not ask keeps its most recent earlier recording. Quality is
defined in the repository README. Per system, `answers.jsonl` holds each question's answer, calls, tokens, cost
and seconds, and `scores.json` the totals per database.

| database | LOTUS | BlendSQL | Palimpzest | PLOP-DP | Sema | SWAN-AISQL |
|---|---|---|---|---|---|---|
| california_schools | 0.733 | 0.707 | 0.756 | 0.681 ± 0.004 | 0.693 | 0.712 |
| superhero | 0.474 | 0.547 | 0.536 | 0.511 ± 0.003 | 0.530 | 0.527 |
| formula_1 | 1.000 | 0.989 | 0.970 | 0.902 | 0.988 | 0.991 |
| european_football_2 | 0.801 | 0.850 | 0.851 | 0.696 ± 0.003 | 0.817 | 0.879 |
| **quality (mean)** | **0.752** | **0.773** | **0.778** | **0.697 ± 0.000** | **0.757** | **0.777** |
| LLM calls | 69,204 ± 0 | 30,723 ± 0 | 70,925 ± 0 | 25,636 ± 7 | 57,005 ± 0 | 18,551 ± 12 |
| cost | $4.04 | $2.59 | $9.81 | $1.11 | $3.05 | $1.99 |
| latency, all 120 questions | 3,997 ± 6 s | 2,077 ± 2 s | 5,166 ± 4 s | 10,179 ± 4 s | 3,243 ± 9 s | 1,654 ± 2 s |

Notes.

- Latency is the wall-clock of a question, clocked the same way for every system: from the moment the system is
  handed the question's query, with its database open and its client built, to its last row. The model's response
  times in it are the recorded ones, which the proxy replays request by request; the rest is the system's own
  work on this machine. Several systems replayed at the same time; their latencies match those of a system
  replayed alone to within a percent.
- LOTUS runs with its own response cache on (`enable_cache`, sized to hold a whole question) and emptied
  before each question, so one question's answers never serve another. The cache served no request in this
  run: calls, cost and answers equal a run with it off (`LOTUS_CACHE=0`) on all 120 questions.
- One PLOP question (formula_1-02, an AI filter inside an `IN` subquery) fails in its optimizer and scores 0.
- The model's verdicts vary between fresh runs at temperature 0, and a single changed verdict moves a
  single-answer question: five fresh recordings of SWAN-AISQL scored 0.775, 0.757, 0.763, 0.755 and 0.777; three
  earlier recordings of BlendSQL scored 0.773, 0.761 and 0.760. Read the quality
  column as parity among LOTUS, BlendSQL, Palimpzest, Sema and SWAN-AISQL; calls, cost and latency separate them.
- Sema runs at the settings it ships with, where a lone filter or map asks one row per request.
- A replay reproduces LOTUS, BlendSQL and Sema exactly, and SWAN-AISQL's answers on all 120 questions (its call
  count moves by a fraction of a percent between runs: some questions stop early at a point that depends on the
  order responses arrive in). PLOP and Palimpzest vary slightly between runs, so a rerun of any
  system but LOTUS, BlendSQL and Sema can reach a prompt that was never recorded; with no provider reachable that
  request fails and the run reports it. The runs in this folder had no such request. (SWAN-AISQL's README
  explains the replay protocol.)
