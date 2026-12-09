"""
**********************************************************************
Class FoodModule (Module 1: Fuel & Nourish)
Implemented by: Muhammad Izzad Firdauz Wan Azhal Bin Abdullah (111129)
**********************************************************************
"""

from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from functools import singledispatchmethod
import json
import os


class WellnessModule(ABC):
    """Abstract Superclass for all Youth Vital modules."""

    def __init__(self, module_name: str, user_id: str, db_path: str = "vital_data.json"):
        self._module_name = module_name
        self._user_id = user_id
        self._db_path = db_path
        self._daily_score = 0.0

    def load_data(self) -> dict:
        if not os.path.exists(self._db_path):
            return {
                "user_id": self._user_id,
                "date": datetime.now().strftime("%Y-%m-%d"),
                "food": {"nourishment_score": 0.0, "water_ml": 0, "high_sugar_alert": False},
                "sleep": {"sleep_quality": 3, "hours_slept": 7.0, "sleep_debt": 1.0},
                "movement": {"active_minutes": 0, "vitality_points": 0, "movement_score": 0.0},
                "connection": {"social_score": 0.0, "mood": "Normal"}
            }
        with open(self._db_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def save_data(self, section: str, payload: dict) -> None:
        data = self.load_data()
        data[section] = payload
        with open(self._db_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    @abstractmethod
    def calculate_score(self) -> float:
        pass

    @abstractmethod
    def display_menu(self) -> None:
        pass


class FoodModule(WellnessModule):
    """Module 1: Fuel & Nourish - Dietary logging, meal recommender & crash predictor."""

    TIER_WEIGHTS = {
        "Whole Foods": 25,
        "Balanced": 15,
        "Ultra-Processed": -10,
        "Sugar/Energy Drink": -20
    }

    def __init__(self, user_id: str, db_path: str = "vital_data.json"):
        super().__init__("Fuel & Nourish", user_id, db_path)
        self.__meal_logs = []
        self.__water_intake_ml = 0
        self.__nourishment_score = 50.0  # Neutral baseline
        self.__crash_alerts = []
        self.__meal_database = {
            "<5 mins": [
                "Peanut butter & banana wholemeal wrap",
                "Greek yogurt with oats and honey",
                "Boiled eggs (2) with wholegrain crackers"
            ],
            "10 mins": [
                "Upgraded instant noodles with 2 eggs & leafy greens (sawi/bok choy)",
                "Tuna & sweetcorn wholemeal sandwich",
                "Scrambled eggs on toast with cherry tomatoes"
            ],
            "20 mins": [
                "Stir-fried chicken breast with mixed veggies and brown rice",
                "One-pan garlic herb chicken & steamed broccoli",
                "Tofu and vegetable fried rice (low oil)"
            ]
        }

    # --- Encapsulation Getters ---
    def get_nourishment_score(self) -> float:
        return self.__nourishment_score

    def get_meal_logs(self) -> list:
        return list(self.__meal_logs)

    # --- Polymorphism: Method Overloading via @singledispatchmethod ---
    @singledispatchmethod
    def log_meal(self, arg, tier: str = "Balanced", time_str: str = None) -> dict:
        raise TypeError("Unsupported argument type for log_meal")

    @log_meal.register
    def _(self, meal_name: str, tier: str = "Balanced", time_str: str = None) -> dict:
        """Overload 1: Log meal using individual string parameters."""
        if tier not in self.TIER_WEIGHTS:
            raise ValueError(f"Invalid tier '{tier}'. Choose from {list(self.TIER_WEIGHTS.keys())}")
        logged_time = time_str if time_str else datetime.now().strftime("%H:%M")
        entry = {
            "id": len(self.__meal_logs) + 1,
            "name": meal_name,
            "tier": tier,
            "time": logged_time
        }
        self.__meal_logs.append(entry)
        self.calculate_score()
        self.predict_energy_crash()
        self._sync_to_json()
        return entry

    @log_meal.register
    def _(self, meal_dict: dict) -> dict:
        """Overload 2: Log meal using a pre-structured dictionary object."""
        return self.log_meal(
            meal_dict.get("name", "Unnamed Meal"),
            meal_dict.get("tier", "Balanced"),
            meal_dict.get("time")
        )

    # --- Core CRUD Operations (Modify & Delete) ---
    def modify_meal(self, meal_id: int, new_name: str = None, new_tier: str = None, new_time: str = None) -> bool:
        for meal in self.__meal_logs:
            if meal["id"] == meal_id:
                if new_name:
                    meal["name"] = new_name
                if new_tier:
                    if new_tier not in self.TIER_WEIGHTS:
                        raise ValueError("Invalid dietary tier.")
                    meal["tier"] = new_tier
                if new_time:
                    meal["time"] = new_time
                self.calculate_score()
                self.predict_energy_crash()
                self._sync_to_json()
                return True
        return False

    def delete_meal(self, meal_id: int) -> bool:
        for i, meal in enumerate(self.__meal_logs):
            if meal["id"] == meal_id:
                self.__meal_logs.pop(i)
                # Re-index IDs cleanly
                for idx, item in enumerate(self.__meal_logs, start=1):
                    item["id"] = idx
                self.calculate_score()
                self.predict_energy_crash()
                self._sync_to_json()
                return True
        return False

    def log_water(self, amount_ml: int) -> int:
        if amount_ml <= 0:
            raise ValueError("Water amount must be positive.")
        self.__water_intake_ml += amount_ml
        self.calculate_score()
        self._sync_to_json()
        return self.__water_intake_ml

    # --- Polymorphism: Method Overriding ---
    def calculate_score(self) -> float:
        """Calculates Nourishment Score (0-100) from food tier ratio + hydration bonus."""
        base_score = 50.0
        meal_delta = sum(self.TIER_WEIGHTS[m["tier"]] for m in self.__meal_logs)
        water_bonus = min(15.0, (self.__water_intake_ml / 2000.0) * 15.0)
        raw_score = base_score + meal_delta + water_bonus
        self.__nourishment_score = round(max(0.0, min(100.0, raw_score)), 2)
        self._daily_score = self.__nourishment_score
        return self.__nourishment_score

    def recommend_meal(self, prep_time: str) -> list:
        """FR-1.2: Returns budget-friendly healthy meals based on available prep time."""
        return self.__meal_database.get(prep_time, ["No exact match. Try '<5 mins', '10 mins', or '20 mins'."])

    def predict_energy_crash(self) -> list:
        """FR-1.3: Predicts fatigue/glucose dip 3 hours after Sugar/Energy Drink or Ultra-Processed intake."""
        self.__crash_alerts.clear()
        for meal in self.__meal_logs:
            if meal["tier"] in ("Sugar/Energy Drink", "Ultra-Processed"):
                try:
                    t_obj = datetime.strptime(meal["time"], "%H:%M")
                    crash_time = (t_obj + timedelta(hours=3)).strftime("%H:%M")
                    self.__crash_alerts.append(
                        f"High sugar/simple carb detected ({meal['name']} at {meal['time']}). "
                        f"Anticipating an energy crash around {crash_time}."
                    )
                except ValueError:
                    self.__crash_alerts.append(
                        f"High sugar/simple carb detected ({meal['name']}). Anticipating an energy crash in ~3 hours."
                    )
        return self.__crash_alerts

    def _sync_to_json(self) -> None:
        """FR-1.4: Saves Nourishment Score and water intake to shared JSON for Modules 2, 3, and main.py."""
        payload = {
            "nourishment_score": self.__nourishment_score,
            "water_ml": self.__water_intake_ml,
            "high_sugar_alert": len(self.__crash_alerts) > 0,
            "meals_logged": len(self.__meal_logs)
        }
        self.save_data("food", payload)

    def display_menu(self) -> None:
        """UI for Module 1 following uniform CLI terminology."""
        while True:
            print("\n=== MODULE 1: FUEL & NOURISH ===")
            print(f"Current Nourishment Score: {self.__nourishment_score}/100 | Water: {self.__water_intake_ml} ml")
            if self.__crash_alerts:
                for alert in self.__crash_alerts:
                    print(f"[ALERT] {alert}")
            print("1. Log Meal (Add)")
            print("2. Modify Logged Meal")
            print("3. Delete Logged Meal")
            print("4. Log Water Intake")
            print("5. Easy-Healthy Meal Recommender")
            print("6. View All Logged Meals")
            print("0. Return to Main Dashboard")

            choice = input("Select command [0-6]: ").strip()
            try:
                if choice == "1":
                    name = input("Enter meal name: ").strip()
                    print("Tiers: Whole Foods | Balanced | Ultra-Processed | Sugar/Energy Drink")
                    tier = input("Enter dietary tier: ").strip()
                    t_str = input("Enter time (HH:MM, e.g. 12:30): ").strip()
                    entry = self.log_meal(name, tier, t_str)
                    print(f"Logged: {entry}")
                elif choice == "2":
                    m_id = int(input("Enter Meal ID to modify: "))
                    new_tier = input("Enter new tier (or press Enter to skip): ").strip() or None
                    new_time = input("Enter new time HH:MM (or press Enter to skip): ").strip() or None
                    if self.modify_meal(m_id, new_tier=new_tier, new_time=new_time):
                        print("Meal updated successfully.")
                    else:
                        print("Error: Meal ID not found.")
                elif choice == "3":
                    m_id = int(input("Enter Meal ID to delete: "))
                    if self.delete_meal(m_id):
                        print("Meal deleted successfully.")
                    else:
                        print("Error: Meal ID not found.")
                elif choice == "4":
                    ml = int(input("Enter water amount (ml): "))
                    total = self.log_water(ml)
                    print(f"Total water intake: {total} ml")
                elif choice == "5":
                    prep = input("Available prep time (<5 mins / 10 mins / 20 mins): ").strip()
                    print("Recommended Meals:")
                    for idx, item in enumerate(self.recommend_meal(prep), 1):
                        print(f"  {idx}. {item}")
                elif choice == "6":
                    for m in self.__meal_logs:
                        print(f"  [{m['id']}] {m['time']} - {m['name']} ({m['tier']})")
                elif choice == "0":
                    break
                else:
                    print("Invalid command. Enter 0-6.")
            except Exception as e:
                print(f"Input Error: {e}")


if __name__ == "__main__":
    food_app = FoodModule(user_id="student_01")
    food_app.display_menu()