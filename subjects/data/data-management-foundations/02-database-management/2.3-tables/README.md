# 2.3 · Tables

## Create the AIModel table in MySQL

Follow the [MySQL connection and practice database setup](../../README.md#run-an-exercise-in-devin). Confirm the active database is `practice` before each run. In a new SQL tab where `AIModel` does not exist, write your own `CREATE TABLE` statement from the requirements below. Before running it, predict the column names and types that MySQL will report.

| Column | Requirement |
| --- | --- |
| `ID` | A whole number |
| `ModelName` | Variable-length text, up to 100 characters |
| `ReleaseDate` | A calendar date |
| `Accuracy` | An exact decimal with five digits total and two after the decimal point |

<details>
<summary>Hint after your first attempt</summary>

Check the parentheses around your column definitions and the commas between them. For the decimal column, distinguish total digits from digits to the right of the decimal point.

</details>

**Verify.** Run `SHOW COLUMNS FROM AIModel;` and compare the results with your prediction.

**Teach back.** Explain how your decimal declaration enforces the two digit counts in the requirements.

<details>
<summary>Raul's completed attempt and alteration practice</summary>

After your own attempt, you can compare it with [Raul's SQL](sql/AIModel.sql). To replay the file, choose the disposable `practice` database and press **Ctrl+Shift+Enter**. The first statement drops the existing `AIModel` table, so a full replay deletes any extra rows you added. To view existing rows, select only the `SELECT` and press **Ctrl+Enter**.

After the later `ALTER TABLE` statements, expect `ModelName` to allow 200 characters, `BenchmarkScore` to replace `Accuracy`, and `ParameterCount` to be absent.

</details>

This original practice was proposed by ChatGPT. OpenAI Codex wrote the exercise guide. The learner wrote the SQL in `AIModel.sql`.

## Inspect an existing table in MySQL

**Objective.** Return the column names of reading in declaration order. Source of topic order: WGU, *Data Management – Foundations*, zyBooks WGUD426Databasesv3, chapter 2, §2.3, chapter PDF p. 17. The section locator establishes the topic. The example and task below are original.

**Before you start.** Read the [MySQL fixture with three stations and four readings](../../practice/mysql.sql). Draw one box per table and an arrow from each foreign key to its parent. A row represents one station or one reading. Empty measurements are stored as SQL NULL.

**Worked example.** A row value is data. A column name describes where a value belongs.

**Your turn.** Return the column names of reading in declaration order. Predict the affected rows, columns or constraints on paper first. Open [starter.sql](sql/starter.sql) in Devin and follow the [MySQL setup and run steps](../../README.md#run-an-exercise-in-devin).

**Verify.** Expected `[["id"], ["station_id"], ["volts"]]` (JSON rows, where null represents SQL NULL).

<details><summary>First hint</summary>Use column metadata and its ordinal position.<details><summary>One more hint after a retry</summary>Work through the first two relevant rows by hand. Write their keys and the exact output columns before generalizing.</details></details>

**Teach back.** Explain the effect of one changed row on your result or constraint. Stop when your explanation predicts the check. **Later variation.** How would adding a units column affect this result?

Original practice, worked example, fixture and contract by OpenAI Codex, 2026-12-09. The learner writes the query, prediction and explanation.
