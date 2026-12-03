"""Command-line interface: tasks add | list | done."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from tasks import store

DEFAULT_FILE = "tasks.json"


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

    sub.add_parser("list", help="list all tasks")

    p_done = sub.add_parser("done", help="mark a task as done")
    p_done.add_argument("id", type=int, help="id of the task")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "add":
        task = store.add(args.file, args.text)
        print(f"Added task {task.id}: {task.text}")
        return 0

    if args.command == "list":
        tasks = store.load(args.file)
        if not tasks:
            print("No tasks.")
        for task in tasks:
            mark = "x" if task.done else " "
            print(f"[{mark}] {task.id}  {task.text}")
        return 0

    if args.command == "done":
        try:
            task = store.complete(args.file, args.id)
        except KeyError:
            print(f"error: no task with id {args.id}", file=sys.stderr)
            return 1
        print(f"Completed task {task.id}: {task.text}")
        return 0

    return 2  # unreachable: argparse requires a command
