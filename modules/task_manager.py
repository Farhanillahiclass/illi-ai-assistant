"""Illi Task & Goal Manager — Local priority tasks"""

import json
from datetime import datetime
from pathlib import Path

TASKS_FILE = Path(__file__).resolve().parent.parent / "memory" / "tasks.json"


class TaskManager:
    def __init__(self):
        self.tasks = []
        self.load()

    def load(self):
        if TASKS_FILE.exists():
            with open(TASKS_FILE, "r", encoding="utf-8") as f:
                self.tasks = json.load(f)
        else:
            self.tasks = []

    def save(self):
        TASKS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(TASKS_FILE, "w", encoding="utf-8") as f:
            json.dump(self.tasks, f, indent=2, ensure_ascii=False)

    def add(self, title: str, priority: str = "medium", due: str = None):
        task = {
            "id": len(self.tasks) + 1,
            "title": title,
            "priority": priority,
            "due": due,
            "completed": False,
            "created_at": datetime.now().isoformat()
        }
        self.tasks.append(task)
        self.save()
        return task

    def complete(self, task_id: int) -> bool:
        for t in self.tasks:
            if t["id"] == task_id:
                t["completed"] = True
                t["completed_at"] = datetime.now().isoformat()
                self.save()
                return True
        return False

    def list_pending(self):
        return [t for t in self.tasks if not t["completed"]]

    def list_overdue(self):
        now = datetime.now()
        result = []
        for t in self.list_pending():
            if t.get("due"):
                try:
                    if datetime.fromisoformat(t["due"]) < now:
                        result.append(t)
                except ValueError:
                    pass
        return result
