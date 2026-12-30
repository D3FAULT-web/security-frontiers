# Claim ledger

All references opened 2026-12-31 WIB. SQLite's rolling documentation is not pinned to the local binary. Section names identify the text consulted.

| Kind | Claim | Evidence and version |
|---|---|---|
| Documented | VACUUM INTO produces a compact copy and purges deleted content. This says nothing about keeping or hiding live key history. | [SQLite 3, VACUUM §2.1](https://sqlite.org/lang_vacuum.html) |
| Documented | Statistics do not track every data change. Full ANALYZE can refresh them. | [SQLite 3, ANALYZE §3](https://sqlite.org/lang_analyze.html), page updated 2026-04-21 |
| Documented | The leading number in stat1 estimates index cardinality. | [SQLite file format 3, sqlite_stat1](https://sqlite.org/fileformat2.html) |
| Documented | An AUTOINCREMENT table tracks the largest inserted key in sqlite_sequence. Editing it can change allocation. | [SQLite 3, AUTOINCREMENT §3](https://sqlite.org/autoinc.html) |
| Observed | Refresh removed the stat1 difference but the sequence still differed in all 48 dual-layout comparisons. | SQLite 3.55.0, results/raw.csv and results/pairs.csv |
| Observed | A disposable write after spike chose 129 on rebuild and 1000001 on clones. | tests.py, test_read_only_limit |
| Inferred | An export contract should specify all recipient-visible metadata. Copying approved values into a new schema can narrow that contract. | This fixed schema and paired test only |
| Open | Other versions, extensions, row interleavings, secret-bearing approved IDs, timing, disk remnants and concurrent writes. | No evidence here |

The engine is behaving as documented. A high key need not count people, transactions or even successful auto-generated IDs. The experiment tests application release policy.
