# Which end of a replay window should move?

**2027-01-02-R · v1.0 · CONDITIONAL.** A delayed command and a permanently absent command call for different receiver policies. A compact prefix preserves the option to repair late work. In this experiment a single missing number stalled 64 of 95 delivered commands. Use exact receipts when continuity is uncertain.

![Measured recovery after three passes](results/recovery.svg)

Read the [protocol](protocol.md), [comparator matrix](matrix.md), [source register](claims.md) and [adoption decision](decision.md). This isolated experiment measures non-idempotent local increments under synthetic delivery. It does not provide a production message broker.

## Reproduce offline

From this directory on Linux with CPython 3.12 and SQLite, run one command.

```sh
sh run.sh
```

The reference lock is [runtime.txt](results/runtime.txt) including SQLite source ID. No pip packages. POSIX shell, sha256sum, cmp, mktemp and basic file utilities are required. Other Linux Python 3.12 patch releases and system SQLite builds are compatibility runs. The script verifies the frozen protocol, runs seven tests, recalculates the archived decision and SVG, then creates disposable local files, exits child processes, checks fresh data and compares deterministic outputs. Fresh performance is reported independently of correctness. No network, secret, service, container or system configuration is required.

For retained measurements use `python3 -B run.py fresh` followed by `python3 -B analyze.py fresh --write` in a new output directory. For the archived evidence alone run `python3 -B analyze.py results`. To inspect the second series, copy results to an empty working directory and substitute repeat.csv for timing.csv in the copy before recomputation with --write.

## Read the evidence

* [Receiver](receiver.py), [experiment](run.py), [tests](test_receiver.py), [analysis](analyze.py) and [packing](pack.py). The synthetic order is defined by order(case). Logical times 0, 1 and 302 are seconds. Only the last pass sorts IDs.
* [Raw deliveries](results/traces.csv) store one character per request in order. A applies, D defers, S suppresses a known repeat, X rejects stale work. Delta is the measured counter change. [Counts](results/outcomes.csv) distinguish missing IDs from duplicate effects. [Child exits](results/exits.csv) include the broken control.
* [Finite trace](results/finite.txt) is a lossless packing of the generated finite.csv. Lines are prefix then trailing, in lexicographic order of six-digit words over 1..5. Subtract 33 from each character code and divide by six. Quotient counts repeats and remainder counts missing IDs. pack.expand recovers every record. A fresh run also leaves the expanded CSV.
* [Original timing](results/timing.csv) and [repeat timing](results/repeat.csv) store block wall nanoseconds, main-file bytes, state plus receipt rows and counter. [Summary](results/summary.txt) uses the original run. The repeated run matched deterministic raw files. All data are synthetic. No third-party code or datasets are bundled. Repository licensing terms, if any, are unchanged.
