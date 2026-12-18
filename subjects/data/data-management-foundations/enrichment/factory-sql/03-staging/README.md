# Promote validated rows from staging

Prerequisites: D426 chapters 1–3, table keys and filtering. The staging fixture contains A=8, B with a missing measurement, A=9 and C=6 in source order.

**Worked example.** For sensor P, a missing reading on line 2 followed by 5 V on line 3 and 7 V on line 4 leaves line 3 as the first complete reading. The later 7 V is a duplicate for this policy. A sensor with only missing readings produces no accepted row.

**Paper task.** Load one accepted row per sensor into accepted(sensor,reading). Keep the first complete row per sensor. Predict input, accepted, missing and duplicate counts before writing the INSERT.

The Grok card documents CSV/Excel ingestion-repair episodes. Reordered headers, a missing measurement and a duplicate key are original teaching conditions in [readings.csv](sql/readings.csv). Column names determine field mapping. The pinned rights record says research-only, blocked training, unresolved redistribution. [Collection](https://huggingface.co/collections/rmems/synthetic-data-factory-spacexai-grok-46) · [Card](https://huggingface.co/datasets/rmems/csv-excel-ingest-trajectories/blob/387cb25621a75c9d73721775c2bd09a228448035/README.md) · [Example file identified in the release](https://huggingface.co/datasets/rmems/csv-excel-ingest-trajectories/blob/387cb25621a75c9d73721775c2bd09a228448035/data/raw/batch-r01.jsonl) · [Rights](https://huggingface.co/datasets/rmems/csv-excel-ingest-trajectories/blob/387cb25621a75c9d73721775c2bd09a228448035/rights.json)

Follow the [Devin setup](../../../README.md#run-an-exercise-in-devin), then run [setup.sql](sql/setup.sql) in the same connection. Open [starter.sql](sql/starter.sql) and select `d426_sandbox`. You can inspect the sample inputs in a query tab.

```sql
select * from staging order by line;
```

Run the following after your starter.

```sql
select sensor,reading from accepted;
```

**Verify.** Expected rows are `[["A", 8], ["C", 6]]` (where null represents SQL NULL).

<details><summary>Hint 1</summary>Work from the original source line order. Classify the missing value before resolving duplicate complete keys.<details><summary>Hint 2</summary>List the keys represented by each input row and mark the rows that should reach the result.</details></details>

**Teach back.** Explain one case where an absent row means something different from a zero-valued result. **Later variation.** Change the first A reading to missing. Which later A becomes eligible?

Original exercise and SQLite harness by OpenAI Codex, 2026-12-09. Dataset facts are credited above. Local study use; no training pipeline consumes these materials.
