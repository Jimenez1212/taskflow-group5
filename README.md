# TaskFlow

TaskFlow is a lightweight Python package for task and project management.

It allows users to create projects, add tasks, mark them as completed, filter them by status or tags, and store everything in a JSON file. The package also includes a command-line interface (CLI), which makes it easy to use directly from the terminal.

## Features

- Create and manage projects
- Add tasks with due dates, priorities, tags, and notes
- Mark tasks as done
- List tasks in a formatted table
- Filter tasks by tag or overdue status
- Show project statistics
- Save and load data with JSON
- Use the package through a CLI

## Project Structure

```text
taskflow/
├── pyproject.toml
├── README.md
├── src/
│   └── taskflow/
│       ├── __init__.py
│       ├── cli.py
│       ├── manager.py
│       ├── models.py
│       ├── storage.py
│       └── utils.py
└── tests/
    ├── test_manager.py
    ├── test_models.py
    └── test_storage.py
```


## Installation

You can install the package from TestPyPI:

pip install --index-url https://test.pypi.org/simple/ --no-deps
`taskflow-group5`

------------------------------------------------------------------------

## Basic Python Usage

```python
from taskflow import TaskManager

tm = TaskManager()

tm.create_project("Uni")

tm.add_task( project="Uni", title="Finish group work", due="2026-03-20",
priority=4, tags=\["python", "assignment"\] )

print(tm.stats("Uni"))
```

------------------------------------------------------------------------

## CLI Usage

Add a task:

```bash
taskflow add --project Uni --title "Finish group work PDF" --due
2026-03-20 --priority 4 --tags uni,python
```

List tasks:

```bash
taskflow list --project Uni
```

Filter tasks by tag:

```bash
taskflow list --project Uni --tag python
```

Show overdue tasks:

```bash
taskflow list --project Uni --overdue
```

Mark a task as done:

```bash
taskflow done --project Uni --id TSK-0001
```

Show statistics:

```bash
taskflow stats --project Uni
```

------------------------------------------------------------------------

## Data Storage

TaskFlow stores data in a JSON file called:

taskflow_db.json

This file is automatically created in the directory where the CLI is
executed.

------------------------------------------------------------------------

## Testing

Run the test suite with:

```bash
pytest -q
```

------------------------------------------------------------------------

## Build the Package

To build the distribution files:

```bash
python -m build
```

The built package will appear in the `dist/` folder.

------------------------------------------------------------------------

## License

MIT License
