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
    assert run(tmp_path, "done", "5") == 1
    assert "no task with id 5" in capsys.readouterr().err


def test_tasks_file_env_var(tmp_path, monkeypatch, capsys):
    path = tmp_path / "custom.json"
    monkeypatch.setenv("TASKS_FILE", str(path))
    assert main(["add", "hello"]) == 0
    assert path.exists()
