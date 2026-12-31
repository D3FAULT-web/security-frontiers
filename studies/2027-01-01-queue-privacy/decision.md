# Decision record · CONDITIONAL

**Prefer a minimal event at source with independent loss accounting.** If existing callers must send rich records, attach a replacing filter to the queue handler on Python 3.12 and keep the error callback payload-free. Retain a working prepare implementation with a tested payload-free callback if it already meets the contract. There was no measured exposure advantage to moving that pair.

## Causal contrast

QueueHandler calls prepare before enqueuing. The default failure path receives the input to emit. A replacement filter changes that input, while a fresh record created inside prepare leaves it intact. Holding the stock error path fixed, exposure fell 50 percentage points (24/48 to 0/48) with diagnostics on, above the 25-point threshold. Those 24 hits comprised 12 text and 12 argument cases. Extra fields and exception values yielded zero stderr hits in that comparison. No clean control fired. Diagnostics off eliminated all observed stderr hits but left the three stock handlers without counts for 120/120 drops each across both settings.

With counting enabled the exposure difference vanished. The paired median free-path increment of count_filter versus count_prepare was −0.020 µs, bootstrap interval [−0.706, +0.730] µs. The upper endpoint clears the +5 µs budget. This does not establish a speed advantage. On full queues the marginal medians instead favored count_prepare by 2.94 µs. The source arm saved record construction and was fastest here. The bootstrap describes block variability on one host. Repeated deterministic cases do not represent independent users.

## Availability and migration

For each arm 0/90 known events were lost under free capacity. All 30/30 new EXPORT identities became UNKNOWN. If that pattern persists, 1% new routes exactly consumes the identity-loss budget and 2% breaches it. This is arithmetic reweighting, not measured traffic. All 120 attempts per arm failed while full. The next attempt after drain succeeded in every arm. Counting cannot reconstruct a missing audit record.

1. Inventory the event vocabulary, queue handlers, propagation and sibling sinks. Budget one schema mapping per event family, one counter per handler and integration tests per output. Source migration also changes each emitter. No engineering hours measured.
2. Stage the new vocabulary before enabling producers. Measure unknown codes and counter deltas outside this logger. Require known routes, safe metadata and an approved loss budget. A per-process integer resets on restart and counts all emit failures together. Extend it for durable monitoring before wider use.
3. On drift above 1%, pause rollout and restore the previous approved schema or use a minimal source event. On saturation, drain or provision capacity and reconcile from a separately authorized durable event source. Never replay rich records to stderr. Reject this architecture for mandatory lossless audit.
4. Reopen the decision on any marker at a sibling output, a failed recovery, or an upper timing bound above budget. Recheck under production-shaped concurrency and independently inspected stderr capture in a disposable lab.

No formal proof or queue simulation. Evidence consists of live library calls, a bounded fixture grid, six two-attempt sequences and an explicit workload sensitivity calculation. Logging diagnostics may reveal additional metadata even after projection. The filter does not protect sibling handlers. This is an application design experiment, not a vulnerability claim.
