# Evidence ledger

Primary references opened on 2026-12-29 WIB. Versions identify the retrieved text, not a guarantee about every kernel.

| Source fact | Version and section | Application |
|---|---|---|
| [open(2)](https://man7.org/linux/man-pages/man2/open.2.html) describes how an open reference survives pathname reassignment. | Linux man-pages 6.20, 2026-02-08, DESCRIPTION, open file descriptions | Predicts the replacement control. It makes no promise of immutable bytes. |
| [F_GET_SEALS(2const)](https://man7.org/linux/man-pages/man2/F_GET_SEALS.2const.html) separates write protection from length protection and describes EBUSY with shared writable mappings. | Linux man-pages 6.20, 2026-06-04, DESCRIPTION, F_SEAL_WRITE, F_SEAL_GROW, F_SEAL_SHRINK | Apply all three plus F_SEAL_SEAL before checking the digest. |
| [memfd_create(2)](https://man7.org/linux/man-pages/man2/memfd_create.2.html) describes volatile file storage, descriptor transfer and seal inspection. | Linux man-pages 6.20, 2026-02-08, DESCRIPTION and NOTES, file sealing | The staging mechanism and sharing pattern predate this study. |
| [Kernel fs-verity documentation](https://docs.kernel.org/filesystems/fsverity.html) describes page-in verification and separate digest authentication. | Rolling documentation, version unstated, Use cases and fs-verity descriptor, descriptor format v1 | Candidate for persistent and sparse access. No head-to-head result here. |

**Observed.** See [primary rows](results/faults.csv), [timings](results/times.csv), [repetition](repeat/summary.txt) and [tests](test_lab.py). The child inherits a real descriptor. The timing loop uses logical readers in one process.

**Inferred.** Amortized validation is consistent with the fan-out curve. Timing does not isolate hash implementation from allocation, copying or scheduler effects. No comparative claim against all prior work.

**Unmeasured.** Rollback, signing, key custody, corrupted storage, IPC latency, simultaneous readers, resource exhaustion, partial reads during live writes, adversarial path resolution and production outcomes.
