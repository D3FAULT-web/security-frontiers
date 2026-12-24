# Can a restore bring deleted records back?

**2026-12-25-R · Privacy and recovery · 25 December 2026**

Pilot checked replay for read-only restores used by multiple consumers, provided a separate system can attest the last acknowledged deletion. Keep a restore offline if that evidence is unavailable. A filtered view worked for every compliant read with complete input. A single legacy export changed the decision.

## Reproduce

From the repository root, on Python 3.12 with SQLite support, run

```sh
cd studies/2026-12-25-restore-gate && python -B experiment.py
```

The command runs six controls, writes 648 new observations in rerun/, verifies them and renders a fresh plot. It replaces prior rerun output only. Use a disposable checkout. From this study directory, `python -B analysis.py` recomputes the committed primary tables and figure from [raw.csv](results/raw.csv). For a fresh replication audit, copy the replication folder to a temporary directory and pass its path as a pathlib.Path to analysis.report. No network or packages required.

[Pre-measurement plan](PROTOCOL.md) · [Claims and sources](claims.md) · [Safety counts](results/safety.csv) · [Paired estimates](results/summary.csv) · [Replication data](replication/raw.csv) · [Replication estimates](replication/summary.csv)

## What failed?

Each run uses 216 synthetic conditions with three arms, on actual disposable SQLite files. Each row represents one subject. The oracle keeps the original deletion set separate from the delivered events. A blocked copy never enters the simulated read path. Blocked cases have blank read metrics and contribute no reads to totals.

| Condition per run | Replay as received | Checked view | Checked replay |
|---|---|---|---|
| Complete, 72 trials per arm including 24 empty controls | Both paths correct | Routed reads correct, direct reads unsafe in all 48 nonempty cases | Both paths correct |
| One lost interior or final event, 96 per arm | One forbidden ID per routed scan in every trial | All 96 blocked | All 96 blocked |
| Last event and checkpoint rolled back together, 48 per arm | One forbidden ID per routed scan | Same | Same |

No released trial lost an allowed ID. An unsafe direct read means querying records without the view after release. It does not imply the view itself leaked. Both runs had identical safety summaries. Constructed fault frequencies say nothing about incident probability.

## Does the recovery delay pay off?

![Paired elapsed time across full ID scans](results/cost.svg)

Median of paired total-time ratios for checked replay divided by checked view, with local 95% bootstrap intervals. Each observation includes one decision plus the indicated scans. The first scan is part of the eight.

| Rows | Deleted | One scan | Eight scans | Eight scans, repeat |
|---:|---:|---:|---:|---:|
| 2,000 | 1% | 0.724 [0.613, 0.868] | 0.724 [0.653, 0.822] | 0.677 |
| 2,000 | 50% | 0.920 [0.728, 1.312] | 0.517 [0.349, 0.668] | 0.630 |
| 20,000 | 1% | 0.808 [0.624, 0.919] | 0.721 [0.642, 0.806] | 0.740 |
| 20,000 | 50% | 1.211 [0.994, 1.397] | 0.550 [0.432, 0.580] | 0.593 |

All four eight-scan cells met the 1.20 budget twice. At 20k with half deleted the median decision alone took 7.78 ms vs 0.67 ms for the view in the first run. After one scan the ratio moved from 1.211 to 1.182 on repeat. Both intervals cross 1.20. Treat that boundary as unresolved. The experiment cannot identify an exact break-even scan count. The two runs share a host. Small samples, hot file copies, Python allocations and local storage variance limit generalization.

## How the check works

The published copy is logically a table of survivors. Each arm starts with the same closed database file containing old records and a staged event table. The log has unique integer sequence numbers and unique non-null record IDs. For positive H, exactly H distinct integers with minimum 1 and maximum H must cover that interval. The gate checks this inside BEGIN IMMEDIATE. Empty input needs a known zero. One arm then creates a view and the other deletes matching rows. The unchecked arm skips the sequence test. Release follows commit. A boolean simulates routing, so deployment must enforce quarantine independently. The log itself still contains sensitive IDs and must remain inaccessible to readers.

The harness uses a 96-byte zero payload and samples IDs without replacement. The schedule uses seed 1729 and shuffles arms within each case. Each arm has a dedicated connection, DELETE journal and FULL synchronization. The timer uses perf_counter_ns. Scans fetch all IDs into Python lists. Copying, obtaining H, log ingestion, checking results, payload export and network time are excluded. Times are local elapsed measurements. No real deletion requests or production systems were involved.

Raw columns high and received describe expected and staged counts. decision_ns covers the release call. first_ns and eight_ns are scan times only. The bad and lost columns count distinct forbidden and missing allowed IDs respectively per path, once per trial. All eight routed sets must match. The summary lists arm medians in milliseconds and paired ratios computed before aggregation. Percentile limits use sorted draws at zero-based offsets 125 and 4874.

## Migration decision

1. Inventory readers including exports and jobs. Define a stable, non-reused identifier and an explicit snapshot boundary. Record acknowledgements and a durable high-water mark outside the restore failure domain. Budget storage for the event window and indexes.
2. Stage restores in quarantine, fence new writes or reconcile events through cutover, and reject missing evidence. Keep the event log restricted. Account for journal writes, replica lag, validation and the outage while waiting for missing events.
3. Shadow two recovery drills with known deleted and retained canaries. Check the raw export as well as application reads. Stop promotion on either mismatch. Keep the previous verified copy isolated for recovery subject to a fresh deletion check.
4. If every consumer is constrained to the view and first-read delay dominates, benchmark the checked view. If H can roll back, neither check is sufficient. Recover independent receipts before proceeding.

This measures logical visibility only. It leaves media sanitization, cache invalidation, forged events, repeated deletes, ID reuse, multiple tables, distributed cutover and online traffic untested. A real deployment must handle all relevant copies and references.

## Execution record

CPython 3.12.16, SQLite 3.55.0, Linux, standard library only. Created a clean environment with `python -m venv --without-pip venv`, then ran its interpreter with `-B experiment.py` in the study and again in a separate folder containing only the two scripts. The first rerun directory became results. The second supplied replication CSVs. No external dataset, copied implementation, font file or third-party graphic is distributed. No new license grant is made here.
