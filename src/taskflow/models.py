from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any

from .utils import validate_priority, format_date


class Status(str, Enum):
    TODO = "TODO"
    DONE = "DONE"


@dataclass(slots=True)
class Task:
    id: str
    title: str
    created_at: datetime = field(default_factory=datetime.now)
    due_date: Optional[datetime] = None
    priority: int = 3
    status: Status = Status.TODO
    tags: List[str] = field(default_factory=list)
    notes: Optional[str] = None

    def __post_init__(self) -> None:
        self.priority = validate_priority(self.priority)
        # Normalize tags: remove empties, strip
        self.tags = [t.strip() for t in self.tags if t and t.strip()]

    def mark_done(self) -> None:
        self.status = Status.DONE

    def is_overdue(self, now: Optional[datetime] = None) -> bool:
        if self.due_date is None:
            return False
        if now is None:
            now = datetime.now()
        return self.status != Status.DONE and self.due_date.date() < now.date()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "created_at": self.created_at.isoformat(),
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "priority": self.priority,
            "status": self.status.value,
            "tags": list(self.tags),
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Task":
        return cls(
            id=data["id"],
            title=data["title"],
            created_at=datetime.fromisoformat(data["created_at"]),
            due_date=datetime.fromisoformat(data["due_date"]) if data.get("due_date") else None,
            priority=int(data.get("priority", 3)),
            status=Status(data.get("status", "TODO")),
            tags=list(data.get("tags", [])),
            notes=data.get("notes"),
        )

    def __repr__(self) -> str:
        due = format_date(self.due_date)
        return f"Task(id={self.id!r}, title={self.title!r}, status={self.status.value}, due={due}, priority={self.priority})"


@dataclass(slots=True)
class Project:
    name: str
    tasks: List[Task] = field(default_factory=list)

    def add_task(self, task: Task) -> None:
        if any(t.id == task.id for t in self.tasks):
            raise ValueError(f"Task id already exists in project '{self.name}': {task.id}")
        self.tasks.append(task)

    def get_task(self, task_id: str) -> Task:
        for t in self.tasks:
            if t.id == task_id:
                return t
        raise KeyError(f"Task not found in project '{self.name}': {task_id}")

    def remove_task(self, task_id: str) -> None:
        before = len(self.tasks)
        self.tasks = [t for t in self.tasks if t.id != task_id]
        if len(self.tasks) == before:
            raise KeyError(f"Task not found in project '{self.name}': {task_id}")

    def completion_rate(self) -> float:
        if not self.tasks:
            return 0.0
        done = sum(1 for t in self.tasks if t.status == Status.DONE)
        return (done / len(self.tasks)) * 100.0

    def to_dict(self) -> Dict[str, Any]:
        return {"name": self.name, "tasks": [t.to_dict() for t in self.tasks]}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Project":
        proj = cls(name=data["name"])
        for td in data.get("tasks", []):
            proj.tasks.append(Task.from_dict(td))
        return proj

    def __len__(self) -> int:
        return len(self.tasks)

    def __repr__(self) -> str:
        return f"Project(name={self.name!r}, tasks={len(self.tasks)})"