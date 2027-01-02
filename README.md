# Security Frontiers

Reproducible experiments on the cost, effectiveness and operational limits of security controls. Each study starts with a decision that an engineer might have to make and includes an experiment that could change that decision.

## Studies

| Date | Question | Evidence |
| --- | --- | --- |
| 2027-01-03 | [Can a clean task still have a contaminated callback?](studies/2027-01-03-context-edges/README.md) | [Protocol](studies/2027-01-03-context-edges/protocol.md) · [Matrix](studies/2027-01-03-context-edges/results/edges.svg) · [Decision](studies/2027-01-03-context-edges/decision.md) |
| 2027-01-02 | [Which end of a replay window should move?](studies/2027-01-02-prefix-window/README.md) | [Protocol](studies/2027-01-02-prefix-window/protocol.md) · [Recovery](studies/2027-01-02-prefix-window/results/recovery.svg) · [Decision](studies/2027-01-02-prefix-window/decision.md) |
| 2027-01-01 | [Can a full logging queue undo redaction?](studies/2027-01-01-queue-privacy/README.md) | [Protocol](studies/2027-01-01-queue-privacy/protocol.md) · [Exposure counts](studies/2027-01-01-queue-privacy/results/paths.svg) · [Decision](studies/2027-01-01-queue-privacy/decision.md) |
| 2026-12-31 | [Can identical rows reveal different tenant histories?](studies/2026-12-31-sqlite-export/README.md) | [Protocol](studies/2026-12-31-sqlite-export/protocol.md) · [Paired exports](studies/2026-12-31-sqlite-export/results/pairs.svg) · [Decision](studies/2026-12-31-sqlite-export/decision.md) |
| 2026-12-30 | [What can a child read before fork returns?](studies/2026-12-30-fork-boundary/README.md) | [Protocol](studies/2026-12-30-fork-boundary/protocol.md) · [Outcomes](studies/2026-12-30-fork-boundary/results/outcomes.csv) · [Three runs](studies/2026-12-30-fork-boundary/decision.md) |
| 2026-12-29 | [What survives between verification and the last read?](studies/2026-12-29-artifact-handoff/README.md) | [Protocol](studies/2026-12-29-artifact-handoff/protocol.md) · [Fault matrix](studies/2026-12-29-artifact-handoff/results/faults.csv) · [Cost](studies/2026-12-29-artifact-handoff/results/cost.svg) |
| 2026-12-26 | [Can two valid policies produce an unintended grant?](studies/2026-12-26-policy-snapshot/README.md) | [Protocol](studies/2026-12-26-policy-snapshot/PROTOCOL.md) · [2,160 trials](studies/2026-12-26-policy-snapshot/results/raw.csv) · [Outcomes](studies/2026-12-26-policy-snapshot/results/outcomes.svg) |
| 2026-12-25 | [Can a restore bring deleted records back?](studies/2026-12-25-restore-gate/README.md) | [Protocol](studies/2026-12-25-restore-gate/PROTOCOL.md) · [648 trials](studies/2026-12-25-restore-gate/results/raw.csv) · [Replication](studies/2026-12-25-restore-gate/replication/summary.csv) |
| 2026-12-24 | [When does tool discovery cost more than the catalog?](studies/2026-12-24-tool-discovery/README.md) | [Protocol](studies/2026-12-24-tool-discovery/PROTOCOL.md) · [7,680 synthetic observations](studies/2026-12-24-tool-discovery/results/events.csv) · [Summary](studies/2026-12-24-tool-discovery/results/summary.csv) |

![Measured tool discovery context costs](studies/2026-12-24-tool-discovery/results/cost.svg)

## Verify the first study

Run the following from the project root with Python 3.12. Verification of the committed trace requires only the standard library.

```sh
cd studies/2026-12-24-tool-discovery
python verify.py
```

For a fresh measurement, follow the study README. Its reported token counts refer only to simulated discovery messages. This project uses isolated fixtures, no deployed targets and no model credentials.

## Evidence standards

Document the hypothesis, threat model and failure condition before measuring. Link claims to primary sources and raw records. Disclose assumptions, counterexamples and the scope of each recommendation. Keep private drafts and sensitive data out of this repository.
