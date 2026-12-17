# *************************************************************************
# Unit Tests for SleepModule
# Implemented by Priscilia Lim Jyi Rou (112064)
# Tested by Muhammad Izzad Firdauz Wan Azhal Bin Abdullah (111129)
# Module 2: Rest & Reset (The Sleep Module)
# Project: YouthVital - The Holistic Youth Health & Balanced Lifestyle Optimizer
# Course: TMN2223 Object Oriented Software Development
# AI usage: Antigravity / Gemini — Full log: ai_usage_log.md
# *************************************************************************

from datetime import time as dt_time
import json
import os
import tempfile
import unittest

from main import vitality_score
from sleep_module import SleepModule
from wellness_module import WellnessModule


class _DummyModule(WellnessModule):
    """Minimal WellnessModule subclass for testing vitality_score() aggregation."""

    def __init__(self, name: str, score: float) -> None:
        super().__init__(module_name=name)
        self._daily_score = score

    def calculate_score(self) -> float:
        return self._daily_score

    def display_menu(self) -> None:
        pass


class TestSleepModule(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.json_path = os.path.join(self.temp_dir.name, "vital_data.json")
        self.sleep = SleepModule(data_file=self.json_path)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    # --- Suggested Test Cases (TC-01 to TC-04) ---
    def test_tc01_set_curfew_calculates_curfew_time(self) -> None:
        """TC-01: Set target bedtime 23:00 with 30 mins buffer -> Curfew time 22:30."""
        result = self.sleep.set_curfew("23:00", 30, screen_free_compliant=True)
        self.assertEqual(result["curfew_start"], "22:30")
        self.assertEqual(self.sleep.get_curfew_time(), "22:30")
        self.assertEqual(self.sleep.get_target_bedtime(), "23:00")
        self.assertEqual(self.sleep.get_screen_buffer_mins(), 30)
        self.assertTrue(self.sleep.is_screen_free_compliant())

    def test_tc01_midnight_wraparound_and_time_object_overload(self) -> None:
        """Overloaded set_curfew accepts datetime.time and handles midnight rollover."""
        result = self.sleep.set_curfew(dt_time(0, 15), 45, screen_free_compliant=False)
        self.assertEqual(result["curfew_start"], "23:30")
        self.assertFalse(self.sleep.is_screen_free_compliant())

    def test_tc02_log_sleep_session_records_debt_and_json(self) -> None:
        """TC-02: Log 5.5 hours slept against 8.0-hour target -> Sleep debt records 2.5 hours."""
        entry = self.sleep.log_sleep_session(
            hours_slept=5.5,
            sleep_quality=3,
            target_hours=8.0,
            screen_free_compliant=True,
        )
        self.assertEqual(entry["daily_debt"], 2.5)
        self.assertEqual(self.sleep.get_cumulative_sleep_debt(), 2.5)

        with open(self.json_path, "r", encoding="utf-8") as file:
            saved = json.load(file)
        self.assertEqual(saved["sleep"]["sleep_quality"], 3)
        self.assertEqual(saved["sleep"]["hours_slept"], 5.5)
        self.assertEqual(saved["sleep"]["sleep_debt"], 2.5)

    def test_tc03_generate_wind_down_outputs_5_min_offline_prompt(self) -> None:
        """TC-03: Trigger Wind-Down Coach -> Outputs a 5-minute offline activity prompt."""
        routine = self.sleep.generate_wind_down()
        self.assertEqual(routine["duration_mins"], 5)
        self.assertIn("5-Min", routine["prompt"])
        self.assertTrue(len(routine["routine"]) > 0)

        breathing = self.sleep.generate_wind_down(category="Breathing")
        self.assertEqual(breathing["category"], "Breathing")
        self.assertEqual(breathing["duration_mins"], 5)

    def test_tc04_delete_erroneous_sleep_log_recalculates_cumulative_debt(self) -> None:
        """TC-04: Delete an erroneous sleep log entry -> Cumulative 7-day sleep debt recalculates."""
        self.sleep.log_sleep_session(hours_slept=6.0, sleep_quality=4, target_hours=8.0, date="2026-12-01")
        self.sleep.log_sleep_session(hours_slept=2.0, sleep_quality=1, target_hours=8.0, date="2026-12-02")
        self.sleep.log_sleep_session(hours_slept=7.0, sleep_quality=4, target_hours=8.0, date="2026-12-03")
        self.assertEqual(self.sleep.get_cumulative_sleep_debt(), 9.0)

        removed = self.sleep.delete_sleep_record(1)
        self.assertEqual(removed["hours_slept"], 2.0)
        self.assertEqual(self.sleep.get_cumulative_sleep_debt(), 3.0)
        self.assertEqual(len(self.sleep.get_sleep_logs()), 2)

        with open(self.json_path, "r", encoding="utf-8") as file:
            saved = json.load(file)
        self.assertEqual(saved["sleep"]["sleep_debt"], 3.0)
        self.assertEqual(saved["sleep"]["hours_slept"], 7.0)

    # --- Additional OOP, Functionality & Integration Tests ---
    def test_modify_sleep_record_recalculates_debt_and_score(self) -> None:
        self.sleep.log_sleep_session(hours_slept=5.0, sleep_quality=2, target_hours=8.0)
        updated = self.sleep.update_sleep_record(0, action="modify", hours_slept=8.0, sleep_quality=5)
        self.assertIsNotNone(updated)
        self.assertEqual(updated["daily_debt"], 0.0)
        self.assertEqual(self.sleep.get_cumulative_sleep_debt(), 0.0)
        self.assertEqual(self.sleep.daily_score, 100.0)

    def test_seven_day_window_for_cumulative_debt(self) -> None:
        # Log 8 days: first day has 4.0 debt, next 7 days each have 1.0 debt
        self.sleep.log_sleep_session(hours_slept=4.0, sleep_quality=2, target_hours=8.0, date="2026-12-01")
        for day in range(2, 9):
            self.sleep.log_sleep_session(
                hours_slept=7.0, sleep_quality=4, target_hours=8.0, date=f"2026-12-0{day}"
            )
        # Only the last 7 entries should count -> 7 * 1.0 = 7.0
        self.assertEqual(self.sleep.get_cumulative_sleep_debt(), 7.0)

    def test_log_sleep_session_via_bedtime_and_wake_time_overload(self) -> None:
        entry = self.sleep.log_sleep_session(
            sleep_quality=4,
            target_hours=8.0,
            bedtime="23:30",
            wake_time="07:00",
        )
        self.assertEqual(entry["hours_slept"], 7.5)
        self.assertEqual(entry["daily_debt"], 0.5)

    def test_polymorphism_inheritance_and_encapsulation(self) -> None:
        self.assertIsInstance(self.sleep, WellnessModule)
        self.assertEqual(self.sleep.calculate_score(5, 8.0, 8.0), 100.0)
        self.assertEqual(self.sleep.calculate_score(3, 5.5, 8.0), 64.38)

        # Mutating returned copy must not mutate encapsulated internal logs
        self.sleep.log_sleep_session(hours_slept=7.0, sleep_quality=4)
        logs_copy = self.sleep.get_sleep_logs()
        logs_copy.clear()
        self.assertEqual(len(self.sleep.get_sleep_logs()), 1)

    def test_preserves_other_modules_data_and_dashboard_vitality_score(self) -> None:
        initial = {
            "food": {"nourishment_score": 80.0},
            "movement": {"movement_score": 60.0},
            "connection": {"social_score": 100.0},
        }
        with open(self.json_path, "w", encoding="utf-8") as file:
            json.dump(initial, file)

        sleep = SleepModule(data_file=self.json_path)
        sleep.log_sleep_session(hours_slept=8.0, sleep_quality=5, target_hours=8.0)  # sleep_score = 100.0

        with open(self.json_path, "r", encoding="utf-8") as file:
            merged = json.load(file)
        self.assertEqual(merged["food"]["nourishment_score"], 80.0)
        self.assertEqual(merged["sleep"]["sleep_quality"], 5)

        modules = {
            "1": _DummyModule("Fuel & Nourish", 80.0),
            "2": sleep,
            "3": _DummyModule("Rise & Active", 60.0),
            "4": _DummyModule("Bond & Connect", 100.0),
        }
        # (80 * 0.25) + (100 * 0.25) + (60 * 0.25) + (100 * 0.25) = 85.0
        self.assertEqual(vitality_score(modules), 85.0)

    def test_invalid_inputs_raise_appropriate_errors(self) -> None:
        with self.assertRaises(ValueError):
            self.sleep.set_curfew("25:99", 30)
        with self.assertRaises(ValueError):
            self.sleep.log_sleep_session(hours_slept=7.0, sleep_quality=6)
        with self.assertRaises(IndexError):
            self.sleep.delete_sleep_record(0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
