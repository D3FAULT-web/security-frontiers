# What survives between verification and the last read?

2026-12-29-R · Reference implementation 1.0 · **CONDITIONAL**

A worker pool needs exactly the bytes approved for one batch. In this experiment keeping the original file open preserved the release through pathname replacement. It did not preserve it through an in-place update. A verified private byte string had a lower median time than sealing in all ten primary cells. Per-reader verification narrowly beat private bytes at 4 KiB with one reader (8,003 versus 8,092 ns). Use that option when readers share trusted memory.

For a descriptor interface, sealing passed the 15% savings criterion against verification per reader in five of ten cells in both runs. The sixth candidate changed classification. [Decision and migration](decision.md) · [Protocol](protocol.md) · [Source ledger](claims.md)

![Relative batch time with intervals](results/cost.svg)

## Reproduce offline

From this directory on Linux x86-64 with CPython 3.12, memfd and seals enabled, run

```sh
sh reproduce.sh
```

No pip dependencies. The reference environment is pinned in [runtime.txt](results/runtime.txt). Tools required are a POSIX shell, sha256sum, cmp and mktemp. CI uses the Ubuntu 24.04 system Python 3.12 for compatibility testing. No containers, network services or package installation required. The command checks the protocol hash, runs seven tests, regenerates both summaries and plots in memory for exact comparison, and prints the path to a fresh temporary run. Its functional CSV must match. Machine-specific timing decisions may change. Use python3 -B analyze.py results --check for saved evidence alone.

## Comparison matrix

| Method | What gets verified | What gets consumed | Cost or limitation |
|---|---|---|---|
| pin | First read of source FD | Later reads of same FD | Same inode can change |
| reader | Every reader's private buffer | That exact buffer | Repeated SHA-256, possible delivery loss |
| private | One immutable bytes object | That object | Same address space |
| copy | Readback of a new memfd | Later reads of that memfd | Staging holder can write |
| sealed | Readback after seal installation and inspection | Later reads of sealed FD | Linux, volatile copy and startup cost |

Each method opens a private fixture once. Data consists of A bytes, with B bytes for distinguishable updates. Blocking operations impose a single disturbance after preparation. The reader method defers verification to consumption by design. Staged operations marked na have no corresponding staging handle. For growth the consumer requests one extra byte to expose length changes. CRC32 supplies identical full-buffer work and a clean-run sanity check. It makes no security decision. Failures in the harness abort the run.

## Audit trail

- [lab.py](lab.py) generates each 400-row functional matrix and 310 shuffled timing blocks of five methods. Numeric order indexes the five timing columns from zero. Time units are nanoseconds per batch.
- [analyze.py](analyze.py) validates the grid, replays method order, checks the safety gates and bootstraps ratios with a separate seed of 2912. Bounds use ordered draws 50 and 1950 of 2000. The median of paired ratios can differ from the ratio of column medians.
- [Primary](results/summary.txt) and [repeat](repeat/summary.txt) contain the decision and counts. The second run is a same-host sensitivity check added after the primary run. Both use the same deterministic seed. No pooling.
- Data and code were generated for this study with AI assistance. No third-party code, releases or user data are bundled. No additional license is granted here.
