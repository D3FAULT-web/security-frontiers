# Decision record · CONDITIONAL

The protection boundary moved earlier. In all three traces only WIPEONFORK kept the arena readable and zero at both points under both registration orders. A reliable first reset removes the observed advantage. If absence is acceptable, exclusion also prevented a read of the pattern. Requiring a surviving pointer is a design choice.

The predeclared +250 µs threshold concerns the upper interval for paired median launch overhead vs child discard. It is neither a total launch deadline nor a tail guarantee. Four of eight cells passed, then six of eight on repetition. Only three passed twice (dense one page in both orders, dense 1024 pages late). Sparse and dense on one page execute the same writes, yet their gates disagree. This internal check argues against inferring a workload effect from the labels. Across both orders, no 4 MiB profile cleared both runs consistently. The clean validation with system Python 3.13.5 then passed only sparse early 1024 pages. No profile passed all three measurements. Keep the preregistered conditional classification for staging only. There is no validated rollout profile.

For 4 MiB dense late, the paired median was −451.349 µs [−778.287, −204.611] then −690.760 [−2144.507, +162.956]. A speed advantage is uncertain. For dense early it flipped from +55.755 to −262.645 µs. At 4 MiB sparse early the first trace recorded 41 median child minor faults with wipe versus 1,068 with explicit clearing. Fault totals include libc and instrumentation. The direct clear touches the whole arena even for a one-page consumer. We did not isolate each fault's origin.

## Deployment contract

1. Inventory every copy and first reader. Budget a dedicated page-rounded mapping per arena, up to 4095 bytes of rounding plus mapping metadata. Keep non-sensitive shared initialization state elsewhere. No cost estimate for application refactoring.
2. Check advice before populating memory. Refuse startup on error. Treat zero as uninitialized and require explicit initialization before using child state. A valid-looking zero can become a new logic error.
3. Test the actual libc, kernel, hooks and memory pressure in staging. Track startup refusals, p95 and p99, child writes and first-reader state. No worker may require inherited values in this range. Re-evaluate if plugin ordering changes.
4. On regression, stop worker creation and restart with sensitive data loaded only after worker creation, or a separately validated child initialization path. Never silently inherit the range. These recovery paths were not benchmarked.

Reject the pilot on a nonzero observation, unavailable required pointer, failed initialization or a changed parent. Broader adoption needs multi-host replication, realistic budgets including setup, tracked copies and stable tails. A strict launch SLO cannot be inferred from this test.
