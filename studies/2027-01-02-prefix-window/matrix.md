# Comparator matrix

| Policy | Admission and retention | Stored state | Failure to watch |
|---|---|---|---|
| Exact | Insert a unique receipt and increment in one transaction. Never expire. | Integer primary key and timestamp per ID | Growth with history |
| TTL | Same, delete receipts aged at least 300 s before checking. No refresh on retry. | Live receipts plus reusable pages | Old retries apply again |
| Trailing | Highest observed ID and 31 predecessors. Drop older work. | Maximum and 32 bits | A late first delivery can look stale forever |
| Prefix | Largest complete prefix and the next 32 positions. Defer above the window. | Prefix and 32 bits | Permanent gaps can stall later work |

Each policy uses one state row with identical columns. Only receipt policies allocate the additional table. Time is an injected integer. The TTL cleanup scans unindexed timestamps per delivery, so its timing is a property of this implementation. A timestamp index or batched cleanup could change cost. Exact is the correctness reference. Both bitmap rules use the same SQLite update, interpreter, effect, stream and transaction boundaries. Their anchor determines what happens outside the retained interval. No dispatcher sees extra attempts.

The bitmap records authorization to suppress repeats of a known immutable operation. It neither authenticates input nor reconstructs a result. Prefix requires a durable sender that retains deferred work. That storage is excluded from receiver file measurements.
