"""Command-line interface: tasks add | list | done | overdue."""

from __future__ import annotations

import argparse
import os
import sys
from datetime import date
from pathlib import Path

from tasks import store

DEFAULT_FILE = "tasks.json"


def _due_arg(value: str) -> date:
    try:
        return store.parse_due(value)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"expected a date as YYYY-MM-DD, got {value!r}"
        ) from None


def _format(task: store.Task) -> str:
    mark = "x" if task.done else " "
    line = f"[{mark}] {task.id}  {task.text}"
    if task.due is not None:
        line += f" (due {task.due.isoformat()})"
    return line


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tasks", description="A tiny task list.")
    parser.add_argument(
        "--file",
        type=Path,
        default=Path(os.environ.get("TASKS_FILE", DEFAULT_FILE)),
        help="path to the tasks file (default: $TASKS_FILE or ./tasks.json)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="add a task")
    p_add.add_argument("text", help="what needs doing")
    p_add.add_argument(
        "--due", type=_due_arg, metavar="YYYY-MM-DD", help="due date of the task"
    )

    sub.add_parser("list", help="list all tasks")

    p_done = sub.add_parser("done", help="mark a task as done")
    p_done.add_argument("id", type=int, help="id of the task")

    sub.add_parser("overdue", help="list incomplete tasks past their due date")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return _run(args)
    except ValueError as exc:  # invalid data in the tasks file
        print(f"error: {args.file}: {exc}", file=sys.stderr)
        return 1


def _run(args: argparse.Namespace) -> int:
    if args.command == "add":
        task = store.add(args.file, args.text, due=args.due)
        msg = f"Added task {task.id}: {task.text}"
        if task.due is not None:
            msg += f" (due {task.due.isoformat()})"
        print(msg)
        return 0

    if args.command == "list":
        tasks = store.load(args.file)
        if not tasks:
            print("No tasks.")
        for task in tasks:
            print(_format(task))
        return 0

    if args.command == "done":
        try:
            task = store.complete(args.file, args.id)
        except KeyError:
            print(f"error: no task with id {args.id}", file=sys.stderr)
            return 1
        print(f"Completed task {task.id}: {task.text}")
        return 0

    if args.command == "overdue":
        tasks = store.overdue(args.file, date.today())
        if not tasks:
            print("No overdue tasks.")
        for task in tasks:
            print(_format(task))
        return 0

    return 2  # unreachable: argparse requires a command
