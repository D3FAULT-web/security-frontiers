# Claim ledger · 2026-12-26-R

Sources opened 26 December 2026, Jakarta. No code, figures or datasets copied from these documents.

| Kind | Claim and scope | Evidence |
|---|---|---|
| Documented fact | Successful replacement of an existing destination is atomic on the tested platform. An open descriptor survives rename. | Linux man-pages 6.20, 2026-02-08, [rename(2), DESCRIPTION](https://man7.org/linux/man-pages/man2/rename.2.html) |
| Documented fact | A directory descriptor is a stable directory reference, and relative lookup can start there. This says nothing about retention of child names. | Linux man-pages 6.20, 2026-02-08, [open(2), NOTES, Rationale for openat() and other directory file descriptor APIs](https://man7.org/linux/man-pages/man2/open.2.html) |
| API contract | The publisher uses same-filesystem replacement. | Python 3.12, documentation consulted 2026-12-26, [os.replace](https://docs.python.org/3.12/library/os.html#os.replace) |
| Hypothesis | Pinning saves at least one quarter of data opens and preserves complete snapshots under retained overlap. | [Prior protocol](PROTOCOL.md) and [fingerprint](protocol.sha256), local ordering only |
| Observation | At N=32, live permitted 32 requests denied by each complete release in the single-switch fixture. Pin and retry permitted none. | [Raw](results/raw.csv), deny/single, [reduction](analysis.py) |
| Observation | Pin returned 2,016 stale permits for revoke/single at N=32. Pin failed all 63 permit/purge batches. | [Summary](results/summary.csv) |
| Inference | Holding a generation fits bounded snapshot semantics when old files survive. Strict enforcement needs coordination through the protected operation. | Counterexamples above. The coordination mechanism was not tested. |
