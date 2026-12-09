# Opening a saved exercise

From the engine project directory, look up the same exercise ID after moving the checkout or changing editors.

```sh
uv run --locked python -m ebbifold.study exercise E078-SEC2.1-RIEMANN-SUM-JULIA
uv run --locked python -m ebbifold.study history
```

Open the reported `starter` from the repository root. Run `test_command` from `working_dir`. Use the first command with `E078-SEC2.1-RIEMANN-SUM` for the original Python implementation.

The history command reads the local review database. To inspect a disposable database or a single private lab record, choose one of these forms and supply your own path.

```sh
uv run --locked python -m ebbifold.study history --db path/to/review.sqlite3
uv run --locked python -m ebbifold.study history --attempt-file path/to/attempt.json
```

The output includes the saved record, current topic and any recorded implementation. An older calculus review can identify its competency without recording a language. Private lab JSON uses `exercise_id` to identify the implementation. An unrecognized item remains visible with an empty topic list. Historical dates, recorded help and answers stay in the original local record.
