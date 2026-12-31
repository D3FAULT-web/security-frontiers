# Can a full logging queue undo redaction?

2027-01-01-R · v1 · Oky Prasetyo · **CONDITIONAL**

A consumer that emitted only approved event codes looked clean in all six arms. Inspecting one step earlier exposed private values in 96 of 96 accepted private records for consumer-only filtering. Even after scrubbing in QueueHandler.prepare, 24 of 48 rejected private events exposed their marker on stderr with diagnostics enabled.

![Observed queue and diagnostic exposures alongside uncounted drops](results/paths.svg)

## Reproduce

From this directory on Linux with CPython 3.12, run the following in a disposable checkout.

```sh
sh run.sh
```

Reference runtime CPython 3.12.16 x86-64, standard library only. No package downloads. The shell needs sha256sum, cmp, mktemp and ordinary POSIX utilities. CI uses the Ubuntu 24.04 runner's system Python 3.12, whose patch may differ. The script checks the protocol digest, runs seven tests, verifies stored results, repeats the measurements in a temporary directory and checks exact event and transition equality plus the decision. Timing can vary. To preserve a fresh series, use an empty directory named fresh and run these commands.

```sh
mkdir fresh
python3 -ESB lab.py fresh
python3 -ESB recovery.py fresh
python3 -ESB analyze.py fresh
```

## Comparator matrix

Each row has 120 free attempts, 120 blocked attempts and the same final consumer. Exposures count private cases only. Times are medians per attempt in microseconds with diagnostics off, including input construction. Each counted arm overrides handleError without rendering the record.

| Arm | First minimization | Queue /96 | stderr on /48 | Counted /120 | Free µs | Full µs |
|---|---|---:|---:|---:|---:|---:|
| sink | consumer | 96 | 24 | 0 | 8.71 | 7.38 |
| prepare | inside emit | 0 | 24 | 0 | 10.09 | 9.87 |
| filter | before emit | 0 | 0 | 0 | 10.25 | 11.21 |
| count_prepare | inside emit | 0 | 0 | 120 | 10.91 | 9.18 |
| count_filter | before emit | 0 | 0 | 120 | 10.74 | 12.12 |
| source | event construction | 0 | 0 | 120 | 7.10 | 7.23 |

## Evidence map

- [Pre-measurement protocol](protocol.md), [digest](protocol.sha256), [prior work](claims.md), [decision and limits](decision.md)
- [Reference and harness](lab.py), [transition](recovery.py), [tests](tests.py), [recalculation](analyze.py)
- [Runtime](results/env.json), [1,440 trials](results/raw.csv), [252 timing batches](results/time.csv), [six recovery traces](results/recovery.csv), [summary](results/summary.json)

All inputs are synthetic. Binary columns queued, stderr and sink report marker presence, diagnostic records any stderr output, accepted indicates delivery to the queue and counted records the handler counter delta. The output column holds the final code or an empty field. No captured stderr or stack traces are saved. Timing batches have 400 attempts each. Queue saturation is forced, so this dataset cannot estimate production exposure frequency. AI assisted with study design, code and writing. No third-party datasets or vendored code.
