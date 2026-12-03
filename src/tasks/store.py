"""Read and write tasks in a JSON file."""

from __future__ import annotations

import json
import os
import re
import tempfile
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


@dataclass
class Task:
    id: int
    text: str
    done: bool = False
    due: date | None = None


def parse_due(value: str) -> date:
    """Parse a strict ``YYYY-MM-DD`` date. Raises ValueError otherwise."""
    if not _DATE_RE.fullmatch(value):
        raise ValueError(f"expected a date as YYYY-MM-DD, got {value!r}")
    return date.fromisoformat(value)


def _from_json(item: Any) -> Task:
    if not isinstance(item, dict):
        raise ValueError(f"invalid tasks file: expected a task object, got {item!r}")
    task_id, text, done = item.get("id"), item.get("text"), item.get("done", False)
    # bool is a subclass of int, so exclude it explicitly
    if not isinstance(task_id, int) or isinstance(task_id, bool):
        raise ValueError(f"invalid tasks file: task has invalid id {task_id!r}")
    if not isinstance(text, str):
        raise ValueError(f"invalid tasks file: task {task_id} has invalid text")
    if not isinstance(done, bool):
        raise ValueError(f"invalid tasks file: task {task_id} has invalid done")
    raw_due = item.get("due")  # missing in files written before due dates existed
    due = None
    if raw_due is not None:
        try:
            due = parse_due(raw_due) if isinstance(raw_due, str) else None
        except ValueError:
            pass
        if due is None:
            msg = f"invalid tasks file: task {task_id} has invalid due date {raw_due!r}"
            raise ValueError(msg)
    return Task(id=task_id, text=text, done=done, due=due)


def _to_json(task: Task) -> dict[str, Any]:
    data: dict[str, Any] = {"id": task.id, "text": task.text, "done": task.done}
    if task.due is not None:
        data["due"] = task.due.isoformat()
    return data


def load(path: Path) -> list[Task]:
    """Return all tasks in ``path``, or an empty list if it does not exist.

    Raises ValueError if the file is not valid JSON, is not a list of task
    objects, or a task has a missing or mistyped field or an invalid ``due``.
    """
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    if not isinstance(raw, list):
        raise ValueError(f"invalid tasks file: expected a list, got {raw!r}")
    return [_from_json(item) for item in raw]


def save(path: Path, tasks: list[Task]) -> None:
    """Write ``tasks`` to ``path`` atomically."""
    path = Path(path)
    data = json.dumps([_to_json(t) for t in tasks], indent=2) + "\n"
    fd, tmp = tempfile.mkstemp(dir=path.parent or ".", prefix=".tasks-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(data)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def add(path: Path, text: str, due: date | None = None) -> Task:
    """Append a new task and return it. Ids are never reused."""
    tasks = load(path)
    task = Task(id=max((t.id for t in tasks), default=0) + 1, text=text, due=due)
    tasks.append(task)
    save(path, tasks)
    return task


def complete(path: Path, task_id: int) -> Task:
    """Mark a task done and return it. Raises KeyError if the id is unknown."""
    tasks = load(path)
    for task in tasks:
        if task.id == task_id:
            task.done = True
            save(path, tasks)
            return task
    raise KeyError(task_id)


def overdue(path: Path, today: date) -> list[Task]:
    """Return incomplete tasks due before ``today``. Tasks due today are not overdue."""
    return [t for t in load(path) if not t.done and t.due is not None and t.due < today]
