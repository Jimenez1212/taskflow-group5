from __future__ import annotations

import argparse
from pathlib import Path

from .manager import TaskManager
from .storage import save_json, load_json



DEFAULT_DB = Path("taskflow_db.json")

RESET = "\033[0m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"


def color_status(status: str) -> str:
    """Return colored status text for terminal output."""
    if status == "DONE":
        return f"{GREEN}{status}{RESET}"
    if status == "TODO":
        return f"{YELLOW}{status}{RESET}"
    return status


def print_task_table(tasks):
    """Pretty-print tasks in a table format with colors."""
    if not tasks:
        print("No tasks found.")
        return

    header = f"{'ID':<10} {'Title':<30} {'Status':<8} {'Priority':<8} {'Due':<12} {'Tags'}"
    print(header)
    print("-" * 85)

    for t in tasks:
        due = t.due_date.strftime("%Y-%m-%d") if t.due_date else "-"
        status = color_status(t.status.value)
        tags = ", ".join(t.tags) if t.tags else "-"
        title = t.title[:30]
        print(f"{t.id:<10} {title:<30} {status:<17} {t.priority:<8} {due:<12} {tags}")

def _load_or_new(path: Path) -> TaskManager:
    if path.exists():
        return load_json(path)
    return TaskManager()


def cmd_add(args) -> int:
    tm = _load_or_new(Path(args.db))
    if args.project not in tm.projects:
        tm.create_project(args.project)

    tags = [t.strip() for t in (args.tags.split(",") if args.tags else []) if t.strip()]
    task = tm.add_task(
        project=args.project,
        title=args.title,
        due=args.due,
        priority=args.priority,
        tags=tags,
        notes=args.notes,
    )
    save_json(tm, args.db)
    print(f"Added: {task}")
    return 0


def cmd_list(args) -> int:
    tm = _load_or_new(Path(args.db))
    overdue = True if args.overdue else None
    tasks = tm.list_tasks(
        project=args.project,
        status=args.status,
        overdue=overdue,
        tag=args.tag,
        sort_by=args.sort_by,
    )
    print_task_table(tasks)
    return 0


def cmd_done(args) -> int:
    tm = _load_or_new(Path(args.db))
    tm.mark_done(args.project, args.id)
    save_json(tm, args.db)
    print(f"Marked DONE: {args.id}")
    return 0


def cmd_stats(args) -> int:
    tm = _load_or_new(Path(args.db))
    s = tm.stats(project=args.project)
    print(s)
    return 0


def cmd_export(args) -> int:
    tm = _load_or_new(Path(args.db))
    save_json(tm, args.path)
    print(f"Exported to {args.path}")
    return 0


def cmd_import(args) -> int:
    tm = load_json(args.path)
    save_json(tm, args.db)
    print(f"Imported {args.path} into {args.db}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="taskflow", description="TaskFlow - Task & Project Manager")
    p.add_argument("--db", default=str(DEFAULT_DB), help=f"Path to JSON database (default: {DEFAULT_DB})")

    sub = p.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Add a task")
    add.add_argument("--project", required=True)
    add.add_argument("--title", required=True)
    add.add_argument("--due", default=None, help="YYYY-MM-DD")
    add.add_argument("--priority", type=int, default=3)
    add.add_argument("--tags", default=None, help="comma-separated tags")
    add.add_argument("--notes", default=None)
    add.set_defaults(func=cmd_add)

    ls = sub.add_parser("list", help="List tasks")
    ls.add_argument("--project", default=None)
    ls.add_argument("--status", default=None, choices=["TODO", "DONE"])
    ls.add_argument("--overdue", action="store_true")
    ls.add_argument("--tag", default=None)
    ls.add_argument("--sort-by", dest="sort_by", default=None, choices=["due", "priority", "created"])
    ls.set_defaults(func=cmd_list)

    done = sub.add_parser("done", help="Mark task as done")
    done.add_argument("--project", required=True)
    done.add_argument("--id", required=True, help="Task ID e.g. TSK-0001")
    done.set_defaults(func=cmd_done)

    st = sub.add_parser("stats", help="Show stats")
    st.add_argument("--project", default=None)
    st.set_defaults(func=cmd_stats)

    ex = sub.add_parser("export", help="Export DB to JSON path")
    ex.add_argument("--path", required=True)
    ex.set_defaults(func=cmd_export)

    im = sub.add_parser("import", help="Import JSON path into DB")
    im.add_argument("--path", required=True)
    im.set_defaults(func=cmd_import)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)