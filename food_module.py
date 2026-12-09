"""
/**************************
- YouthVital – The Holistic Youth Health & Balanced Lifestyle Optimizer
- File          : Modules/FoodModule/food_module.py
- Class(es)     : FoodModule
- Module        : Module 1 - Fuel & Nourish
- Implemented by: Muhammad Izzad Firdauz Wan Azhal Bin Abdullah (<111129>)
- Tested by     : <Tester Name> (<Matric Number>)
- AI usage      : Gemini / AI-01
-                 Modified: Adapted to inherit from WellnessModuleAbstract in Core/initial.py
 **************************/
"""

from datetime import datetime, timedelta
from functools import singledispatchmethod
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional

# Ensure project root is in sys.path so `Core.initial` imports cleanly when run standalone
ROOT_DIR = Path(__file__).resolve().parents[2] if len(Path(__file__).resolve().parents) >= 3 else Path.cwd()
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

try:
    from Core.initial import WellnessModuleAbstract
except ImportError:
    from core.initial import WellnessModuleAbstract


class FoodModule(WellnessModuleAbstract):
    """Module 1: Fuel & Nourish - Dietary logging, meal recommender & crash predictor."""

    TIER_WEIGHTS: Dict[str, int] = {
        "Whole Foods": 25,
        "Balanced": 15,
        "Ultra-Processed": -10,
        "Sugar/Energy Drink": -20,
    }

    def __init__(
        self,
        user_id: str = "student_01",
        db_path: str = "data/vital_data.json",
    ) -> None:
        super().__init__(
            module_name="Fuel & Nourish",
            user_id=user_id,
            db_path=db_path,
            daily_score=50.0,
        )
        self.__meal_logs: List[Dict[str, Any]] = []
        self.__water_intake_ml: int = 0
        self.__nourishment_score: float = 50.0
        self.__crash_alerts: List[str] = []
        self.__meal_database: Dict[str, List[str]] = {
            "<5 mins": [
                "Peanut butter & banana wholemeal wrap",
                "Greek yogurt with oats and honey",
                "Boiled eggs (2) with wholegrain crackers",
            ],
            "10 mins": [
                "Upgraded instant noodles with 2 eggs & leafy greens (sawi/bok choy)",
                "Tuna & sweetcorn wholemeal sandwich",
                "Scrambled eggs on toast with cherry tomatoes",
            ],
            "20 mins": [
                "Stir-fried chicken breast with mixed veggies and brown rice",
                "One-pan garlic herb chicken & steamed broccoli",
                "Tofu and vegetable fried rice (low oil)",
            ],
        }
        self._load_existing_food_state()

    def _load_existing_food_state(self) -> None:
        """Restore saved food data from shared JSON if available."""
        data = self.load_data()
        food_data = data.get("food", {})
        self.__water_intake_ml = int(food_data.get("water_ml", 0))
        self.__meal_logs = list(food_data.get("meal_logs", []))
        if self.__meal_logs or self.__water_intake_ml > 0:
            self.calculate_score()
            self.predict_energy_crash()

    # --- Encapsulation Getters ---
    def get_nourishment_score(self) -> float:
        return self.__nourishment_score

    def get_water_intake(self) -> int:
        return self.__water_intake_ml

    def get_meal_logs(self) -> List[Dict[str, Any]]:
        return list(self.__meal_logs)

    # --- Polymorphism: Method Overloading via @singledispatchmethod ---
    @singledispatchmethod
    def log_meal(self, arg: Any, tier: str = "Balanced", time_str: Optional[str] = None) -> Dict[str, Any]:
        raise TypeError(f"Unsupported argument type for log_meal: {type(arg).__name__}")

    @log_meal.register
    def _(self, meal_name: str, tier: str = "Balanced", time_str: Optional[str] = None) -> Dict[str, Any]:
        """Overload 1: Log a meal using string arguments."""
        if tier not in self.TIER_WEIGHTS:
            raise ValueError(f"Invalid tier '{tier}'. Choose from: {list(self.TIER_WEIGHTS.keys())}")
        logged_time = time_str if time_str else datetime.now().strftime("%H:%M")
        # Validate HH:MM format
        datetime.strptime(logged_time, "%H:%M")

        entry: Dict[str, Any] = {
            "id": len(self.__meal_logs) + 1,
            "name": meal_name,
            "tier": tier,
            "time": logged_time,
        }
        self.__meal_logs.append(entry)
        self.calculate_score()
        self.predict_energy_crash()
        self._sync_to_json()
        return entry

    @log_meal.register
    def _(self, meal_dict: dict) -> Dict[str, Any]:
        """Overload 2: Log a meal using a dictionary payload."""
        return self.log_meal(
            str(meal_dict.get("name", "Unnamed Meal")),
            str(meal_dict.get("tier", "Balanced")),
            meal_dict.get("time"),
        )

    # --- Core CRUD Operations (Modify & Delete) ---
    def modify_meal(
        self,
        meal_id: int,
        new_name: Optional[str] = None,
        new_tier: Optional[str] = None,
        new_time: Optional[str] = None,
    ) -> bool:
        for meal in self.__meal_logs:
            if meal["id"] == meal_id:
                if new_name:
                    meal["name"] = new_name
                if new_tier:
                    if new_tier not in self.TIER_WEIGHTS:
                        raise ValueError(f"Invalid tier '{new_tier}'.")
                    meal["tier"] = new_tier
                if new_time:
                    datetime.strptime(new_time, "%H:%M")
                    meal["time"] = new_time
                self.calculate_score()
                self.predict_energy_crash()
                self._sync_to_json()
                return True
        return False

    def delete_meal(self, meal_id: int) -> bool:
        for idx, meal in enumerate(self.__meal_logs):
            if meal["id"] == meal_id:
                self.__meal_logs.pop(idx)
                for new_idx, item in enumerate(self.__meal_logs, start=1):
                    item["id"] = new_idx
                self.calculate_score()
                self.predict_energy_crash()
                self._sync_to_json()
                return True
        return False

    def log_water(self, amount_ml: int) -> int:
        if amount_ml <= 0:
            raise ValueError("Water amount must be greater than 0 ml.")
        self.__water_intake_ml += amount_ml
        self.calculate_score()
        self._sync_to_json()
        return self.__water_intake_ml

    # --- Polymorphism: Method Overriding ---
    def calculate_score(self) -> float:
        """FR-1.1: Calculate Nourishment Score (0-100) and sync with base daily_score."""
        base_score = 50.0
        meal_delta = sum(self.TIER_WEIGHTS[m["tier"]] for m in self.__meal_logs)
        water_bonus = min(15.0, (self.__water_intake_ml / 2000.0) * 15.0)
        self.daily_score = base_score + meal_delta + water_bonus
        self.__nourishment_score = self.daily_score
        return self.__nourishment_score

    def recommend_meal(self, prep_time: str) -> List[str]:
        """FR-1.2: Recommend quick, budget-friendly meals based on prep time."""
        return self.__meal_database.get(
            prep_time,
            ["No exact match. Please enter '<5 mins', '10 mins', or '20 mins'."],
        )

    def predict_energy_crash(self) -> List[str]:
        """FR-1.3: Predict fatigue/energy dips ~3 hours after high-sugar or ultra-processed food."""
        self.__crash_alerts.clear()
        for meal in self.__meal_logs:
            if meal["tier"] in ("Sugar/Energy Drink", "Ultra-Processed"):
                t_obj = datetime.strptime(meal["time"], "%H:%M")
                crash_time = (t_obj + timedelta(hours=3)).strftime("%H:%M")
                self.__crash_alerts.append(
                    f"High sugar/simple carb detected ({meal['name']} at {meal['time']}). "
                    f"Anticipating an energy crash around {crash_time}."
                )
        return self.__crash_alerts

    def _sync_to_json(self) -> None:
        """FR-1.4: Persist food metrics to shared data/vital_data.json."""
        data = self.load_data()
        data["food"] = {
            "nourishment_score": self.__nourishment_score,
            "water_ml": self.__water_intake_ml,
            "high_sugar_alert": len(self.__crash_alerts) > 0,
            "meal_logs": self.__meal_logs,
        }
        self.save_data(data)

    def display_menu(self) -> None:
        """Interactive CLI menu for Module 1."""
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
                    new_name = input("Enter new meal name (or press Enter to skip): ").strip() or None
                    new_tier = input("Enter new tier (or press Enter to skip): ").strip() or None
                    new_time = input("Enter new time HH:MM (or press Enter to skip): ").strip() or None
                    if self.modify_meal(m_id, new_name=new_name, new_tier=new_tier, new_time=new_time):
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
                    if not self.__meal_logs:
                        print("  No meals logged yet.")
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
