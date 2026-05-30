from __future__ import annotations
import json
from pathlib import Path
from models import Task

DEFAULT_PROJECTS = ["Buildrr", "school", "SprookjesCraft"]
DATA_FILE = Path.home() / ".lvtaskoverview" / "data.json"


class Storage:
    def __init__(self, path: Path = DATA_FILE) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._data: dict = self._load_raw()

    def _load_raw(self) -> dict:
        if self.path.exists():
            try:
                return json.loads(self.path.read_text())
            except (json.JSONDecodeError, OSError):
                pass
        return {"projects": DEFAULT_PROJECTS, "tasks": []}

    def _save(self) -> None:
        self.path.write_text(json.dumps(self._data, indent=2))

    # --- Projects ---

    def get_projects(self) -> list[str]:
        return list(self._data.get("projects", DEFAULT_PROJECTS))

    def add_project(self, name: str) -> None:
        projects = self.get_projects()
        if name and name not in projects:
            projects.append(name)
            self._data["projects"] = projects
            self._save()

    def remove_project(self, name: str) -> None:
        projects = self.get_projects()
        if name in projects:
            projects.remove(name)
            self._data["projects"] = projects
            self._save()

    # --- Tasks ---

    def get_tasks(self) -> list[Task]:
        return [Task.from_dict(t) for t in self._data.get("tasks", [])]

    def save_task(self, task: Task) -> None:
        tasks = self._data.get("tasks", [])
        for i, t in enumerate(tasks):
            if t["id"] == task.id:
                tasks[i] = task.to_dict()
                self._data["tasks"] = tasks
                self._save()
                return
        tasks.append(task.to_dict())
        self._data["tasks"] = tasks
        self._save()

    def delete_task(self, task_id: str) -> None:
        tasks = [t for t in self._data.get("tasks", []) if t["id"] != task_id]
        self._data["tasks"] = tasks
        self._save()

    # --- Settings ---

    def get_setting(self, key: str, default=None):
        return self._data.get("settings", {}).get(key, default)

    def set_setting(self, key: str, value) -> None:
        self._data.setdefault("settings", {})[key] = value
        self._save()
