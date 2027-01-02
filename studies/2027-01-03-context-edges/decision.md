# INCONCLUSIVE • keep the rollout gate closed

Independent projection passed both functional gates for trace-only consumers. Explicit delivery tied it, so there is no observed security advantage over changing both consumers to accept a trace argument. A dispatcher with existing ambient trace readers can evaluate projection in staging. A new interface can use explicit delivery.

## What changed the answer

With ordinary omitted callback context, 864 of 1,440 task-only jobs exposed private markers at completion despite zero at worker entry. This matches exactly the three request-bearing environments. Clearing a known field missed the plugin marker in two environments (576 jobs). Reusing the projected context exposed the worker write in two environments (576 jobs), even with perfect trace fidelity. All 288 clean jobs per policy had zero private reads. Across both runs, pair and explicit each had zero forbidden reads and zero trace failures in 2,880 jobs per policy. The largest paired improvement against each required comparator was 32 of 32 jobs in a cell, above the 16-job gate. For example, plugin / ok / early_A distinguishes both.

The first adapter explicitly supplied None. Its task-only completion saw private fields in 672 jobs (384 early worker-write jobs plus 288 late request-bearing jobs). With the keyword omitted, early B instead inherited B. The comparison concerns argument handling and timing of registration. There is no evidence here of hostile access. See [amendment](amendment.md).

|Run|Median paired extra µs/job vs explicit|Block bootstrap 95% interval|Min to max difference|Gate|
|---|---:|---:|---:|---|
|Original|+0.992|−5.669 to +5.466|−67.907 to +41.590|INCONCLUSIVE|
|Omitted keyword|−0.400|−1.793 to +4.958|−18.714 to +19.654|CONDITIONAL|

These are medians of within-block differences, not differences of arm medians. One interval extends past +5. Timing varied substantially within and across runs, including arms untouched by the amendment. No speedup inference. Block resampling assumes exchangeability and cannot account for systematic host drift. Logical coverage is deterministic within the matrix. Job counts are not independent risk estimates.

## Operating limits and recovery

Reject the unchanged trace-only policy wherever locale is mandatory. Both narrow routes failed that contract on all 1,440 jobs per run. Even one such job violates zero tolerated drops. In clean early A the default met both requirements, whereas projection lost locale. The extended fixture passed one job in each of 45 cells by supplying approved English explicitly. This is a fixed-language control, not a multilingual deployment test.

Migration requires inventorying ambient dependencies, validating trace origin, changing both scheduling sites, allocating two contexts per job and testing every observer. Projection trades dependency breakage for a narrower data surface. Avoid mutable payloads, raw user identifiers and diagnostics carrying private state. No isolation from globals, closures, task result inspection, exception contents or malicious code. Separate processes may be required for that threat.

Canary only on synthetic work. Stop on any marker or correlation mismatch. Drain in-flight work using its original contract, route new jobs through tested explicit arguments, quarantine unsupported profiles and replay only idempotent jobs after review. Do not fall back to blanket inheritance. Reconsider after independent fixed-load runs with both upper limits at most 5 µs, a validated field schema and successful tests with real middleware in a controlled staging environment.
