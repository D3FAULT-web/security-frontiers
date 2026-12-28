# Conditional pilot for descriptor consumers

## What changed the decision

There are 62 reader requests per method per event across the grid, including 16 from each largest batch. These are constructed opportunities, not independent samples. Both runs agree exactly.

| Event | Pinned FD | Verify per read | Private bytes | Unsealed copy | Sealed copy |
|---|---|---|---|---|---|
| Clean and identical replacement | 124 correct | 124 correct | 124 correct | 124 correct | 124 correct |
| Different replacement | 62 correct | 62 correct | 62 correct | 62 correct | 62 correct |
| Source overwrite | 62 wrong | 62 denied | 62 correct | 62 correct | 62 correct |
| Three staged changes | N/A | N/A | N/A | 186 wrong | 186 correct |
| Initially invalid | 62 denied | 62 denied | 62 denied | 62 denied | 62 denied |

Sealing blocked 30 of 30 staged operations with EPERM. Copying alone already isolated source changes. The incremental benefit of seals here was protection against a holder of the staged descriptor. Do not attribute the source isolation to sealing. No clean or identical-replacement false rejects occurred. The per-reader refusal after source overwrite was correct for safety and a failure of batch availability.

## Cost boundary

The predeclared gate requires an upper bound below 0.85 for sealed time divided by per-reader time. Values are median ratios with pointwise intervals in the linked summaries.

| Bytes | Readers | Primary | Repeat | Both pass |
|---|---|---|---|---|
| 4096 | 1 / 2 / 4 / 8 / 16 | 1.91 / 1.33 / 0.97 / 0.73 / 0.63 | 1.77 / 1.16 / 0.81 / 0.62 / 0.52 | 8, 16 |
| 1048576 | 1 / 2 / 4 / 8 / 16 | 1.52 / 0.88 / 0.64 / 0.59 / 0.43 | 1.37 / 0.84 / 0.62 / 0.52 / 0.42 | 4, 8, 16 |

At four small reads the primary interval was 0.940–0.978 and the repeat interval 0.806–0.829. Even the non-overlap warns against treating a within-run bootstrap as machine-to-machine uncertainty. At two large reads the repeat median clears the target while its upper bound does not. Do not interpolate a universal threshold. Batches were warm, ordered by size and reader count and sequential. Method order alone was randomized. There is no state-space proof or simulated failure-rate estimate.

## Operator decision

Pilot only the five passing cells when the API really needs a descriptor. Carry one additional volatile payload per live batch plus transient read buffers. Budget at least 64 MiB of payload for 64 simultaneous 1 MiB staged releases, before allocator, source, reader and kernel overhead. This is arithmetic, not measured RSS. Implement a trusted distributor, authenticated release selection, bounded admission, explicit descriptor ownership and cleanup. Make readers inspect seals on receipt and use positional reads. Do not publish before validating the sealed bytes. Keep the exact approved release fixed for the batch.

If sealing fails, stop the batch. Recover by fetching the approved version into a private buffer and validating it at each consumer when available. Never fall back to unchecked pinned reads. If a newer release supersedes the batch for safety reasons, cancel the old batch. Sealing cannot revoke a descriptor already handed out.

Before rollout, repeat under real IPC, concurrent pressure and bounded memory on each target kernel. Require zero wrong deliveries, zero clean refusals and the same cost gate including transfer. Reject if any safety gate fails. Reconsider for long-lived files, sparse reads, revocation needs or limited memory. A persistent authenticated fs-verity deployment needs a separate comparison.
