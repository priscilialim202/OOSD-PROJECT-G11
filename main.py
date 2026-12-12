"""
/**************************
- YouthVital – The Holistic Youth Health & Balanced Lifestyle Optimizer
- File          : main.py
- Class(es)     : YouthVitalApp (Main Driver & Dashboard)
- Module        : System Integration / Main Entry Point
- Implemented by: Group 11 (All Members)
- Tested by     : <Tester Name> (<Matric Number>)
- AI usage      : Gemini / AI-02
-                 Modified: Connected all 4 modules and implemented Vitality Score formula
 **************************/
"""

from pathlib import Path
import sys
from typing import Dict

# Ensure project root is on sys.path
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from Modules.FoodModule.food_module import FoodModule

# Uncomment these imports once your teammates merge their module files into main:
# from Modules.SleepModule.sleep_module import SleepModule
from Modules.MovementModule.movement_module import MovementModule
# from Modules.ConnectionModule.connection_module import ConnectionModule


class YouthVitalApp:
    """Main driver class integrating all four YouthVital modules."""

    def __init__(self, user_id: str = "student_01", db_path: str = "data/vital_data.json") -> None:
        self.user_id = user_id
        self.db_path = db_path

        # Instantiate module objects (Rubric requires min. 4 objects across system)
        self.food_module = FoodModule(user_id=self.user_id, db_path=self.db_path)
        # self.sleep_module = SleepModule(user_id=self.user_id, db_path=self.db_path)
        self.movement_module = MovementModule(user_id=self.user_id, db_path=self.db_path)
        # self.connection_module = ConnectionModule(user_id=self.user_id, db_path=self.db_path)

    def get_module_scores(self) -> Dict[str, float]:
        """Reads current 0-100 scores from the shared JSON database."""
        data = self.food_module.load_data()
        return {
            "food": float(data.get("food", {}).get("nourishment_score", 0.0)),
            "sleep": float(data.get("sleep", {}).get("sleep_score", 0.0)),
            "movement": float(data.get("movement", {}).get("movement_score", 0.0)),
            "connection": float(data.get("connection", {}).get("social_score", 0.0)),
        }

    def calculate_vitality_score(self) -> float:
        """
        SRS Formula:
        Vitality Score z = (Food * 0.25) + (Sleep * 0.25) + (Movement * 0.25) + (Connections * 0.25)
        """
        scores = self.get_module_scores()
        vitality = (
            (scores["food"] * 0.25)
            + (scores["sleep"] * 0.25)
            + (scores["movement"] * 0.25)
            + (scores["connection"] * 0.25)
        )
        return round(vitality, 2)

    def run(self) -> None:
        """Displays the Main Dashboard and routes user commands to each module."""
        while True:
            scores = self.get_module_scores()
            vitality_score = self.calculate_vitality_score()

            print("\n========================================================")
            print("   YOUTHVITAL — HOLISTIC HEALTH & LIFESTYLE DASHBOARD   ")
            print("========================================================")
            print(f"User ID: {self.user_id}  |  AGGREGATE VITALITY SCORE: {vitality_score}/100")
            print("--------------------------------------------------------")
            print(f"  [1] Fuel & Nourish (Food)        : {scores['food']}/100")
            print(f"  [2] Rest & Reset (Sleep)         : {scores['sleep']}/100")
            print(f"  [3] Rise & Active (Movement)     : {scores['movement']}/100")
            print(f"  [4] Bond & Connect (Connections) : {scores['connection']}/100")
            print("--------------------------------------------------------")
            print("1. Open Module 1: Fuel & Nourish")
            print("2. Open Module 2: Rest & Reset")
            print("3. Open Module 3: Rise & Active")
            print("4. Open Module 4: Bond & Connect")
            print("0. Exit YouthVital")

            choice = input("Select module [0-4]: ").strip()

            if choice == "1":
                self.food_module.display_menu()
            elif choice == "2":
                # self.sleep_module.display_menu()
                print("[Info] Module 2 (SleepModule) pending merge.")
            elif choice == "3":
                self.movement_module.display_menu()
                print("[Info] Module 3 (MovementModule) pending merge.")
            elif choice == "4":
                # self.connection_module.display_menu()
                print("[Info] Module 4 (ConnectionModule) pending merge.")
            elif choice == "0":
                print("Exiting YouthVital. Stay healthy!")
                break
            else:
                print("Invalid command. Please enter 0-4.")


if __name__ == "__main__":
    app = YouthVitalApp(user_id="student_01")
    app.run()