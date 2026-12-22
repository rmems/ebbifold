# Data Management – Foundations

Begin on paper with the [three stations and four readings](practice/mysql.sql). Circle primary keys, draw the two foreign-key relationships and predict how many rows a join will produce. The fixture includes a missing voltage, a repeated voltage from two different observations and a station with no readings.

The BSAIE *Program Guidebook*, catalog 202607, PDF p. 16, identifies three groups of outcomes. Chapter 1 practices explaining tables and SQL commands. Chapters 2–3 practice creating, modifying and querying records. Chapter 4 practices identifying keys and normalizing a design. Chapter 5 connects physical organization to query plans. These exercises use original data. Each chapter ledger distinguishes full section readings from headings withheld in the printed export.

## Chapters

- [Chapter 1 · Introduction to Databases](01-introduction-to-databases/README.md)
- [Chapter 2 · Database Management](02-database-management/README.md)
- [Chapter 3 · Complex Queries](03-complex-queries/README.md)
- [Chapter 4 · Database Design](04-database-design/README.md)
- [Chapter 5 · Indexes](05-indexes/README.md)

## Run an exercise in Devin

### First session

Install and start a local MySQL 8.4 server. In Devin's Extensions view, install **Database Client** by cweijan. Open its **Database** view, add a **MySQL** connection, and enter your server's host, port, and account credentials. Connect and run `SELECT VERSION();` in a query tab to confirm the connection. Use a local practice account that can create and drop the sandbox database and create or access the separate disposable AIModel database. [MySQL installation guide](https://dev.mysql.com/doc/refman/8.4/en/installing.html) · [Database Client extension](https://open-vsx.org/extension/cweijan/vscode-mysql-client2)

### Each exercise

Open the repository root in Devin. This course intentionally uses the editor workflow and skips a shell-based setup command.

The Ctrl shortcuts below apply to Windows and Linux. On macOS, use **Cmd+Shift+Enter** to run the file, **Cmd+Alt+Enter** to change the active connection, and **Cmd+Enter** to run a selected statement. These shortcuts also apply to the individual lesson guides.

1. Before starting each exercise, open [mysql.sql](practice/mysql.sql). Use **Change Active Connection** and verify the file is bound to your intended local practice server, **Ebbifold practice** on Raul's setup. Only then press **Ctrl+Shift+Enter**. This file recreates `d426_sandbox` and its sample rows. Changes made by exercises and their verification queries persist until this reset. Save any SQL you want to keep and use this sandbox only for disposable practice data.
2. Open the exercise's `starter.sql`. Press **Ctrl+Alt+C** (**Change Active Connection**) and select **d426_sandbox** under the same local MySQL connection. Use the same database in any query tab you open to check your results.
3. Write your SQL and press **Ctrl+Shift+Enter** to run the file. Compare the results with **Verify** in the exercise guide. To run just one statement, select it and press **Ctrl+Enter**.

Before retrying an exercise that changed tables or data, rerun the sandbox setup and reselect `d426_sandbox`.

Compare row values and how many times each row occurs. The displayed examples allow any row order unless the exercise explicitly asks for a particular order. Compare columns in the order requested.

The [AIModel exercise](02-database-management/2.3-tables/README.md#create-the-aimodel-table-in-mysql) uses a separate disposable `practice` database. If you are setting it up for the first time, run `CREATE DATABASE IF NOT EXISTS practice;` in a query tab, then select it. Confirm `practice` is active before each AIModel run. The four enrichment exercises each link to their own sample setup after the shared reset.

The repository's existing SQLite contracts remain available for regression tests. The Devin exercises use the MySQL fixtures and the checks in each guide.

## Apply SQL to project data

1. [Reconcile repair outcomes and independent replay](enrichment/factory-sql/01-repair-counts/README.md).
2. [Model episodes, ordered steps and an empty episode](enrichment/factory-sql/02-episodes/README.md).
3. [Stage reordered CSV fields and promote complete, unique observations](enrichment/factory-sql/03-staging/README.md).
4. [Compare a synthetic offline telemetry fixture with a pinned measured sample](enrichment/gaming-telemetry/README.md).
