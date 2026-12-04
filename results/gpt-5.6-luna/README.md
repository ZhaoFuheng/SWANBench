# SWAN 2.0 on gpt-5.6-luna

The table below is the mean (± standard deviation) of three replays of the published LLM cache (fetched by
SWAN-AISQL's `serve/fetch_cache.sh`) on one machine, a MacBook Air M5, on 2026-11-29 (SWAN-AISQL on 2026-12-03/04):
each system ran the 120
questions three times, 20 requests in flight, through the cache proxy, which returned every recorded answer after
its recorded response time. No provider was reachable, so no figure here contains a fresh answer, and no replay
had a request the store could not answer. Quality, calls and cost therefore come from one store and reproduce
from it without a provider key; across the three replays cost varied by less than $0.01. The files in this folder
are the first of the three replays; `replays_20261129.json` has all three per system. The store holds the most
recent recording of each prompt. The recordings are fresh runs through an empty cache: LOTUS 1.2.4 and PLOP
(Morrila, DP cost-model mode) in one session on 2026-10-03; BlendSQL 0.1.27 and Palimpzest 1.5.3 (Abacus
optimizer) on 2026-10-05; SWAN-AISQL on 2026-10-23 (DuckDB 2.0.0, `ai_api = auto`); Sema (commit a86cb62) on
2026-11-26. A prompt that a later run reached for the first time was added when it occurred, the last on
2026-11-13; a prompt SWAN-AISQL's 2026-10-23 run did not ask keeps its most recent earlier recording. Quality is
defined in the repository README. Per system, `answers.jsonl` holds each question's answer, calls, tokens, cost
and seconds, and `scores.json` the totals per database.

| database | LOTUS | BlendSQL | Palimpzest | PLOP-DP | Sema | SWAN-AISQL |
|---|---|---|---|---|---|---|
| california_schools | 0.733 | 0.718 | 0.756 | 0.685 | 0.693 | 0.712 |
| superhero | 0.474 | 0.498 | 0.536 | 0.508 | 0.530 | 0.527 |
| formula_1 | 1.000 | 0.984 | 0.970 | 0.902 | 0.988 | 0.991 |
| european_football_2 | 0.801 | 0.845 | 0.851 | 0.699 ± 0.003 | 0.817 | 0.879 |
| **quality (mean)** | **0.752** | **0.761** | **0.778** | **0.698 ± 0.001** | **0.757** | **0.777** |
| LLM calls | 69,204 ± 0 | 59,620 ± 0 | 70,925 ± 0 | 25,635 ± 3 | 57,005 ± 0 | 18,549 ± 13 |
| cost | $4.04 | $4.95 | $9.81 | $1.11 | $3.05 | $1.99 |
| latency, all 120 questions | 3,998 ± 2 s | 4,950 ± 3 s | 5,181 ± 9 s | 10,179 ± 2 s | 3,246 ± 13 s | 1,658 ± 2 s |

Notes.

- Latency is the wall-clock of a question from the system's start to its last row. The model's response
  times in it are the recorded ones, which the proxy replays request by request; the rest is the system's own
  work on this machine. Several systems replayed at the same time; their latencies match those of a system
  replayed alone to within a percent.
- LOTUS runs with its own response cache on (`enable_cache`, sized to hold a whole question) and emptied
  before each question, so one question's answers never serve another. The cache served no request in this
  run: calls, cost and answers equal a run with it off (`LOTUS_CACHE=0`) on all 120 questions.
- One PLOP question (formula_1-02, an AI filter inside an `IN` subquery) fails in its optimizer and scores 0.
- The model's verdicts vary between fresh runs at temperature 0, and a single changed verdict moves a
  single-answer question: five fresh recordings of SWAN-AISQL scored 0.775, 0.757, 0.763, 0.755 and 0.777; BlendSQL's
  session recording scored 0.773 and its fresh one 0.761; Palimpzest's 0.769 and 0.766. Read the quality
  column as parity among LOTUS, BlendSQL, Palimpzest, Sema and SWAN-AISQL; calls, cost and latency separate them.
- Sema runs at the settings it ships with, where a lone filter or map asks one row per request.
- A replay reproduces LOTUS, BlendSQL and Sema exactly, and SWAN-AISQL's answers on all 120 questions (its call
  count moves by a fraction of a percent between runs: some questions stop early at a point that depends on the
  order responses arrive in). PLOP and Palimpzest vary slightly between runs, so a rerun of any
  system but LOTUS, BlendSQL and Sema can reach a prompt that was never recorded; with no provider reachable that
  request fails and the run reports it. The runs in this folder had no such request. (SWAN-AISQL's README
  explains the replay protocol.)
