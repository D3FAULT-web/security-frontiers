# Evidence ledger

Primary material accessed 2027-01-03 WIB. Documentation is the API contract. All observations below concern this local harness.

|Kind|Version and passage|Statement|
|---|---|---|
|Source|[CPython 3.12.16, Task Object](https://docs.python.org/3.12/library/asyncio-task.html#asyncio.Task)|Tasks can use a supplied context. Otherwise the task receives a copy of the current one.|
|Source|[CPython 3.12.16, Future.add_done_callback](https://docs.python.org/3.12/library/asyncio-future.html#asyncio.Future.add_done_callback)|The completion observer has its own context parameter. Omission uses the current context. Registration on a completed future schedules the callback.|
|Source|[CPython 3.12.16, Context.copy](https://docs.python.org/3.12/library/contextvars.html#contextvars.Context.copy)|The copy is shallow. This study permits only immutable string values in projection.|
|Prior design|[PEP 567, Python 3.7, asyncio](https://peps.python.org/pep-0567/#asyncio)|Separate propagation for task execution and callback registration is established design.|
|Observed|v1.0, both edges.csv files, combined / ok / early_B|Task-only work reads --10. The completion reads BB00 with omission and worker-10 with explicit None on this runtime.|
|Observed|v1.0, results/matrix.csv and results/original/matrix.csv|Independent projection and explicit arguments tie on trace and safety. A required locale reverses the availability result.|
|Inference|decision.md|Audit both dispatch sites and list required fields before rollout.|
|Unknown|Outside the harness|No customer incident, remote disclosure probability, portability of explicit None behavior, throughput SLA, thread hop, external tracing agent or hostile plugin isolation was tested.|

Contribution: a paired contract test separating ambient private reads from lost correlation under late attachment, worker mutation and failure, with a measured cost gate. No claim of priority or interpreter vulnerability.
