# 2026-12-30-R · Design freeze v1 · 30 December 2026 WIB

## Decision and alternatives

For a single-threaded Linux supervisor using glibc fork, should a private scratch arena be reset by the kernel before child callbacks, or is an ordered child reset enough? A fixed pointer is part of the callback ABI. A clean check at normal child entry could miss an earlier failure. This timing question differs from artifact handoff, restore and policy consistency.

| Candidate | User impact | Unresolved implementation decision | Comparators | Testability here |
|---|---|---|---|---|
| Fork boundary | Workers inherit sensitive in-memory state | Which reset preserves early pointer access across initialization orders? | Child discard, explicit reset, exclusion with rebind | Actual kernel and libc, exact bytes |
| Tenant memory quotas | Noisy neighbors can stall workers | How much reserve survives reclaim? | hard limit, throttle | Requires delegated cgroups and representative contention |
| AI output privacy | Logs can retain sensitive fragments | Where to redact streaming fragments? | whole-message, streaming | Synthetic strings give a weak semantic oracle |

Choose the first for a strong oracle and four runnable policies. Linux already supplies the primitive. The contribution is a paired test of confidentiality, pointer continuity and cost at two different observation points. No priority claim.

## Scope and failure rules

Trusted supervisor, libc and kernel. A cooperating library may register a legitimate read-only initialization callback before our reset and accidentally consume inherited state. It must see an addressable zero-filled buffer. Only the parent's dedicated private anonymous allocation is protected. No hostile parent code, arbitrary memory inspection, credentials, external targets, multiple threads, signals, exec, shared mappings, stack copies or physical erasure claim. Synthetic nonzero bytes only. Parent must remain unchanged. Child must also see zero at entry and be able to write its own state. Missing memory counts as a denied legitimate read, separately from any nonzero read. Any infrastructure error invalidates the run.

## Paired design

Register observer before reset (early) or after reset (late). Same single-threaded C executable, one child at a time, prefilled 1 or 1024 base pages. Compare WIPEONFORK (wipe), child MADV_DONTNEED (drop), child explicit_bzero (clear), DONTFORK plus child anonymous rebind at the same address with MAP_FIXED_NOREPLACE (omit). Check address availability without dereferencing a missing range. Unprotected inheritance (plain) calibrates the sensor. Keep an ordinary one-byte copy outside the arena in every trial as a negative scope control. Disable only wipe with KEEPONFORK (undo). Exercise unsupported setup with a deliberately unaligned request, refusing launch on error.

Correctness runs scan every byte at both points and verify the parent. Five trials per size, order and policy including controls. Performance runs use the four policies only, sample the first byte at both points and write one byte on the first page (sparse) or every page (dense). 31 paired blocks per size, order and workload, randomized policy order with Python seed 301226. Measure monotonic wall time from fork call through child exit and wait, including callbacks, excluding setup and parent check. Record child minor faults. No warm-up exclusions. Report median paired deltas, empirical p95 and 95% percentile bootstrap intervals for median deltas (2,000 block draws, seed 301227). These describe local noise only. Report both orders separately. No population estimates from fixed schedules.

## Falsification

Null for this grid — at least one alternative matches wipe on both zero non-disclosure failures and zero denied reads across orders, or wipe fails either invariant. Require a difference in every early full-scan replicate against each alternative on at least one axis, zero false denials and no parent change for wipe. Reject for a safety or availability failure. If matched across orders, reject the need for a distinct policy. Check whether guaranteed late observation removes the advantage. For a conditional pilot require the upper interval for median extra time vs drop at most 250 microseconds in each declared cell (one quarter of an illustrative 1 ms launch allowance). Exclude cells over budget. Reject if none qualify. No unconditional adoption from one machine. Report cost reversals even when safety disqualifies the cheaper option. No extrapolation to production tails.
