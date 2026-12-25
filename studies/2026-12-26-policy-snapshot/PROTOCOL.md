# 2026-12-26-R · Decision protocol, frozen before trials

Candidate screen (qualitative judgment within the available index, no priority claim)

| Question | Impact | Evidence gap | Novelty here | Feasibility |
|---|---|---|---|---|
| Can an atomic policy switch still yield an unintended grant? | High for split authorization data | cost of retry vs snapshot under churn | high, identity | high, real local opens |
| Should builds use isolated dependency stores? | High for shared CI | cache provenance vs throughput | high, software integrity | limited, representative registries unavailable |
| Does memory quarantine fit a hard RSS limit? | High for native services | allocator and workload dependence | high, memory safety | medium, host confounding |

Choose identity. A trusted publisher installs complete immutable directories on one Linux filesystem and atomically replaces a relative symlink. An untrusted caller may time requests during updates. No writer compromise, malicious files, distributed replicas, crashes or wall-clock guarantees. A batch is one decision unit. No permit if every complete release denies. Preserve successful decisions for stable permits. Also score correctness against the latest release at completion, a deliberately stronger contract.

Compare repeated current-path lookups (live), same with matching generation labels across the batch and one whole retry on mismatch (retry), and a directory descriptor held for one batch with relative opens (pin). Same files, one sequential executor, same first switch, no artificial sleeps. All stop on missing data. Pin requires retention until readers drain.

Exhaustively place a switch after k reads for k=1..2N-1 plus a quiet schedule (k=0 means no switch), N=1,8,32 requests, two reads per request in pairs. For k>0 use one switch, two switches (second at same cut if a retry occurs, otherwise after completion), and one with immediate old-directory removal as a retention fault. Alternate roles between releases 0/1/2. Cases: deny in every complete release but old role gains access in the next, stable permit, and revocation after release 0. Test a switch before start separately. Synthetic deterministic enumeration, no seed. Equal weight per cut within a cell, never interpret as traffic probabilities.

Hypothesis: with retention, pin has zero mixed reads and impossible grants, serves all stable permits and saves at least 25% of file reads vs retry under single overlap. Require all four at each N for a snapshot pilot. Reject on any violation. Report failed batches, opens of data files, extra directory acquisitions, mixed attempts, impossible permits, lost stable permits and stale permits at completion. Prefer retry for a strict completion contract only if no stale permits in the grid and no lost stable permits under the expected churn. No claim about updates after last read. Expect eager deletion and revocation to reverse the preference. Quiet control must be correct across strategies. Repeat from clean scratch and compare bytes. No sampling intervals for a finite census. Timing and deployment prevalence remain unknown.
