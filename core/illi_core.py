"""
Illi — Advanced Personal AI Assistant
Created by Muhammad Farhan

Fully local core engine.
"""

import json
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MEMORY_DIR = BASE_DIR / "memory"


class IlliCore:
    def __init__(self):
        self.name = "ILLI AI"
        self.creator = "Muhammad Farhan"
        self.version = "1.2.6"
        self.memory = {}
        self.load_memory()
        print(f"[Illi] Core v{self.version} initialized")
        print(f"[Illi] Created by {self.creator}")

    def load_memory(self):
        path = MEMORY_DIR / "user_memory.json"
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                self.memory = json.load(f)
        else:
            self.memory = {
                "user_name": "",
                "preferences": {"language": "roman_urdu", "greeting_style": "islamic"},
                "goals": [],
                "habits": [],
                "notes": [],
                "created_at": datetime.now().isoformat()
            }
            self.save_memory()

    def save_memory(self):
        MEMORY_DIR.mkdir(parents=True, exist_ok=True)
        with open(MEMORY_DIR / "user_memory.json", "w", encoding="utf-8") as f:
            json.dump(self.memory, f, indent=2, ensure_ascii=False)

    def remember(self, key: str, value):
        self.memory[key] = value
        self.save_memory()
        return f"JazakAllah, yaad rakh liya: {key}"

    def recall(self, key: str):
        return self.memory.get(key)

    def greeting(self) -> str:
        hour = datetime.now().hour
        if 5 <= hour < 12:
            return "Assalam o Alaikum — Subah Bakhair!"
        if 12 <= hour < 17:
            return "Assalam o Alaikum — Good Afternoon!"
        if 17 <= hour < 20:
            return "Assalam o Alaikum — Sham Bakhair!"
        return "Assalam o Alaikum — Good Night!"

    def status(self) -> dict:
        return {
            "name": self.name,
            "version": self.version,
            "creator": self.creator,
            "memory_keys": len(self.memory),
            "status": "online",
            "mode": "fully local"
        }


if __name__ == "__main__":
    illi = IlliCore()
    print(illi.greeting())
    print(illi.status())
