# 2027-01-03-R • Context edges v1.0 • 3 January 2027 WIB

Frozen before measurement. Should a detached job dispatcher allocate two independent allowlisted contexts, one for work and one for completion?

## Selection
|Candidate|User consequence|Unresolved design choice|Controls and feasibility|
|---|---|---|---|
|Async tenant context|Private request data in shared services, lost audit correlation|Can a second registration or a worker write defeat task-only filtering? API semantics known, joint service contract needs a test.|Native runtime, independent callback, explicit arguments and scrubber, fully local|
|AI retrieval cache segregation|Wrong tenant receives a cached answer|Tenant key vs policy epoch depends on invalidation contract|Local cache easy, representative permissions and real hit distribution missing|
|Backup retention during rotation|Recovery loses a required key reference|Overlap vs restore window|Synthetic key labels possible, no independent custody system|

Choose the first for direct runtime evidence and an actionable migration choice. No model inference or real tenant traffic.

## Contract
A trusted dispatcher accepts a synthetic immutable job trace from request A. Detached service work and its completion observer may read that trace but neither may see request private fields (known principal or new plugin field) from A or registering request B. A worker may set its own private principal after entry. Completion must never see that value. Cooperative middleware reads ambient variables. No hostile code, other channels, trace validation failures or process isolation claims. Parents reset after registration. Test a second service profile where both consumers also require ambient locale. A legitimate job fails if either consumer lacks the expected trace or required locale. Count this independently of forbidden reads. For cancellation and error, the expected termination itself is legitimate and observation must complete.

## Design and falsification
Cross five environments (clean, known only, known plus plugin, worker write only, combined), three outcomes (success, raised error, cancellation after entry), and three registrations (early A, early B, B after termination). Each cell has 32 jobs per policy in concurrent batches. Score both service profiles on identical observations. Inspect both edges. Early registration precedes worker entry. Late registration follows termination. No retries. Clean is negative control. Compare default capture, copied contexts clearing the known field at both edges, empty contexts with explicit trace at both consumers, independent trace projection, projection at task alone and reuse of one projected context. Same immutable strings and runtime. Explicit route assumes both consumers can be modified. Locale is deliberately outside all trace-only interfaces. Test a locale extension separately.

Null for deployment: projection fails to reduce the worst affected cell by at least 50 percentage points versus both known-field clearing and task-only projection (pairwise maximum absolute improvement in a cell), or sacrifices any trace-only job. Require zero forbidden observations, zero trace failures and parity on both endpoints with explicit delivery for trace-only use. Reject universal deployment if any locale-dependent failure occurs. Any safety failure rejects the proposed scope. Missing evidence is inconclusive.

Budget: median paired incremental wall time <= 5 microseconds per job versus explicit delivery, including dispatch, worker yield, completion and instrumentation. 25 randomized complete blocks of 512 normal combined early-A jobs per arm, batches of 32 after one warm batch each. Seed 103. Bootstrap 95% percentile interval on paired block medians (4000 resamples), report spread. If interval straddles ceiling, defer. Above budget reject. Passing with a narrower supported contract yields CONDITIONAL, otherwise ADOPT. Timing is host-specific. Counts are exhaustive over chosen cells, repeated jobs are not independent population samples. No formal proof or simulated rates.
