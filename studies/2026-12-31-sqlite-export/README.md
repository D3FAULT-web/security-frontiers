# Can two SQLite exports reveal different histories through identical rows?

**2026-12-31-R · CONDITIONAL** for a trusted, read-only tenant extract. A clean row comparison missed preserved planner statistics and key history. In this experiment either rebuild removed the observed distinction. The choice changes subsequent writes.

![Paired file differences](results/pairs.svg)

## Reproduce

From this directory on Linux with Python 3.12 and SQLite support, run

```sh
sh run.sh
```

The script checks the protocol digest, runs five tests, verifies archived outputs, creates 1,280 fresh exports in private temporary storage, recomputes and compares the pair matrix and chart. It prints the new evidence directory. Exact times and eligibility can vary. A changed mechanism matrix or a failed overall decision stops verification. For archive-only verification run `python3 -IB analyze.py results --check`. No downloads, packages, credentials or container needed. [Measured runtime lock](results/env.json) records exact Python, SQLite source ID, architecture and compile options. CI uses the runner's system Python and SQLite as a portability check. No third-party Python dependencies.

## Comparator matrix

| Method | Preparation | Last operation | Primary trade-off |
|---|---|---|---|
| compact | Online backup into RAM, delete denied rows | VACUUM INTO | Retains live system state |
| refresh | Same plus full ANALYZE | VACUUM INTO | Updates counts, preserves key history |
| stream | Fresh table, ordered Python cursor and bound inserts | Create lookup index | Transfer cost, no attach |
| attach | Fresh table, read-only source, ordered INSERT SELECT | Create lookup index | Requires trusted attachment |

All fixtures use a single non-null tenant column, explicit public IDs and a shared lookup index. Each file is closed before independent audit. Disk databases use DELETE journaling. The in-memory clone uses SQLite's memory journal. No released sidecars. Lab code never distributes a file. Invalid audit results fail verification. Only use the script with its own synthetic fixtures.

## Evidence map

- [Protocol](protocol.md), [source claims](claims.md), [adoption decision](decision.md)
- [Experiment](lab.py), [negative and write tests](tests.py), [recalculation](analyze.py)
- [Raw trace](results/raw.csv), [pairs](results/pairs.csv), [timings](results/cost.csv), [gates](results/gates.csv), [verdict](results/decision.txt)

Layout bits mean AUTOINCREMENT then source ANALYZE. Within each size, layout, block and method, diff compares the entire file with base. Repeat is an independent negative control. Small and bulk add 8 and 4,096 hidden rows. Spike inserts and deletes ID 1,000,000. seq=-1 and empty stat mean absent metadata. ns measures the export only. The archive contains digests and observations, not database images. Reproduction regenerates the images. A single differing byte suffices to fail equality. A match cannot certify unseen inputs.

Original experiment and synthetic records, prepared with AI assistance. No third-party code or datasets bundled.
