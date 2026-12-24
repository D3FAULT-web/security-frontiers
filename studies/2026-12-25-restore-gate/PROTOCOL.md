# 2026-12-25-R | Design recorded before measurement

25 December 2026, Jakarta. Local design record, no external timestamp service.

| Candidate | Impact | Evidence gap | New contribution relative to the index | Testability |
|---|---|---|---|---|
| Privacy during backup recovery | Batch release can affect an entire restored population | How much delay buys protection across independent readers? | Separate log completeness from reader coverage | High, real SQL and file copies |
| Identity during offline revocation | One stale decision can retain privileges | Distribution of outage lengths unknown | Different asset but adjacent to the previous permission study | Medium, depends on modeled outages |
| Signed release rollback policy | Affects every downstream installation | Emergency downgrade frequency unknown | Compare rollback exceptions with pinned floors | Medium, meaningful rollout needs fleet traces |

Select recovery. No claim of global novelty. A deletion already acknowledged after a snapshot must remain effective when that snapshot returns. Assume a frozen cut, unique stable IDs, trusted event contents and independently durable last sequence H starting at 1 (empty H=0). Operators may receive a truncated or gapped feed. A legitimate legacy consumer may directly read the released table. No malicious DBA, file access, concurrent writes or physical sanitization claim.

**Hypothesis.** A gate checking exactly sequences 1..H and applying deletes in one transaction before release will prevent all forbidden IDs on both read paths, retain all allowed IDs on complete inputs and refuse incomplete inputs. With complete feeds at 1% and 50% deletion density it will cost at most 20% extra median paired elapsed time vs a similarly gated view after eight full ID scans, at both sizes. Test the opposite after just one scan. Budget is an engineering assumption. Reject the general performance claim if any primary cell fails. Require both safety and budget for broad adoption. Never trade exposure for speed.

**Comparators.** Replay every delivered deletion transactionally without checking H. Alternatively check H and install a filtered SQL view over the same indexed log. Compare both with checked transactional replay. Give all the same snapshot, staged log, H, settings and read requests. Direct reads are a separate coverage fault. Score compliant reads independently.

**Matrix.** 2,000 and 20,000 synthetic rows, 0%, 1%, 50% erased, 12 paired seeds 2500..2511, shuffled arm order. Complete, last event missing, middle gap. Skip impossible faults for empty logs. Stress shared rollback of H and tail together, outside assumptions. In controls check an empty feed, a missing checkpoint, duplicates, and interruption before commit. No tuning after timing.

**Measurement.** Time decision through commit, then one and eight cumulative routed ID scans including fetching, excluding fixture copy, staging, audit and direct read. Record forbidden IDs and lost survivors by set difference, blocked restores separately. Report paired ratios of total times, median and 95% percentile bootstrap interval over paired seeds (5,000 draws, seed 812). Intervals describe local variation. No rate extrapolation to incidents. Incomplete input released by checked replay, a false block on valid input or any wrong ID within scope fails the safety rule. A stale checkpoint is expected to break the guarantee.
