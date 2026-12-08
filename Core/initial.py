"""
/**************************
- YouthVital – The Holistic Youth Health & Balanced Lifestyle Optimizer
- File          : core/wellness_module.py
- Class(es)     : WellnessModuleAbstract
- Module        : Shared core
- Implemented by: <Student Name> (<Matric Number>)
- Tested by     : <Tester Name> (<Matric Number>)
- AI usage      : <AI Tool / Prompt ID, e.g., Gemini / AI-01>.
-                 Modified: <leave for the student to fill in>
 **************************/
"""

from abc import ABC, abstractmethod
from functools import singledispatchmethod
import json
from pathlib import Path
from typing import Any, Dict


class WellnessModuleAbstract(ABC):
    """Abstract base class for YouthVital wellness modules."""

    def __init__(
        self,
        module_name: str,
        user_id: str = "student_01",
        db_path: str = "data/vital_data.json",
        daily_score: float = 0.0,
    ) -> None:
        self._module_name = module_name
        self._user_id = user_id
        self._db_path = db_path
        self._daily_score = self._clamp_score(daily_score)

    @staticmethod
    def _clamp_score(score: float) -> float:
        return round(max(0.0, min(100.0, float(score))), 2)

    @property
    def module_name(self) -> str:
        return self._module_name

    @property
    def user_id(self) -> str:
        return self._user_id

    @property
    def db_path(self) -> str:
        return self._db_path

    @property
    def daily_score(self) -> float:
        return self._daily_score

    @daily_score.setter
    def daily_score(self, value: float) -> None:
        self._daily_score = self._clamp_score(value)

    def load_data(self) -> Dict[str, Any]:
        """Load shared JSON database safely, returning default structure if missing."""
        path = Path(self._db_path)
        if not path.exists():
            return {
                "user_id": self._user_id,
                "date": "2026-12-08",
                "food": {
                    "nourishment_score": 0.0,
                    "water_ml": 0,
                    "high_sugar_alert": False,
                },
                "sleep": {
                    "sleep_quality": 3,
                    "hours_slept": 7.0,
                    "sleep_debt": 0.0,
                    "sleep_score": 0.0,
                    "sleep_logs": [],
                },
                "movement": {
                    "active_minutes": 0,
                    "vitality_points": 0,
                    "movement_score": 0.0,
                },
                "connection": {
                    "social_score": 0.0,
                    "mood": "Normal",
                },
            }

        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Shared JSON database must contain a top-level JSON object.")
        return data

    def save_data(self, data: Dict[str, Any]) -> None:
        """Persist shared JSON database to disk."""
        path = Path(self._db_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)

    @singledispatchmethod
    def quick_action(self, payload: Any) -> str:
        """Overloaded helper method dispatched by argument type."""
        return f"[{self._module_name}] Unsupported input type: {type(payload).__name__}"

    @quick_action.register
    def _(self, message: str) -> str:
        return f"[{self._module_name}] Logged note: {message.strip()}"

    @quick_action.register
    def _(self, minutes: int) -> str:
        return f"[{self._module_name}] Set duration: {minutes} mins"

    @quick_action.register
    def _(self, settings: dict) -> str:
        keys = ", ".join(str(k) for k in settings.keys())
        return f"[{self._module_name}] Updated settings keys: [{keys}]"

    @abstractmethod
    def calculate_score(self) -> float:
        """Calculate and return a normalized 0-100 score for the module."""

    @abstractmethod
    def display_menu(self) -> None:
        """Display the interactive CLI menu for the module."""


__all__: list[str] = ["WellnessModuleAbstract"]
