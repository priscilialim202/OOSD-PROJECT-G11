# Class ConnectionModule Implemented by [Name] ([Matric Number])
from wellness_module import WellnessModule


class ConnectionModule(WellnessModule):
    """STUB - replace with your full implementation (see SRS for FR list)."""

    def __init__(self, user_id="student_01", db_path="vital_data.json"):
        super().__init__("Bond & Connect", user_id, db_path)

    def calculate_score(self):
        self._daily_score = self.load_data()["connection"].get("social_score", 0)
        return self._daily_score

    def display_menu(self):
        print("\n=== Bond & Connect (Connection Module) ===")
        print("[stub] display_menu() called - implement your menu here.")
