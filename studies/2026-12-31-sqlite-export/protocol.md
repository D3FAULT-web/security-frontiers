# 2026-12-31-R · Pre-measurement protocol v1

Written before running any export. Local specification, no external timestamp authority.

## Choice

| Candidate | User harm | Open decision | Credible comparators | Testability here |
|---|---|---|---|---|
| Offline tenant extracts | Disclosing another account's scale or retained data to recipients | Does page compaction suffice when live metadata depends on history? | Filter and compact, refresh, stream | Actual engine and exact paired files |
| Shared AI response caching | Cross-account context exposure | Which reuse boundaries preserve utility? | Per-principal partitions, no cache | Synthetic prompts cannot establish realistic hit rates |
| Memory quotas for parsers | One job starves other jobs | Where to enforce limits? | Worker limits, cgroups | No guaranteed independent host pressure control |

Choose extracts for an observable release decision. Prior work here covered deletion replay during restore, not a read-only recipient observing two otherwise equal exports. SQLite documents page reclamation, planner state and key history separately. Test the joint consequence and cost of two rebuilds. No priority claim.

## Contract

Trusted exporter, local engine, schema owner and private staging. Immutable, well-formed synthetic source. One public tenant, one excluded. A recipient sees the entire closed output file, including headers, never staging, host, logs or runtime. Protect forbidden payload, volume and high-water history beyond what approved rows already imply. IDs are expressly public and held fixed. A valid release must open, pass integrity_check, preserve every approved tuple in ID order and its lookup index, and contain no forbidden marker. No need to support future inserts, preserve plans or continue source key allocation. Availability means every valid request succeeds. A failed check must block release. No network, production, malicious schemas, concurrent mutation, power loss or storage erasure claims.

## Design and falsifiers

Within each block compare four worlds to reference zero hidden rows. Small adds 8, bulk adds 4096, spike inserts then removes one high ID before source statistics, repeat recreates reference independently (negative control). Layouts cross AUTOINCREMENT and full source ANALYZE on/off. Retain 128 or 8192 rows. Eight blocks per layout and size. Randomize worlds and methods per block using Python Random(311226). No warmup removal. Same input per method, 4096-byte pages, DELETE journal, FULL sync, secure_delete ON, one process, fresh destinations. Clone with online backup to memory, delete excluded rows then VACUUM INTO. Refresh adds only full ANALYZE after delete. Stream copies explicit columns to fresh schema through Python. Proposal uses the same schema and ordered selection through attached SQL INSERT SELECT. Build index after load for both. Compare exact closed bytes via SHA-256 plus direct byte equality, record sequence and stat1 separately. Equality is required within method, never across methods. Varying one layout flag isolates each history source. No probabilistic secrecy claim.

H0: attached projection reduces unequal pairs by less than 25 percentage points versus refresh in the dual layout across small, bulk and spike. Reject this practical null only at or above that reduction with zero unequal proposal pairs in all layouts, no control mismatches, no marker, wrong output or legitimate denial for proposal. A control mismatch makes attribution inconclusive. Reject proposal on a safety failure. No uniqueness claim if stream ties. For each retained size and world in dual layout require median proposal time at most 1.5 times stream, at most 100 ms and file at most 1.10 times stream. Otherwise exclude that cell. CONDITIONAL for partial coverage or absent write equivalence, REJECT if no cell qualifies. Compare to refresh timing across retention ratios to seek crossover. Clock export including connection setup, clone or attach, finalization and close, excluding fixture and common independent audit. Report observed range and paired wins, no IID assumption or extrapolation. Model no distributed protocol. Exercise fail-closed validation with intentionally wrong output and missing index.
