# Claim register

Primary documents opened 2027-01-02 WIB. Rolling pages have no pinned release. The references support design choices only.

| Source fact | Version and location | Scope |
|---|---|---|
| RIFL identifies retries with a client and sequence number, and requires durable completion records coupled atomically with mutations. | Lee et al., [Implementing Linearizability at Large Scale and Low Latency](https://web.stanford.edu/~ouster/cgi-bin/papers/rifl.pdf), SOSP 2015, §3, PDF p.3, RPC identification and completion record durability | Our effect-only ledger does not return past results or implement leases, migration or RIFL. |
| The conventional receive window drops values below its lower edge and checks bits for in-window arrivals. | [RFC 6479](https://www.rfc-editor.org/rfc/rfc6479.html), January 2012, §1, p.2 | Trailing uses the conventional rule, not the RFC's ring optimization. No network implementation tested. |
| Selective acknowledgments communicate receipt beyond a gap. | [RFC 2018](https://www.rfc-editor.org/rfc/rfc2018.html), October 1996, §1 and §4 | Conceptual precedent only. No TCP behavior inferred. |
| FIFO SendMessage retry deduplication is documented for five minutes. | [Amazon SQS Developer Guide](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/FIFO-queues-exactly-once-processing.html), rolling, opening paragraph | Motivation for a 300-second local TTL. The experiment tests neither SQS nor its consumers. |
| In DELETE journal mode removal of the rollback journal marks the commit boundary under documented assumptions. | [Atomic Commit In SQLite](https://www.sqlite.org/atomiccommit.html), rolling, §§3.11, 4, 10 | Process exits around commit do not reproduce physical damage or power loss. |

**Observation.** See [traces](results/traces.csv), [process exits](results/exits.csv) and [runtime](results/runtime.txt). Only synthetic local increments changed. Metadata savings are whole main-file differences in a small schema.

**Inference.** A receiver can shift the cost of forgotten history to delivery repair if a producer can account for every sequence number. No first-invention claim. The contribution is a paired admission-rule comparison with a permanent-gap counterexample, exact counter deltas and process-exit controls.

**Untested.** Attack prevalence, identity enforcement, result replay, noncommuting actions, replica divergence, storage durability on real devices, clock errors and total system cost including the producer log.
