# Can a clean task still have a contaminated callback?

2027-01-03-R • Context edges v1.0 • 3 January 2027 WIB

**INCONCLUSIVE for rollout.** Two independent trace contexts protected both observation points in the measured matrix. Passing the trace explicitly worked equally well. One timing interval crossed the cost limit. Neither narrow route preserved a required locale.

![Corrected callback registration matrix](results/edges.svg)

[Protocol and candidate selection](protocol.md) · [Measurement amendment](amendment.md) · [Sources](claims.md) · [Decision](decision.md) · [Corrected matrix](results/matrix.csv) · [Original matrix](results/original/matrix.csv)

## Run offline

From this directory on Linux with CPython 3.12.16, POSIX sh and GNU core utilities, run

    sh run.sh

No pip packages, external inputs, network or Docker. The reference runtime is recorded in each runtime.txt. CI permits other 3.12 patch releases as a compatibility check. The runner checks hashes, runs eight tests, rebuilds both stored decisions and plots in memory, then repeats both experiments in temporary storage. Functional records must match byte for byte. Fresh time estimates and decisions are printed separately and may differ. For a stored-only analysis use python3 -B -E -s -S verify.py results. Run without optimization. See run.sh for commands.

## How to read the experiment

A service starts a job for A and registers an observer under A or B. One loop, default task factory, 32 concurrent jobs in each of 45 cells per policy, no I/O. The worker records entry, optionally sets a private label and returns, raises or is cancelled. A late observer is attached after the task has terminated. All terminations are checked. B is a synthetic independent registration scope in the same dispatcher. There is no real tenant boundary or actual network transmission.

|Policy|Task|Completion|
|---|---|---|
|default|Implicit copy via None|Ordinary registration|
|scrub|Copy, clear principal|New copy, clear principal|
|explicit|Empty plus trace argument|Empty plus bound trace argument|
|task_only|Project trace|Ordinary registration|
|shared|Project trace|Reuse task object’s context|
|pair|Project trace|New independent projection of original trace|

In lab.py, project builds a fresh context. job includes test instrumentation. The two relevant calls are create_task and add_done_callback. Ordinary registration omits context in results and passes None in results/original. Only that adapter choice changed. The original measurement preceded the flag, whose original mode reproduces the same calls. Timings include harness overhead. No simulation or formal guarantee.

Each edges.csv row stores 32 ordered observations per edge with lossless run-length encoding (count*label). Labels contain principal origin (A, B, worker or dash), plugin origin (A, B or dash), trace equality and locale equality. A dash means no private value. BB00 therefore means two private fields from B and two mismatches. Registration under B intentionally changes the ambient trace. A trace failure means rejection under our service rule, not an interpreter exception. Worker and callback counts overlap. time.csv records block, execution order, policy, job count and elapsed nanoseconds. Timing adds 76,800 jobs per run outside correctness totals. The analysis resamples whole paired differences and uses ordered bootstrap values 100 and 3900, one-based.

Expanded CSV SHA-256 before packing, original then corrected

    477f9a6fba2a8449d060d4d7c4b2de845df4b049ff7bfdb80067346c6f6c8f22
    44cf535d0cd9530d75521016d55b605d4f281b3fca7e4a53cc92b5d30765274d

Original code, synthetic labels and generated plots only. External documentation is linked. No third-party code or dataset is redistributed. No new license grant is made.
