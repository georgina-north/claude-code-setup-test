import pytest

from tasks.cli import main


def run(tmp_path, *args):
    return main(["--file", str(tmp_path / "tasks.json"), *args])


def test_add_list_done_flow(tmp_path, capsys):
    assert run(tmp_path, "list") == 0
    assert capsys.readouterr().out == "No tasks.\n"

    assert run(tmp_path, "add", "buy milk") == 0
    assert run(tmp_path, "add", "file taxes") == 0
    assert run(tmp_path, "done", "2") == 0
    capsys.readouterr()

    assert run(tmp_path, "list") == 0
    assert capsys.readouterr().out == "[ ] 1  buy milk\n[x] 2  file taxes\n"


def test_done_unknown_id(tmp_path, capsys):
    assert run(tmp_path, "done", "999") == 1
    assert capsys.readouterr().err == "No task with id 999\n"


def test_done_unknown_id_with_existing_tasks(tmp_path, capsys):
    run(tmp_path, "add", "buy milk")
    capsys.readouterr()
    assert run(tmp_path, "done", "999") == 1
    out, err = capsys.readouterr()
    assert (out, err) == ("", "No task with id 999\n")


def test_tasks_file_env_var(tmp_path, monkeypatch, capsys):
    path = tmp_path / "custom.json"
    monkeypatch.setenv("TASKS_FILE", str(path))
    assert main(["add", "hello"]) == 0
    assert path.exists()


def test_add_with_due_shows_in_list(tmp_path, capsys):
    assert run(tmp_path, "add", "pay rent", "--due", "2000-01-01") == 0
    assert capsys.readouterr().out == "Added task 1: pay rent (due 2000-01-01)\n"
    assert run(tmp_path, "list") == 0
    assert capsys.readouterr().out == "[ ] 1  pay rent (due 2000-01-01)\n"


def test_overdue_command(tmp_path, capsys):
    run(tmp_path, "add", "late", "--due", "2000-01-01")
    run(tmp_path, "add", "later", "--due", "2999-01-01")
    run(tmp_path, "add", "whenever")
    capsys.readouterr()

    assert run(tmp_path, "overdue") == 0
    assert capsys.readouterr().out == "[ ] 1  late (due 2000-01-01)\n"

    run(tmp_path, "done", "1")
    capsys.readouterr()
    assert run(tmp_path, "overdue") == 0
    assert capsys.readouterr().out == "No overdue tasks.\n"


@pytest.mark.parametrize("bad", ["2026-13-01", "20261203", "2026-1-3", "nope"])
def test_add_invalid_due_exits_2(tmp_path, capsys, bad):
    with pytest.raises(SystemExit) as exc:
        run(tmp_path, "add", "x", "--due", bad)
    assert exc.value.code == 2
    assert "YYYY-MM-DD" in capsys.readouterr().err
    assert not (tmp_path / "tasks.json").exists()


def test_invalid_due_in_file_reports_error(tmp_path, capsys):
    (tmp_path / "tasks.json").write_text(
        '[{"id": 3, "text": "x", "done": false, "due": "soon"}]'
    )
    assert run(tmp_path, "list") == 1
    err = capsys.readouterr().err
    assert "task 3 has invalid due date 'soon'" in err


@pytest.mark.parametrize("content", ["null", '[{"text": "no id"}]'])
def test_malformed_file_reports_error(tmp_path, capsys, content):
    (tmp_path / "tasks.json").write_text(content)
    assert run(tmp_path, "done", "999") == 1
    err = capsys.readouterr().err
    assert err.startswith("error: ") and "tasks file" in err
