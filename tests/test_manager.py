from taskflow import TaskManager


def test_manager_add_list_done():
    tm = TaskManager()
    tm.create_project("Uni")
    t1 = tm.add_task("Uni", "Finish report", due="2026-03-10", priority=4, tags=["school"])
    t2 = tm.add_task("Uni", "Study", priority=2)

    tasks_by_priority = tm.list_tasks("Uni", sort_by="priority")
    assert tasks_by_priority[0].id == t1.id  # higher priority first

    tm.mark_done("Uni", t2.id)
    done_tasks = tm.list_tasks("Uni", status="DONE")
    assert len(done_tasks) == 1
    assert done_tasks[0].id == t2.id

    found = tm.search("finish", project="Uni")
    assert len(found) == 1
    assert found[0].id == t1.id