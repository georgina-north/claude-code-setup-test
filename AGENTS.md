# AGENTS.md

This file provides guidance to coding agents working with code in this repository.

## Project

`tasks` is a small command-line task list (`add "<text>" [--due YYYY-MM-DD]`, `list`, `done <id>`, `overdue`). It stores tasks in a JSON file. It uses only the Python standard library, so don't add runtime dependencies. The project targets Python 3.12+; the local `.venv` happens to run Python 3.15 because 3.12 isn't installed on this machine, so avoid features newer than 3.12.

## Commands

The project is installed in editable mode, with its `[dev]` extras, in `.venv/`. Call the tools through `.venv/bin/` (or activate the venv first):

```sh
.venv/bin/python -m pytest                         # all tests
.venv/bin/python -m pytest tests/test_cli.py::test_done_unknown_id   # one test
.venv/bin/ruff check .                             # lint
.venv/bin/ruff format .                            # format
.venv/bin/tasks list                               # run the CLI (or: .venv/bin/python -m tasks)
```

If `pyproject.toml` changes, reinstall with `.venv/bin/pip install -e ".[dev]"`.

## Architecture

The code lives in `src/tasks/` (src layout) and is split into two layers:

- `store.py` handles data only and has no argparse or printing. Each public function (`add`, `complete`) takes the file path, loads the whole file, changes it and saves it again. There is no in-memory state between calls. `save` writes to a temp file in the same folder and swaps it in with `os.replace`, so a crash mid-write can't corrupt `tasks.json`. Ids are `max(existing) + 1` and are never reused. `complete` raises `KeyError` for an unknown id. `Task.due` is optional: the `due` key is written only when a task has one, so files from before due dates still load (and undated files stay readable by older versions). `load` raises `ValueError` if the file isn't a JSON list of task objects, a task has a missing or mistyped `id`/`text`/`done`, or a `due` isn't a strict `YYYY-MM-DD` date (`parse_due`). `overdue(path, today)` takes `today` as a parameter so tests stay deterministic; a task due today is not overdue.
- `cli.py` is a thin argparse layer. `main(argv=None) -> int` returns the exit code instead of calling `sys.exit`: 0 for success, 1 for an unknown id or invalid data in the tasks file (a `ValueError` from `store`), 2 for bad arguments (argparse's default). `__main__.py` and the `tasks` console script in `pyproject.toml` both go through `main`.

The tasks file defaults to `./tasks.json` in the current directory. You can override it with `--file PATH` or the `TASKS_FILE` environment variable. `build_parser()` reads `TASKS_FILE` each time it is called, so tests can set it with `monkeypatch`.

## Testing conventions

Tests never touch a real `tasks.json`. CLI tests call `main(["--file", str(tmp_path / "tasks.json"), ...])` and check output with `capsys`. Store tests pass `tmp_path` paths directly.

## Workflow

- Never commit directly to `main`.
- Do each change on its own branch, named `feat/<short-name>` for new features or `fix/<short-name>` for bug fixes (for example `feat/task-priority`, `fix/done-unknown-id`).
