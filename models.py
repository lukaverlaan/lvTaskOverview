from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime


def _new_id() -> str:
    return str(uuid.uuid4())


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


@dataclass
class Subtask:
    title: str
    done: bool = False
    id: str = field(default_factory=_new_id)

    def to_dict(self) -> dict:
        return {"id": self.id, "title": self.title, "done": self.done}

    @classmethod
    def from_dict(cls, d: dict) -> Subtask:
        return cls(id=d["id"], title=d["title"], done=d.get("done", False))


@dataclass
class Comment:
    text: str
    created_at: str = field(default_factory=_now)
    id: str = field(default_factory=_new_id)

    def to_dict(self) -> dict:
        return {"id": self.id, "text": self.text, "created_at": self.created_at}

    @classmethod
    def from_dict(cls, d: dict) -> Comment:
        return cls(id=d["id"], text=d["text"], created_at=d.get("created_at", ""))


STATUSES = ["open", "in_progress", "finished"]
STATUS_LABELS = {"open": "Open", "in_progress": "In Progress", "finished": "Finished"}


@dataclass
class Task:
    title: str
    project: str
    status: str = "open"
    description: str = ""
    subtasks: list[Subtask] = field(default_factory=list)
    comments: list[Comment] = field(default_factory=list)
    created_at: str = field(default_factory=_now)
    id: str = field(default_factory=_new_id)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "project": self.project,
            "status": self.status,
            "description": self.description,
            "subtasks": [s.to_dict() for s in self.subtasks],
            "comments": [c.to_dict() for c in self.comments],
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, d: dict) -> Task:
        return cls(
            id=d["id"],
            title=d["title"],
            project=d.get("project", ""),
            status=d.get("status", "open"),
            description=d.get("description", ""),
            subtasks=[Subtask.from_dict(s) for s in d.get("subtasks", [])],
            comments=[Comment.from_dict(c) for c in d.get("comments", [])],
            created_at=d.get("created_at", ""),
        )
