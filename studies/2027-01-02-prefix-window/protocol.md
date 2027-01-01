# 2027-01-02-R · Protocol 1.0 · frozen before measurement

## Choice
Judgments on a 1–5 scale, not prevalence estimates.

| Problem | User impact | Unresolved implementation choice | Baselines | Local fidelity |
|---|---:|---:|---:|---:|
| Duplicate irreversible worker effects after recovery | 5 | 4 | 5 | 5 |
| Rebuild provenance after losing a signing service | 5 | 4 | 4 | 2 |
| Cross-tenant GPU cache erasure | 5 | 4 | 3 | 1 |

The first can be tested across real process exits with a real storage engine. The others need service or device evidence outside this environment. This is about receiver state after retries, distinct from logging, deletion recovery or policy composition.

## Boundary
A trusted sequencer assigns immutable, dense positive signed-63-bit IDs starting at one per authenticated stream. The dispatcher may repeat, delay, reorder or withhold valid requests and lose replies. The receiver may die. Protect a non-idempotent local counter and the right of each distinct authorized request to increment it once. One independent stream per database, one writer, commuting effects, no need to replay replies. The sequencer, identity binding, disk and transaction manager are trusted. No external effects, database rewind, forged IDs, producer resets, clock rollback, power loss or multi-region guarantees. A missing ID is deliberately tested as a liveness failure.

## Policies and common budget
Use SQLite DELETE journal, synchronous FULL, one immediate transaction per delivery, 4 KiB pages. Every policy gets the same requests, no extra retries, a 1 MiB final database budget per timed stream and the same runtime. Compare permanent unique receipts (reference), receipts expiring at age >=300 logical seconds, highest-seen trailing bitmap W=32 and proposed contiguous-prefix bitmap W=32. Change only the bitmap anchor and associated admission rule between the latter two. Prefix admits the next W positions beyond the complete prefix and defers higher ones. Trailing rejects IDs at least W behind the maximum. Neither may forget completed work. No service is emulated beyond these stated rules.

## Fixed tests
* For IDs 1..96 place ID 1 after d successors for d in 0,31,32,33,63,95. Also reverse all and omit 1 permanently in separate cases. Deliver the same list at t=0 and t=1, then sorted at t=302. Record decisions, actual counter deltas, legitimate denials on first presentation, duplicate effects and outstanding distinct delivered IDs after each pass. Ordered immediate retries are negative controls. Only the last pass crosses expiry.
* Crash a child just before and just after commit for ID 1, reopen and retry immediately. Split receipt and effect commits in a separate exact-ledger positive control, effect first, exit between commits.
* Exhaust every length-six word over IDs 1..5 at W=3 for both bitmap rules. Check no repeated apply, then send sorted 1..5 once and count incomplete histories. This is a finite check of transition code only.
* Seven seeded shuffled policy blocks (seed 270102), fresh database each, ordered 1..2048, same logical second. Time whole ingest excluding setup and reporting. Record mean microseconds per request per block and final main file bytes. Report median paired prefix/exact time ratio and range. Also report state rows. No latency percentile or fleet inference.

## Decision before observing data
H0 for the boundary case d=32 is that prefix recovers no additional distinct ID over trailing by the end. A single additional legitimate operation per 96 matters for this workload. Disprove the proposal if prefix repeats an effect, loses a committed effect on restart, fails sorted repair on complete streams or misses any first presentation at d<32. Require >=50% main-file savings against permanent receipts at 2048, median paired time <=1.30x and the file budget. If safety and cost pass and the boundary improves, ADOPT only if even the permanent hole costs no progress relative to exact. Otherwise CONDITIONAL for dense streams with guaranteed repair. REJECT on safety, cost or benefit failure. Missing or invalid measurements mean INCONCLUSIVE. The split control must duplicate. Timing gates describe this host only.
