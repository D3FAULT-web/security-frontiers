# CONDITIONAL · Keep permanent receipts by default

Use prefix only for a dense, non-reused stream with independently recoverable gaps, durable redelivery, reorder-tolerant effects and a measured reason to bound receiver history. Keep exact receipts for sparse workflows, tight first-attempt deadlines or unrepairable holes.

## What changed the decision

| Order | Prefix refused on first pass | Prefix missing at end | Trailing missing at end |
|---|---:|---:|---:|
| Ordered or 31 successors before 1 | 0 | 0 | 0 |
| 32 successors before 1 | 33 | 0 | 1 |
| Reverse 96 IDs | 64 | 0 | 64 |
| ID 1 absent, 95 others delivered | 64 | 64 | 0 |

At 32, ID 33 arrives one position too early for prefix. When ID 1 arrives, the complete run ends at 32. IDs 34–64 fit, but 65–96 wait behind 33. Thus one extra recovered ID versus trailing costs 33 first-pass deferrals. The immediate second pass clears them. Trailing already considers ID 1 stale. This contradicts the narrow deterministic null. At 31 neither pays a penalty. With ID 1 permanently absent prefix applies only IDs 2–32. The missing 64 exclude the undelivered ID itself. Exact finishes every case on the first pass. None of those three policies repeats an effect. TTL repeats 767 effects across eight late passes. Immediate ordered retries are harmless for all four.

## Separate kinds of evidence

* **SQLite.** Eight atomic exit/retry pairs end at one increment. Four exits before commit reopen at zero. Four after commit reopen at one. The deliberately split exact control reopens at one and ends at two. These are process exits on either side of commit, never during disk writes.
* **Bounded exploration.** At width three, 15,625 length-six histories per bitmap followed by sorted repair give zero repeated effects. Trailing leaves work incomplete in 12,145 histories, prefix in zero. These counts describe a finite enumeration, not a probability distribution for real traffic.
* **Reasoning.** Prefix represents exactly the set {1..a} plus marked offsets above a. Setting a previously clear position adds one ID. Consuming consecutive low bits moves those IDs into the prefix without removing any from the represented set. Other transitions leave the set unchanged. Induction under atomic commit gives at-most-once application in this model. Ascending repair of the full dense range always encounters each missing ID at offset zero or already covered. Without repair there is no liveness bound. With an initial permanent hole, at most W−1 later IDs fit. Arbitrary sparse histories over N IDs have 2^N possible completed subsets, so a fixed bitmap cannot distinguish all of them without extra constraints or storage.
* **Cost.** At 2,048 operations prefix and trailing use 8,192 bytes each versus 28,672 for exact and TTL. The 71.43% reduction excludes journal peaks and upstream storage. Median block means were 27.459 µs for prefix and 32.523 µs for exact. The paired median ratio was 0.8768 (0.7811–0.9380). A second retained series gives 0.8763 (0.8242–2.4246). An intermediate smoke replay also gave a median above one (1.0189, transient timing only). Do not infer a speedup or a tail latency guarantee. All measured medians cleared the 1.30 gate in these runs. Timing excludes retries. Deterministic scenarios have no sampling interval. Host noise, small files and a single workload limit transfer.

## Operations

Budget for a persistent sequencer, per-stream isolation, a retry spool, auditing and reconciliation. Shadow against exact receipts first. Freeze writes, verify the contiguous prefix from durable receipts and encode only in-window completions. If any higher completion exists, drain gaps or keep exact. Retain a shadow journal during rollout. Monitor oldest hole age and deferred depth. A faulty producer can stall a stream by skipping an ID. Pause that stream and reconcile with the authoritative log. Never advance a prefix on a timeout. For rollback, quiesce and reconstruct exact receipts from the verified prefix and bits plus the journal before resuming. Never start an empty ledger against old deliveries.

Withdraw the recommendation on any unexplained hole, non-atomic external effect, identity reuse, insufficient recovery deadline or paired median above budget. Reconsider wider deployment only after adversarial delivery schedules on operator traces, crash tests during commit and full sender-plus-receiver cost measurements.
