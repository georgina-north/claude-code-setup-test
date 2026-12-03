"""Read and write tasks in a JSON file."""

from __future__ import annotations

import json
import os
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Task:
    id: int
    text: str
    done: bool = False


def load(path: Path) -> list[Task]:
    """Return all tasks in ``path``, or an empty list if it does not exist."""
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    return [Task(**item) for item in raw]


def save(path: Path, tasks: list[Task]) -> None:
    """Write ``tasks`` to ``path`` atomically."""
    path = Path(path)
    data = json.dumps([asdict(t) for t in tasks], indent=2) + "\n"
    fd, tmp = tempfile.mkstemp(dir=path.parent or ".", prefix=".tasks-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(data)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def add(path: Path, text: str) -> Task:
    """Append a new task and return it. Ids are never reused."""
    tasks = load(path)
    task = Task(id=max((t.id for t in tasks), default=0) + 1, text=text)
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
