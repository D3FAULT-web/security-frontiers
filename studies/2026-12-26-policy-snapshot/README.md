# Can two valid policies produce an unintended grant?

**2026-12-26-R · Identity and authorization · Linux experiment**

An atomic release switch still allowed a reader to assemble a grant that neither release contained. Pilot a pinned directory only where the policy at batch start may govern the whole batch and old files survive. Reject that design for immediate revocation.

![Error counts under controlled policy switches](results/outcomes.svg)

## Reproduce

From the repository root on Linux with CPython 3.12, a writable checkout and local temporary storage supporting symlinks:

```sh
python -B studies/2026-12-26-policy-snapshot/verify.py
```

Standard library only. Original run on Linux x86_64, Python 3.12.16, tmpfs. No network, containers, external data, credentials or random seed. The verifier checks the [protocol](PROTOCOL.md) digest, runs eight unit controls, reanalyzes the saved CSV, rebuilds the synthetic trials and checks byte equality for all outputs. Use a clean copy because it regenerates tracked results. Individual commands from this directory were `python -B -m unittest -v`, `python -B experiment.py`, `python -B analysis.py`. The protocol digest records content, without an external timestamp. See [claims and primary sources](claims.md).

## How a grant appears

Each synthetic request joins a role with an allow list. Release 0 assigns role 0 and permits only role 1. Release 1 assigns role 1 and permits only role 0. Both deny. Read role 0, switch the current symlink, read the new allow list and the check succeeds. Release 2 restores the original role pattern with a new generation label. The permit fixture always permits both roles. The revoke fixture allows both until the first switch, then neither.

One trusted publisher stages immutable files. Live resolves current for each open. Retry buffers the full batch and discards it on mixed generation labels, repeating once before failing closed. Pin acquires one directory descriptor and opens all children relative to it. No partial batch is released on failure. All three use identical JSON, lookup order and release contents. Only retry can enter the second attempt, so the second interruption is conditional on reaching it. For the others the observation ends before a second switch. A missing file ends a batch. Opens count successfully read data files, excluding a failed lookup and counting directory acquisitions separately.

## Results

There are 2,160 **batch trials** across three strategies, three fixtures and 240 schedules per combination. Each size N contributes one quiet case and three variants at every internal cut of 2N ordered reads. Switches are scheduled deterministically between real filesystem operations. No thread race, production sample or measured latency is implied.

| Batch size | Internal cuts | Live unintended grants / decisions | Pin | Retry | Pin / retry data opens |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 1 / 1 | 0 | 0 | 2 / 4 |
| 8 | 15 | 8 / 120 | 0 | 0 | 240 / 480 |
| 32 | 63 | 32 / 2,016 | 0 | 0 | 4,032 / 8,064 |

Single switch, deny fixture. Odd cuts split one pair. Even cuts mix generations across requests but never split a pair. For N=32, 32 of 63 batches have an unintended grant, while only 32 of 2,016 decisions do. The denominator changes the operational interpretation. All quiet controls agreed. Under retention, pin had zero mixed attempts and zero lost stable permits at every size. Its 50% data-open saving on single overlap exceeds the 25% pilot threshold.

**Where it reverses.** With N=32, retry lost all 2,016 stable permits when its second attempt was interrupted. Pin lost all 2,016 when cleanup removed old files immediately. On a single revocation, pin kept 2,016 stale permits, live kept 992 and retry kept zero. A final switch after validation and before use remains possible. None proves strict enforcement at the protected action.

**Break-even estimate.** If a fraction p of batches needs one retry, retry makes 2N(1+p) successful data opens on retained files. Pin makes 2N plus one directory acquisition. Counting both equally, pin wins only for p greater than 1/(2N), or 1.5625% at N=32. For the 25% data-only saving across traffic, p must reach 1/3. These are operation counts. Actual costs depend on path resolution, parsing, caching and reclamation. Quiet workloads show no data savings. No confidence intervals apply to this complete finite grid. The real distribution of cuts and churn is unknown.

## Deployment decision

1. Document whether a batch can finish under its starting policy. For immediate revocations, serialize authorization with the protected mutation or check a fencing version transactionally there. Validate this separately. Retry is a limited option when overlaps are isolated and failure is acceptable.
2. For a snapshot pilot, route every reader through one API. Budget one descriptor per in-flight batch and storage for all generations still held. At release interval T and bounded reader lifetime L, plan for roughly 1 + ceil(L/T) complete generations plus staging, assuming regular releases. Account for stalled readers explicitly.
3. Coordinate acquisition and reclamation, drain before deletion, refuse partial data and bound batch duration. Test version-label uniqueness for retry. Shadow both decisions offline, monitor lost permits and compare actual overlap with the threshold. Stop on any impossible grant, unexpected staleness or missing file. Roll back to a single validated policy bundle with readers drained.

The harness omits real reclamation coordination, concurrent writers, remote mounts, process crashes, mutable children and malicious publishers. All fixtures and the generated figure are original to this study. No third-party data licenses are required. No new license grant is made.
