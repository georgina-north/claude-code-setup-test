# tasks

A tiny command-line task list. Tasks are stored in `tasks.json` in the current
directory. It uses only the Python standard library.

## Setup

```sh
# needs Python 3.12 or newer
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Usage

```sh
tasks add "buy milk"     # Added task 1: buy milk
tasks list               # [ ] 1  buy milk
tasks done 1             # Completed task 1: buy milk
tasks add "pay rent" --due 2026-12-31
tasks overdue            # incomplete tasks whose due date has passed
```

Use `--file PATH` or set `TASKS_FILE` to keep tasks somewhere else.
`python -m tasks` works too.

## Development

```sh
pytest
ruff check .
ruff format .
```
