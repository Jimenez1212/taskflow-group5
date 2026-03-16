from datetime import datetime, timedelta

from src.taskflow.models import Task, Project, Status


def test_task_done_and_overdue():
    t = Task(id="TSK-0001", title="Test", due_date=datetime.now() - timedelta(days=1), priority=3)
    assert t.is_overdue() is True
    t.mark_done()
    assert t.status == Status.DONE
    assert t.is_overdue() is False


def test_project_len_and_completion():
    p = Project(name="P")
    assert len(p) == 0
    p.add_task(Task(id="TSK-0001", title="A", priority=3))
    p.add_task(Task(id="TSK-0002", title="B", priority=3))
    p.get_task("TSK-0001").mark_done()
    assert len(p) == 2
    assert p.completion_rate() == 50.0