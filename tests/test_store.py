import json
from datetime import date

import pytest

from tasks import store


def test_load_missing_file_returns_empty(tmp_path):
    assert store.load(tmp_path / "tasks.json") == []


def test_add_round_trips(tmp_path):
    path = tmp_path / "tasks.json"
    task = store.add(path, "buy milk")
    assert task == store.Task(id=1, text="buy milk", done=False)
    assert store.load(path) == [task]


def test_ids_keep_increasing(tmp_path):
    path = tmp_path / "tasks.json"
    store.add(path, "one")
    store.complete(path, 1)
    assert store.add(path, "two").id == 2


def test_complete_marks_done(tmp_path):
    path = tmp_path / "tasks.json"
    store.add(path, "one")
    store.complete(path, 1)
    assert store.load(path)[0].done is True


def test_complete_unknown_id_raises(tmp_path):
    with pytest.raises(KeyError):
        store.complete(tmp_path / "tasks.json", 99)


# --- due dates ---------------------------------------------------------------

LEGACY_JSON = '[\n  {"id": 1, "text": "old task", "done": false}\n]\n'


def test_legacy_file_without_due_loads(tmp_path):
    path = tmp_path / "tasks.json"
    path.write_text(LEGACY_JSON, encoding="utf-8")
    assert store.load(path) == [store.Task(id=1, text="old task")]
    assert store.add(path, "new", due=date(2026, 12, 10)).id == 2
    assert store.load(path)[0].due is None


def test_add_with_due_round_trips(tmp_path):
    path = tmp_path / "tasks.json"
    task = store.add(path, "pay rent", due=date(2026, 12, 10))
    assert store.load(path) == [task]
    assert json.loads(path.read_text())[0]["due"] == "2026-12-10"


def test_undated_task_writes_no_due_key(tmp_path):
    path = tmp_path / "tasks.json"
    store.add(path, "buy milk")
    assert json.loads(path.read_text()) == [
        {"id": 1, "text": "buy milk", "done": False}
    ]


def test_null_due_loads_as_none(tmp_path):
    path = tmp_path / "tasks.json"
    path.write_text('[{"id": 1, "text": "x", "done": false, "due": null}]')
    assert store.load(path)[0].due is None


@pytest.mark.parametrize("bad", ["soon", "2026-02-30", 20261210])
def test_invalid_due_in_file_raises(tmp_path, bad):
    path = tmp_path / "tasks.json"
    path.write_text(json.dumps([{"id": 7, "text": "x", "done": False, "due": bad}]))
    with pytest.raises(ValueError, match="task 7 has invalid due date"):
        store.load(path)


@pytest.mark.parametrize("bad", ["2026-1-3", "20261203", "2026-W49-4", "2026-02-30"])
def test_parse_due_rejects(bad):
    with pytest.raises(ValueError):
        store.parse_due(bad)


def test_parse_due_accepts():
    assert store.parse_due("2026-02-28") == date(2026, 2, 28)


def test_overdue(tmp_path):
    path = tmp_path / "tasks.json"
    today = date(2026, 12, 3)
    store.add(path, "late", due=date(2026, 12, 2))
    store.add(path, "late but done", due=date(2026, 11, 1))
    store.complete(path, 2)
    store.add(path, "due today", due=today)
    store.add(path, "future", due=date(2026, 12, 4))
    store.add(path, "no due date")
    assert [t.text for t in store.overdue(path, today)] == ["late"]


def test_overdue_missing_file(tmp_path):
    assert store.overdue(tmp_path / "tasks.json", date(2026, 12, 3)) == []


@pytest.mark.parametrize(
    "content",
    [
        "null",
        '{"a": 1}',
        "[1, 2]",
        '[{"text": "no id"}]',
        '[{"id": "1", "text": "string id"}]',
        '[{"id": 1}]',
        '[{"id": 1, "text": "x", "done": "yes"}]',
    ],
)
def test_malformed_file_raises_value_error(tmp_path, content):
    path = tmp_path / "tasks.json"
    path.write_text(content)
    with pytest.raises(ValueError, match="tasks file"):
        store.load(path)
