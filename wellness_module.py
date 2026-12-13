# Class WellnessModule (abstract base class) - shared by all four modules
# Base class drafted by the group; owner: [Name] ([Matric Number])
from abc import ABC, abstractmethod
import copy
import json
import os
from datetime import date

DEFAULT_DATA = {
    "user_id": "student_01",
    "date": "",
    "food": {"nourishment_score": 0, "water_ml": 0, "high_sugar_alert": False},
    "sleep": {"sleep_quality": 0, "hours_slept": 0.0, "sleep_debt": 0.0, "sleep_score": 0},
    "movement": {"active_minutes": 0, "vitality_points": 0, "movement_score": 0},
    "connection": {"social_score": 0, "mood": "Normal"},
}


class WellnessModule(ABC):
    """Abstract superclass. Subclasses MUST override calculate_score()
    and display_menu() (abstraction + polymorphism)."""

    def __init__(self, module_name, user_id="student_01", db_path="vital_data.json"):
        self._module_name = module_name      # encapsulated (protected) attributes
        self._user_id = user_id
        self._db_path = db_path              # shared JSON file
        self._daily_score = 0                # 0-100

    # ---------- getters ----------
    @property
    def module_name(self):
        return self._module_name

    @property
    def daily_score(self):
        return self._daily_score

    # ---------- shared JSON access ----------
    def load_data(self):
        """Read the shared JSON; fall back to defaults if missing/corrupt."""
        data = copy.deepcopy(DEFAULT_DATA)
        if os.path.exists(self._db_path):
            try:
                with open(self._db_path, "r", encoding="utf-8") as f:
                    stored = json.load(f)
                for key, value in stored.items():
                    if isinstance(value, dict) and isinstance(data.get(key), dict):
                        data[key].update(value)
                    else:
                        data[key] = value
            except (json.JSONDecodeError, OSError):
                print("[Warning] vital_data.json unreadable - using defaults.")
        data["user_id"] = self._user_id
        return data

    def save_data(self, data):
        """Write the whole structure back to the shared JSON."""
        data["date"] = date.today().isoformat()
        with open(self._db_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def update_section(self, section, values):
        """Read-modify-write ONLY this module's section so other modules' data is kept."""
        data = self.load_data()
        data[section].update(values)
        self.save_data(data)

    # ---------- abstract methods ----------
    @abstractmethod
    def calculate_score(self):
        """Return this module's 0-100 score."""

    @abstractmethod
    def display_menu(self):
        """Run this module's console menu."""
