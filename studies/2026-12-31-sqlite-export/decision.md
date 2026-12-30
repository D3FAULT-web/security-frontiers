# CONDITIONAL · Treat the export as a read-only data product

Use an explicit, ordered rebuild for this contract. Prefer attached SQL if the exporter can safely attach the trusted read-only source. Streaming is an equally good privacy result here and is a fallback where attachment is disabled. Keep operational backups separate.

## Recomputed evidence

In the dual layout, 48/48 refresh pairs differed against 0/48 attached pairs. The 100 percentage point reduction exceeds the practical null threshold. The two rebuilds each had zero unequal pairs across all 192 changed-history comparisons per method. No independent control changed (256 comparisons). No denied valid fixture, wrong result or contiguous marker in 1,280 audits. The paired grid repeats 24 distinct perturbations per method eight times. This is a finite counterexample and regression test, not a sample of deployments or a formal noninterference proof.

For 128 approved rows plus 4,096 excluded rows, the compact copy reported 4,224 as the first index statistic. Refresh reduced it to 128. Both copies retained sequence 4,224. For the spike there were no excluded rows left at export time, yet the sequence remained 1,000,000. Without AUTOINCREMENT, refresh eliminated differences in the statistics-only layout (32/48 to 0/48). With neither feature, even compact matched throughout. Other byte differences may coexist with the measured fields.

## Cost and reversal

All ten dual-layout cells met the cost gates in the archived run. SQL used the same file size as streaming, with 0.318–0.830 times its median export time. For 128 retained and 4,096 excluded, SQL took 0.871 ms versus refresh at 7.358 ms and won 8/8 blocks. For 8,192 retained and eight excluded, SQL took 8.722 ms versus 4.773 ms and lost 8/8. Holding exclusions at 4,096 and raising retention to 8,192 gave 8.476 versus 8.464 ms, a 4/8 split. No stable break-even threshold follows. See results/cost.csv for min, median, max and paired wins. Eight repeats on one shared host cannot establish tail latency. Re-benchmark each deployment. In-memory staging favors clones and consumes additional unmeasured RAM. Source creation, audit and recipient query performance are excluded.

## Deployment boundary

Budget a new schema contract, index and column inventory, per-version compatibility tests, temporary output capacity and a separate restore path. Stage privately, validate before handoff, enforce read-only consumption and quarantine failures. A recipient with a writable copy can change it. Neither rebuild preserves the source ID allocator. A follow-up write test outside the preregistered endpoints allocated 129 instead of 1,000,001 after the spike. Reject these rebuilds for writable synchronization or recovery requiring that guarantee.

If schema drift, unexpected metadata or invalid rows appear, stop distribution, retain an audit record, and regenerate from the trusted snapshot with the last passing read-only implementation. Withhold exports if neither passes. Never substitute a full clone silently. Test sparse public IDs, foreign keys, attached-source policy, interrupted writes, memory and plans on a second engine build before broadening scope. Any distinguishing pair under the approved contract reopens the decision.
