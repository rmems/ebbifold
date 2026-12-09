# Data Management – Foundations

Begin on paper with the [three stations and four readings](practice/schema.sql). Circle primary keys, draw the two foreign-key relationships and predict how many rows a join will produce. The fixture includes a missing voltage, a repeated voltage from two different observations and a station with no readings. Use Python 3.12+ and its bundled SQLite. [First SQLite session](../../../docs/toolchains/sql.md).

The BSAIE *Program Guidebook*, catalog 202607, PDF p. 16, identifies three groups of outcomes. Chapter 1 practices explaining tables and SQL commands. Chapters 2–3 practice creating, modifying and querying records. Chapter 4 practices identifying keys and normalizing a design. Chapter 5 connects physical organization to query plans. These exercises use original data. Each chapter ledger distinguishes full section readings from headings withheld in the printed export.

## Chapters

- [Chapter 1 · Introduction to Databases](01-introduction-to-databases/README.md)
- Chapter 2 · Database Management (ledger follows in a later chapter PR)
- Chapter 3 · Complex Queries (ledger follows in a later chapter PR)
- Chapter 4 · Database Design (ledger follows in a later chapter PR)
- Chapter 5 · Indexes (ledger follows in a later chapter PR)

From a section’s SQL directory run `python ../../../practice/lab.py fixture` before your first attempt. `reset` creates the editable local database and `check` evaluates your SQL. Flashcards and exams stay in Knowt.
