from __future__ import annotations

import json
from pathlib import Path
from typing import Union

from .manager import TaskManager


PathLike = Union[str, Path]


def save_json(manager: TaskManager, path: PathLike) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    data = manager.to_dict()
    p.write_text(json.dumps(data, indent=2), encoding="utf-8")


def load_json(path: PathLike) -> TaskManager:
    p = Path(path)
    data = json.loads(p.read_text(encoding="utf-8"))
    return TaskManager.from_dict(data)