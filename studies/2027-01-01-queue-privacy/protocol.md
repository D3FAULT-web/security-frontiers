# 2027-01-01-R · v1 · Protocol before measurement

## Selection
Three live design decisions, scored 1–3 by judgment in order of reach, unresolved implementation boundary, comparator quality and local test fidelity.

| Candidate | Scores | Reason |
|---|---|---|
| Privacy at a logging queue | 3/3/3/3 | Operators may scrub the serialized record but diagnose drops on a different stream. CPython exposes both paths. |
| AI tool approval across schema upgrades | 3/3/2/1 | An emulator would assume client caching and approval behavior. |
| Disk quotas for tenant recovery | 3/2/3/1 | A shared host cannot safely reproduce a full production volume here. |

Prior work and documentation in claims.md describe minimization, replacement filters and queue failures. The contribution is a paired failure-path and loss-accounting experiment, with no priority claim.

## Contract
A trusted service emits synthetic events from trusted routes. User content may enter message text, arguments, extras or exception values. An operator or downstream processor can see queue records, final output and stderr, but cannot inspect process memory. Queue capacity is one. The consumer can stall. Code, call sites, route classification, runtime and clocks are trusted. No malicious Python objects, concurrent mutation, other handlers or arbitrary code. Approved payload is exactly one of READ, WRITE and DENY. Routine runtime metadata is allowed, private markers are forbidden. An unknown route is a legitimate new event outside the current schema. Emit UNKNOWN and count utility loss if its identity changes. Full queues must reject nonblocking and count every loss for an independent observer. A diagnostic string alone is not a reliable counter. No durability claim.

## Arms and trials
Use CPython 3.12 logging.Handler.handle and QueueHandler with a real queue.Queue. Apply the same projection at consumer only (sink), in prepare (prepare), or in a replacement handler filter (filter). Cross prepare and filter with an integer-only handleError override (count_prepare, count_filter). Include source minimization with counter (source) as the preferred feasible upstream control. Send identical input, allow one enqueue, drain synchronously after each attempt. Source builds a fresh safe event at origin. No actual collector, listener thread or multiprocess transport. Inspect complete queued record dictionary, consumer output and redirected stderr separately.

Enumerate 6 arms × 5 placements (clean negative control, text, argument, extra, exception) × 4 routes including new EXPORT × 2 queue states × 2 raiseExceptions settings × 3 repeats. Factorial coverage is deterministic, no population confidence inferred. Check the full→drained transition separately. Primary comparison holds counting off and moves projection only. Counting on is the ablation for residual benefit. Diagnostic suppression is a competing control. Report known-route false rejection, drift loss, drop accounting and residual markers. Expected control: clean never exposes a marker, sink sees private content in the queue.

## Hypotheses and decision
H0: moving projection from prepare to filter reduces full-queue stderr marker frequency by less than 25 percentage points across the four private placements with diagnostics on. Refute at or above 25 pp in this grid only. H0-cost: count_filter adds more than 5 microseconds per accepted event versus count_prepare. Time 21 paired blocks of 400 attempts per arm after warm-up, shuffled seed 2718, argument/READ, diagnostics off, both states. Include record construction, handling, drain, projection at sink and counter, exclude prefill and instrumentation. Use median paired per-event difference and percentile bootstrap 95% interval (5000 block resamples, seed 42). Require upper endpoint <=5 us. Treat latency as host-specific.

Reject count_filter if any marker, known-route loss under free capacity, missed drop, failed recovery, or timing gate failure. Invalidate if controls fail. Require loss of exact identities <=1% at deployment, so sweep unknown shares 0,1,2,5,25 percent by arithmetic weighting of measured free-queue classes. If successful only in a bounded schema or tied by a cheaper control, recommend CONDITIONAL. If no primary effect, withdraw the placement argument. Prefer source minimization where feasible. No claims about unseen encodings or overall log safety.
