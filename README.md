# lvTaskOverview

A personal Kanban-style task manager built with Python and PyQt6.

## Features

- **Board view** — three columns: Open, In Progress, Finished
- **Drag & drop** — move tasks between columns without opening them
- **Multiple projects** — Buildrr, school, SprookjesCraft (+ add your own)
- **Per-project filtering** — view all tasks or focus on one project
- **Task details** — title, description, subtasks with checkboxes, comments
- **Project management** — rename or delete projects from the sidebar
- **Light / dark mode** — toggle with ☀️/🌙 in the bottom of the sidebar, persisted between sessions
- **Data persistence** — saved to `~/.lvtaskoverview/data.json`

## Requirements

- Python 3.10+
- PyQt6

## Setup

```bash
pip install PyQt6
python main.py
```

Or launch via the installed app in `/Applications/lvTaskOverview.app`.

## Project structure

```
lvTaskOverview/
├── main.py              # Entry point
├── models.py            # Data models (Task, Subtask, Comment)
├── storage.py           # JSON persistence
├── assets/
│   └── icon.py          # App icon drawn with QPainter at runtime
└── ui/
    ├── theme.py          # Dark & light palettes + Qt stylesheet
    ├── main_window.py    # Root window, wires everything together
    ├── sidebar.py        # Project navigation sidebar
    ├── board_widget.py   # Three-column Kanban board
    ├── task_card.py      # Individual task card widget
    └── task_dialog.py    # Task detail/edit modal
```

## Data

All data is stored in `~/.lvtaskoverview/data.json` — outside the repo so it's never accidentally committed.
