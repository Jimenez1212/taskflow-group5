from __future__ import annotations

import re
import time
from datetime import datetime
from functools import wraps
from typing import Callable, Optional

DATE_FMT = "%Y-%m-%d"
TASK_ID_RE = re.compile(r"^TSK-\d{4}$")


def parse_date(value: Optional[str]) -> Optional[datetime]:
    """Parse YYYY-MM-DD into datetime (naive). Return None if value is None/empty."""
    if value is None:
        return None
    value = value.strip()
    if not value:
        return None
    return datetime.strptime(value, DATE_FMT)


def format_date(dt: Optional[datetime]) -> Optional[str]:
    """Format datetime into YYYY-MM-DD (naive)."""
    if dt is None:
        return None
    return dt.strftime(DATE_FMT)


def validate_priority(priority: int) -> int:
    """Priority must be int 1..5."""
    if not isinstance(priority, int):
        raise TypeError("priority must be an int")
    if priority < 1 or priority > 5:
        raise ValueError("priority must be between 1 and 5")
    return priority


def validate_task_id(task_id: str) -> str:
    """Validate ID format: TSK-0001."""
    if not TASK_ID_RE.match(task_id):
        raise ValueError(f"Invalid task_id '{task_id}'. Expected format: TSK-0001")
    return task_id


def timed(func: Callable):
    """Decorator to measure execution time (seconds) and attach it to result metadata when possible."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        out = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        # Non-invasive: if result is a dict, attach timing
        if isinstance(out, dict):
            out["_seconds"] = elapsed
        return out
    return wrapper