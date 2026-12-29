# What can a child read before fork returns?

**2026-12-30-R · v1.0 · CONDITIONAL** for a single-threaded Linux supervisor with a fixed-address scratch buffer. Move the zeroing guarantee to process creation if callback order can drift. Measure the target host first. If the first read always follows a successful reset, all four methods satisfied the measured contract.

## The decision in one table

Each row pools five full scans at 4 KiB and five at 4 MiB per order in the primary trace. Both reruns produced identical counts. All existing pages were filled with byte 0xa5. Missing mappings count as unavailable. Every accessible early failure below contained nonzero data at every byte.

| Policy | Early nonzero | Early unavailable | Late nonzero or unavailable | Nonzero at child entry, both orders |
|---|---:|---:|---:|---:|
| Kernel WIPEONFORK | 0/10 | 0/10 | 0/10 | 0/20 |
| Child MADV_DONTNEED | 10/10 | 0/10 | 0/10 | 0/20 |
| Child explicit_bzero | 10/10 | 0/10 | 0/10 | 0/20 |
| DONTFORK and child rebind | 0/10 | 10/10 | 0/10 | 0/20 |
| Plain inheritance | 10/10 | 0/10 | 10/10 | 20/20 |
| WIPEONFORK then KEEPONFORK | 10/10 | 0/10 | 10/10 | 20/20 |

The last two rows are controls. Undoing only the advice restored inheritance. Even with wipe, an intentional one-byte copy outside the allocation survived all 268 launches per trace. Zeroing a range does not protect every representation of the same information. No changed parent bytes or failed child writes in any trace. A misaligned setup returned EINVAL and the test refused to fork.

The null in the [protocol](protocol.md) fails on this finite grid. The observer and reset have exactly two possible registration orders, both exercised on real processes. No simulation or formal verification. The callback reads a synthetic pattern using a known pointer. A missing range is recorded via mincore instead of intentionally crashing. This measures a denied read, not an application outage. The rebind variant assumes no other mapping fills the gap and tests one generation only. It would need renewed advice for descendants.

## Reproduce locally

Extract the archive and run from its root, or use the repository root.

```sh
sh studies/2026-12-30-fork-boundary/run.sh
```

Requires Linux with 4 KiB pages, glibc, GCC, Python 3.12 or 3.13, POSIX shell and coreutils. See [versions](environment.lock). No network or privileges required. Use a private writable copy. The command builds in a temporary directory, runs [tests](tests.py), rebuilds all three archived analyses in memory, measures 1,112 new child launches and compares all categorical outcomes. It replaces generated files under replay/ only. A different timing decision is legitimate. To check a saved trace separately from this directory run `python3 -I analyze.py results --check` or substitute `repeat` or `validation`.

[Probe](probe.c) · [Generator](measure.py) · [Calculation](analyze.py) · [Sources](claims.md) · [Decision and rollback](decision.md)

| Trace | Raw | Mechanism | Costs | Decision |
|---|---|---|---|---|
| Primary | [CSV](results/raw.csv) | [CSV](results/outcomes.csv) | [CSV](results/cost.csv) | [Text](results/decision.txt) |
| Repeat | [CSV](repeat/raw.csv) | [CSV](repeat/outcomes.csv) | [CSV](repeat/cost.csv) | [Text](repeat/decision.txt) |
| Clean validation | [CSV](validation/raw.csv) | [CSV](validation/outcomes.csv) | [CSV](validation/cost.csv) | [Text](validation/decision.txt) |

Raw fields identify workload, observer order, page count, block and policy. Callback and entry count nonzero bytes (-1 indicates unavailable). Copy is the outside marker, writes counts successful page writes, changed counts modified parent bytes. ns includes fork, child observation, reset, write, pipe report, exit and wait. minflt is wait4 child minor faults. Full scans (120 rows per run) are kept separate from first-byte timing probes (992 rows). Only the latter inform cost. A new process installs callbacks per trial. No process startup or setup cost before fork is included.

![Primary paired costs](results/cost.svg)

![Repeat paired costs](repeat/cost.svg)

![Clean validation](validation/cost.svg)

**Timing failed to generalize.** Four, six and one of eight cells respectively passed the cost gate. No cell passed all three runs. Test the mechanism in staging only.

Medians of within-block differences can differ from differences of medians. Empirical p95 is order statistic 30 of 31. Interval endpoints are bootstrap ranks 50 and 1,950. Policy order varies within blocks but the workload sequence is fixed. Serial dependence and host scheduling may distort intervals. No multiple-testing correction. These are pilot screens.

Original synthetic fixtures and implementation. No third-party code included. AI assisted the design, implementation and writing.
