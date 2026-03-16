from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Generator, Iterable, Optional, Any, List

from .models import Project, Task, Status
from .utils import parse_date, validate_priority, validate_task_id, timed


@dataclass
class TaskManager:
    projects: Dict[str, Project] = field(default_factory=dict)
    _counter: int = 0  # internal id counter

    def create_project(self, name: str) -> Project:
        name = name.strip()
        if not name:
            raise ValueError("Project name cannot be empty")
        if name in self.projects:
            raise ValueError(f"Project already exists: {name}")
        proj = Project(name=name)
        self.projects[name] = proj
        return proj

    def get_project(self, name: str) -> Project:
        if name not in self.projects:
            raise KeyError(f"Project not found: {name}")
        return self.projects[name]

    def _next_id(self) -> str:
        self._counter += 1
        return f"TSK-{self._counter:04d}"

    def add_task(
        self,
        project: str,
        title: str,
        due: Optional[str] = None,
        priority: int = 3,
        tags: Optional[Iterable[str]] = None,
        notes: Optional[str] = None,
        task_id: Optional[str] = None,
    ) -> Task:
        proj = self.get_project(project)
        title = title.strip()
        if not title:
            raise ValueError("Task title cannot be empty")

        priority = validate_priority(priority)
        due_dt = parse_date(due)

        if task_id is None:
            task_id = self._next_id()
        else:
            validate_task_id(task_id)

        task = Task(
            id=task_id,
            title=title,
            due_date=due_dt,
            priority=priority,
            tags=list(tags) if tags else [],
            notes=notes,
        )
        proj.add_task(task)
        return task

    def mark_done(self, project: str, task_id: str) -> None:
        proj = self.get_project(project)
        task = proj.get_task(task_id)
        task.mark_done()

    def delete_task(self, project: str, task_id: str) -> None:
        proj = self.get_project(project)
        proj.remove_task(task_id)

    def iter_tasks(
        self,
        project: Optional[str] = None,
        status: Optional[Status] = None,
        overdue: Optional[bool] = None,
        tag: Optional[str] = None,
    ) -> Generator[Task, None, None]:
        projects = [self.get_project(project)] if project else self.projects.values()
        now = datetime.now()

        for proj in projects:
            for task in proj.tasks:
                if status is not None and task.status != status:
                    continue
                if overdue is not None and task.is_overdue(now) != overdue:
                    continue
                if tag is not None and tag not in task.tags:
                    continue
                yield task

    def list_tasks(
        self,
        project: Optional[str] = None,
        status: Optional[str] = None,
        overdue: Optional[bool] = None,
        tag: Optional[str] = None,
        sort_by: Optional[str] = None,
    ) -> List[Task]:
        st = Status(status) if status else None
        tasks = list(self.iter_tasks(project=project, status=st, overdue=overdue, tag=tag))

        if sort_by:
            if sort_by == "due":
                tasks.sort(key=lambda t: (t.due_date is None, t.due_date or datetime.max))
            elif sort_by == "priority":
                tasks.sort(key=lambda t: t.priority, reverse=True)
            elif sort_by == "created":
                tasks.sort(key=lambda t: t.created_at)
            else:
                raise ValueError("sort_by must be one of: due, priority, created")
        return tasks

    def search(self, query: str, project: Optional[str] = None) -> List[Task]:
        q = query.strip().lower()
        if not q:
            return []
        return [t for t in self.iter_tasks(project=project) if q in t.title.lower() or (t.notes or "").lower().find(q) != -1]

    @timed
    def stats(self, project: Optional[str] = None) -> Dict[str, Any]:
        tasks = list(self.iter_tasks(project=project))
        total = len(tasks)
        done = sum(1 for t in tasks if t.status == Status.DONE)
        overdue = sum(1 for t in tasks if t.is_overdue())
        completion = (done / total * 100.0) if total else 0.0
        return {
            "project": project,
            "total_tasks": total,
            "completed_tasks": done,
            "overdue_tasks": overdue,
            "completion_rate": round(completion, 2),
        }

    def to_dict(self) -> Dict[str, Any]:
        return {
            "_counter": self._counter,
            "projects": [p.to_dict() for p in self.projects.values()],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TaskManager":
        tm = cls()
        tm._counter = int(data.get("_counter", 0))
        for pd in data.get("projects", []):
            proj = Project.from_dict(pd)
            tm.projects[proj.name] = proj
        return tm