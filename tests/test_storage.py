from pathlib import Path
from taskflow import TaskManager
from src.taskflow.storage import save_json, load_json


def test_save_load_roundtrip(tmp_path: Path):
    tm = TaskManager()
    tm.create_project("Work")
    t = tm.add_task("Work", "Email client", due="2026-03-08", priority=5, tags=["email"])

    path = tmp_path / "db.json"
    save_json(tm, path)

    tm2 = load_json(path)
    assert "Work" in tm2.projects
    tasks = tm2.list_tasks("Work")
    assert len(tasks) == 1
    assert tasks[0].title == "Email client"
    assert tasks[0].priority == 5