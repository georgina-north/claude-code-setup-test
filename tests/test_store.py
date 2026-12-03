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
