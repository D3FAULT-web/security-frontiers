# Claim ledger · 2026-12-25-R

Access date for all sources is 25 December 2026 (Jakarta). These are living SQLite 3 documentation pages. The engine tested locally reported 3.55.0. The pages are not presented as frozen copies of that release.

## Documented facts

- [SQLite CREATE TABLE](https://sqlite.org/lang_createtable.html), section 5, ROWIDs and the INTEGER PRIMARY KEY, page revision 2025-04-30. The plain INTEGER PRIMARY KEY in this ordinary rowid table is an integer key. This supports the sequence-domain assumption. The model supplies explicit sequence numbers and never uses auto-assignment.
- [SQLite Transaction](https://sqlite.org/lang_transaction.html), sections 2 and 2.2, page revision 2026-02-18. Explicit transaction boundaries and immediate write transactions support grouping the check and mutation. Section 3 describes errors. The interruption control covers a Python exception only.
- [SQLite CREATE VIEW](https://sqlite.org/lang_createview.html), section 2, SQLite 3 live edition. A view names a query. The test deliberately grants the modeled legacy reader a separate table query. This is a design assumption about access.
- [SQLite DELETE](https://sqlite.org/lang_delete.html), section 1, SQLite 3 live edition. A predicate selects records to remove. The claim is limited to SQL results.

## Hypothesis

The [protocol](PROTOCOL.md) defines the 1.20 eight-scan cost ceiling and zero forbidden IDs with a trustworthy checkpoint. The local digest covers the design text only. It cannot prove publication time.

## Observations

- [Safety](results/safety.csv) and [repeat](replication/safety.csv) agree. Sum gap and tail for 96 blocked checked restores per arm. See stale for the joint rollback failure and complete for direct access.
- [Primary](results/summary.csv) and [repeat](replication/summary.csv) contain paired medians and intervals from [analysis.py](analysis.py). For decision-only medians filter [raw](results/raw.csv) to complete, 20000 rows and 50 percent, group by arm and divide median decision_ns by one million.

## Inference

Separate evidence of completeness and control of downstream visibility address different failure modes. Pilot checked replay where raw record reads remain possible. No source establishes these benchmark timings, compliance, protection against dishonest content or readiness for production.
