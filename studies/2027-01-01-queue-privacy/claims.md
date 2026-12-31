# Evidence ledger · accessed 2027-01-01 WIB

| Kind | Claim and boundary | Evidence |
|---|---|---|
| Primary | Enqueue uses a prepared record. A full bounded queue can cause error handling and a stderr diagnostic or silent drop. | [CPython 3.12.16, QueueHandler.emit and prepare](https://docs.python.org/3.12/library/logging.handlers.html#queuehandler) |
| Primary | Since 3.12 a handler filter can return a replacement LogRecord without altering other handlers. The default error handler respects raiseExceptions. | [CPython 3.12.16, Filter Objects](https://docs.python.org/3.12/library/logging.html#filter-objects) and [Handler.handleError](https://docs.python.org/3.12/library/logging.html#logging.Handler.handleError) |
| Primary guidance | Minimize collection and consider downstream attribute allowlists. The page does not evaluate Python failure paths. | [OpenTelemetry, Handling sensitive data, Data minimization and Protecting sensitive data](https://opentelemetry.io/docs/security/handling-sensitive-data/), unversioned live guidance |
| Observation | Local QueueHandler.emit passes the original input of emit to handleError after attempting to enqueue the prepared value. | [Runtime predicates](results/env.json), inspected with inspect.getsource in lab.py |
| Observation | The uncounted prepare arm exposed text and argument markers under saturation with diagnostics on. Neither extras nor exception values produced stderr hits in that arm. All four placements appeared in accepted sink-only queue records. | [Synthetic trials](results/raw.csv), [calculation](analyze.py) |
| Inference | A safe serializer alone cannot establish confidentiality across these two outputs. A separate safe error path or earlier projection sufficed here. | [Decision](decision.md) |
| Open | File paths, request-bearing source code, record factories, process names, nontrivial objects, other Python versions, concurrency, crashes, process boundaries and real collectors. | Outside the experiment |
