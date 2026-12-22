# 2.4 · Data types

**Objective.** Return the declared MySQL data types of station.name and station.id, in that order. Source of topic order: WGU, *Data Management – Foundations*, zyBooks WGUD426Databasesv3, chapter 2, §2.4, chapter PDF p. 29. The section locator establishes the topic. The example and task below are original.

**Before you start.** Read the [MySQL fixture with three stations and four readings](../../practice/mysql.sql). Draw one box per table and an arrow from each foreign key to its parent. A row represents one station or one reading. Empty measurements are stored as SQL NULL.

**Worked example.** The value '008' can be text while 8 is an integer. Their display alone can hide that difference.

**Your turn.** Return the declared MySQL data types of station.name and station.id, in that order. Predict the affected rows, columns or constraints on paper first. Open [starter.sql](sql/starter.sql) in Devin and follow the [MySQL setup and run steps](../../README.md#run-an-exercise-in-devin).

**Verify.** Expect two rows, with `varchar` for `name` first and `int` for `id` second.

<details><summary>First hint</summary>Look for DATA_TYPE in information_schema.columns.<details><summary>One more hint after a retry</summary>Work through the first two relevant rows by hand. Write their keys and the exact output columns before generalizing.</details></details>

**Teach back.** Explain the effect of one changed row on your result or constraint. Stop when your explanation predicts the check. **Later variation.** Compare the character length and byte length of a name containing a multibyte character.

Original practice, worked example, fixture and contract by OpenAI Codex, 2026-12-09. The learner writes the query, prediction and explanation.
