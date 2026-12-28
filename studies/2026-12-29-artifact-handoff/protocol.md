# 2026-12-29-R | Protocol v1.0 | 29 December 2026 WIB

Written locally before running any trials. No public registration. Decision for a Linux service distributing a fixed release of a data artifact to multiple readers. Does freezing a descriptor justify staging it when each reader could verify its own bytes?

## Selection
| Candidate | User harm | Gap in the decision | Controls | Testability here |
|---|---|---|---|---|
| Artifact handoff | Wrong release consumed across workers | Manuals specify individual seals, not the cost crossover or delivery loss versus local verification | FD pinning, private verified buffers | High, real kernel |
| Durable version floors after reinstall | Old releases reaccepted | Trust anchor persistence depends on the installer | Persistent counters, external ledger | Low without an independent durable host |
| Redacting telemetry before batching | Disclosure across sinks | Utility depends on language and context | Schema allowlist, field removal | Synthetic labels alone give weak external validity |

Choose the first for a direct mechanism test and a falsifiable resource tradeoff. Prior art includes Linux file sealing and fs-verity. Contribution limited to the comparative workload, fault attribution and decision rule. No priority claim.

## Boundary and properties
A trusted distributor knows the exact release length and authenticated SHA-256 out of band. A cache updater can replace a name or change a regular file. A downstream holder of a writable staging descriptor can err after validation. Neither controls the kernel, verifier, trusted reader code, digest or private memory. No code execution, parser, remote target, signing service, path traversal or untrusted device. Only generated repeated bytes in a temporary directory. The release remains authorized for the batch. Latest-version semantics would require another design.

Safety means every consumed byte string equals the expected release. Availability means every requested reader gets that release when initially correct. Count clean and identical-replacement denials as false rejects. Count denials after source changes separately as missed deliveries. Reject an initially wrong release. Fail closed on unavailable sealing, no silent downgrade.

## Plan
Use one process and sequential logical readers on the same runtime. Model event order by explicit barriers using real file operations. After initial preparation and before readers, try one of clean, identical rename, different rename, same-length source overwrite, staged overwrite, staged shrink or staged growth. Also test initially incorrect bytes. Stage mutations apply only to designs exposing a writable staging handle. Use 4 KiB and 1 MiB, 1, 2, 4, 8 and 16 readers. Exact comparisons in correctness mode. No random race probabilities. Include a separate child-process seal check.

Compare pin and verify once, per-reader validation of private bytes from the pinned FD, one immutable Python bytes object, a sealed memfd verified after sealing, and the identical staging implementation without seals. Every reader processes the full buffer via CRC32 as a workload only. Same logical limit of 1 MiB per artifact and one retained payload copy beyond source and transient I/O buffers. No RSS claim. The private object is a strong same-process control, unsuitable as a direct descriptor interface.

Time clean batches including open, setup, digest checks, reads, workload and close. Exclude fixture creation, oracle setup and result logging. Two warmup blocks then 31 shuffled paired blocks per cell, seed 2912. Report median times, median paired sealed / per-reader ratio with percentile 95% paired-block bootstrap interval (2000 resamples), conditional on this machine. No multiple-test or fleet inference.

## Decision before measurement
H0 for each size and fan-out is that sealing fails to save at least 15% batch time over per-reader verification. Require upper interval below 0.85 for a useful win. Report reversals and all cells. Reject sealing for any wrong delivery, clean false rejection, accepted bad input or successful staged modification. Require full delivery on initially valid fixtures. Require the unsealed ablation to expose a wrong delivery and private bytes to stay safe, else inconclusive. Conditional pilot only in passing descriptor cells if a win exists and some cells fail or private bytes are faster. Adopt across tested descriptor cells only if all win and private bytes are no faster. Without any win reject on cost. Unsupported platform means blocked measurement. Re-evaluate with IPC and production memory limits before deployment.
