# *************************************************************************
# Base Class: WellnessModule (Abstract Superclass)
#Implemented by: Priscilia Lim Jyi Rou (112064)
#Tested by: (Student Name) (Matric No.)
# AI Usage: Generated with Antigravity
# Project: YouthVital - The Holistic Youth Health & Balanced Lifestyle Optimizer
# Course: TMN2223 Object Oriented Software Development
# *************************************************************************

from abc import ABC, abstractmethod
import json
import os


class WellnessModule(ABC):
    """
    Abstract base class representing a core YouthVital wellness dimension.
    Enforces encapsulation, abstraction, and a consistent polymorphic interface
    across all four modules (Food, Sleep, Movement, Social Connections).
    """

    def __init__(self, module_name: str, data_file: str = "vital_data.json") -> None:
        self.__module_name = module_name
        self.__data_file = data_file
        self.__score = 0.0

    # --- Encapsulation: Getters and Setters ---
    def get_module_name(self) -> str:
        """Return the display name of the wellness module."""
        return self.__module_name

    def get_data_file(self) -> str:
        """Return the path to the shared JSON database file."""
        return self.__data_file

    def set_data_file(self, data_file: str) -> None:
        """Update the path to the shared JSON database file."""
        if not isinstance(data_file, str) or not data_file.strip():
            raise ValueError("Data file path must be a non-empty string.")
        self.__data_file = data_file.strip()

    def get_score(self) -> float:
        """Return the module's current 0-100 wellness score."""
        return self.__score

    def _set_score(self, score: float) -> None:
        """Protected setter to clamp and store the module's 0-100 score."""
        clamped = max(0.0, min(100.0, float(score)))
        self.__score = round(clamped, 2)

    # --- Shared JSON Persistence Helpers (Low Coupling) ---
    def load_vital_data(self) -> dict:
        """Read and return the shared vital_data.json dictionary safely."""
        if not os.path.exists(self.__data_file):
            return {}
        try:
            with open(self.__data_file, "r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, dict) else {}
        except (json.JSONDecodeError, OSError):
            return {}

    def save_vital_data(self, data: dict) -> None:
        """Persist the shared dictionary back to vital_data.json."""
        if not isinstance(data, dict):
            raise TypeError("Vital data payload must be a dictionary.")
        directory = os.path.dirname(self.__data_file)
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(self.__data_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

    # --- Abstract Methods (Polymorphism via Overriding) ---
    @abstractmethod
    def calculate_score(self) -> float:
        """Calculate and return the module's 0-100 score."""
        raise NotImplementedError

    @abstractmethod
    def get_summary(self) -> str:
        """Return a formatted status summary for the module."""
        raise NotImplementedError

    @abstractmethod
    def display_menu(self) -> None:
        """Run the module's standardized interactive CLI interface."""
        raise NotImplementedError
