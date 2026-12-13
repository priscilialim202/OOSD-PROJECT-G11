# Class SleepModule Implemented by Priscilia Lim Jyi Rou (112064)
# AI usage: see docs/ai_usage_log.md (comments marked "AI-assisted" show AI-drafted code)
import random
from datetime import datetime, timedelta, date
from functools import singledispatchmethod

from wellness_module import WellnessModule


class SleepModule(WellnessModule):
    """Module 2 - Rest & Reset. Inherits WellnessModule."""

    TARGET_HOURS = 8.0
    WIND_DOWN_ROUTINES = {   # FR-2.3: categorised 5-minute offline routines
        "Breathing": ["4-7-8 Breathing: inhale 4s, hold 7s, exhale 8s, repeat 4 times.",
                      "Box Breathing: inhale 4s, hold 4s, exhale 4s, hold 4s, for 5 minutes."],
        "Journaling": ["Brain-Dump Journaling: write down every thought still on your mind.",
                       "Gratitude Journal: write 3 good things from today."],
        "Stretching": ["Neck & Shoulder Release: slow neck rolls then shoulder shrugs.",
                       "Seated forward fold and child's pose, 30 seconds each."],
    }

    def __init__(self, user_id="student_01", db_path="vital_data.json"):
        super().__init__("Rest & Reset", user_id, db_path)
        self.__target_bedtime = "23:30"
        self.__screen_buffer_mins = 45
        self.__sleep_logs = []            # list of daily records
        self.__cumulative_sleep_debt = 0.0
        self.__load_saved_state()

    # ------------------------------------------------------------------
    # Getters (encapsulation)
    # ------------------------------------------------------------------
    @property
    def target_bedtime(self):
        return self.__target_bedtime

    @property
    def screen_buffer_mins(self):
        return self.__screen_buffer_mins

    @property
    def sleep_logs(self):
        return list(self.__sleep_logs)    # copy so callers cannot edit internals

    @property
    def cumulative_sleep_debt(self):
        return self.__cumulative_sleep_debt

    # ------------------------------------------------------------------
    # FR-2.1 Digital Curfew  (OVERLOAD #1: buffer_mins has a default)
    # ------------------------------------------------------------------
    def set_curfew(self, bedtime, buffer_mins=None):
        """set_curfew("23:30") or set_curfew("23:30", 45). Returns curfew start "HH:MM"."""
        try:
            t = datetime.strptime(bedtime, "%H:%M")
        except (ValueError, TypeError):
            raise ValueError("Bedtime must be in 24-hour HH:MM format, e.g. 23:30")
        if buffer_mins is None:
            buffer_mins = self.__screen_buffer_mins
        if not isinstance(buffer_mins, int) or not 0 <= buffer_mins <= 180:
            raise ValueError("Buffer must be a whole number between 0 and 180 minutes")
        self.__target_bedtime = bedtime
        self.__screen_buffer_mins = buffer_mins
        curfew = (t - timedelta(minutes=buffer_mins)).strftime("%H:%M")
        self.__sync()
        return curfew

    def get_curfew(self):
        t = datetime.strptime(self.__target_bedtime, "%H:%M")
        return (t - timedelta(minutes=self.__screen_buffer_mins)).strftime("%H:%M")

    # ------------------------------------------------------------------
    # FR-2.2 Log sleep  (OVERLOAD #2: dict  /  hours [, quality, screen_free])
    # ------------------------------------------------------------------
    @singledispatchmethod
    def log_sleep_session(self, data, *args, **kwargs):
        raise TypeError("log_sleep_session expects a dict or hours (int/float)")

    @log_sleep_session.register(dict)
    def _(self, data):
        return self.__add_record(data["hours_slept"], data["sleep_quality"],
                                 data.get("screen_free_compliant", False),
                                 data.get("date"))

    @log_sleep_session.register(float)
    @log_sleep_session.register(int)
    def _(self, hours, quality=3, screen_free=False):
        return self.__add_record(hours, quality, screen_free)

    def __add_record(self, hours, quality, screen_free, log_date=None):
        self.__validate(hours, quality)
        record = {"date": log_date or date.today().isoformat(),
                  "hours_slept": float(hours),
                  "sleep_quality": int(quality),
                  "screen_free_compliant": bool(screen_free)}
        self.__sleep_logs.append(record)
        self.__sync()
        return record

    @staticmethod
    def __validate(hours, quality):
        if not isinstance(hours, (int, float)) or not 0 <= hours <= 24:
            raise ValueError("Hours slept must be between 0 and 24")
        if not isinstance(quality, int) or not 1 <= quality <= 5:
            raise ValueError("Sleep quality must be a whole number from 1 to 5")

    # ------------------------------------------------------------------
    # Update / Delete (CRUD)
    # ------------------------------------------------------------------
    def update_sleep_record(self, index, hours=None, quality=None, screen_free=None):
        """Modify record number `index` (1-based). Only given fields change."""
        rec = self.__get_record(index)
        new_hours = rec["hours_slept"] if hours is None else hours
        new_quality = rec["sleep_quality"] if quality is None else quality
        self.__validate(new_hours, new_quality)
        rec["hours_slept"] = float(new_hours)
        rec["sleep_quality"] = int(new_quality)
        if screen_free is not None:
            rec["screen_free_compliant"] = bool(screen_free)
        self.__sync()
        return rec

    def delete_sleep_record(self, index):
        rec = self.__get_record(index)
        self.__sleep_logs.remove(rec)
        self.__sync()
        return rec

    def __get_record(self, index):
        if not isinstance(index, int) or not 1 <= index <= len(self.__sleep_logs):
            raise IndexError("No sleep record with that number")
        return self.__sleep_logs[index - 1]

    # ------------------------------------------------------------------
    # Sleep debt: Daily Debt = Target - Actual, summed over last 7 entries
    # (surplus sleep on a day counts as 0, it does not cancel earlier debt)
    # ------------------------------------------------------------------
    def calculate_sleep_debt(self):
        last7 = self.__sleep_logs[-7:]
        return round(sum(max(0.0, self.TARGET_HOURS - r["hours_slept"]) for r in last7), 2)

    # ------------------------------------------------------------------
    # OVERRIDE #1: 0-100 score from hours (60%) and quality (40%)
    # ------------------------------------------------------------------
    def calculate_score(self):
        if not self.__sleep_logs:
            self._daily_score = 0
            return 0
        latest = self.__sleep_logs[-1]
        hours_part = min(latest["hours_slept"] / self.TARGET_HOURS, 1.0) * 60
        quality_part = (latest["sleep_quality"] - 1) / 4 * 40
        self._daily_score = round(hours_part + quality_part)
        return self._daily_score

    # ------------------------------------------------------------------
    # FR-2.3 Wind-Down Coach  (OVERLOAD #3: optional category)
    # ------------------------------------------------------------------
    def generate_wind_down(self, category=None):
        if category is None:
            category = random.choice(list(self.WIND_DOWN_ROUTINES))
        if category not in self.WIND_DOWN_ROUTINES:
            raise ValueError("Category must be one of: " + ", ".join(self.WIND_DOWN_ROUTINES))
        return f"[{category}] (5 min, offline) {random.choice(self.WIND_DOWN_ROUTINES[category])}"

    # ------------------------------------------------------------------
    # FR-2.4 JSON output  (Modules 3 and 4 read sleep_quality / hours_slept)
    # ------------------------------------------------------------------
    def __sync(self):
        self.__cumulative_sleep_debt = self.calculate_sleep_debt()
        score = self.calculate_score()
        latest = self.__sleep_logs[-1] if self.__sleep_logs else None
        self.update_section("sleep", {
            "sleep_quality": latest["sleep_quality"] if latest else 0,
            "hours_slept": latest["hours_slept"] if latest else 0.0,
            "sleep_debt": self.__cumulative_sleep_debt,
            "sleep_score": score,
            "target_bedtime": self.__target_bedtime,
            "screen_buffer_mins": self.__screen_buffer_mins,
            "sleep_logs": self.__sleep_logs,
        })

    def __load_saved_state(self):
        saved = self.load_data()["sleep"]
        self.__target_bedtime = saved.get("target_bedtime", self.__target_bedtime)
        self.__screen_buffer_mins = saved.get("screen_buffer_mins", self.__screen_buffer_mins)
        self.__sleep_logs = saved.get("sleep_logs", [])
        self.__cumulative_sleep_debt = self.calculate_sleep_debt()
        self.calculate_score()

    # ------------------------------------------------------------------
    # OVERRIDE #2: console menu
    # ------------------------------------------------------------------
    def display_menu(self):
        actions = {"1": self.__ui_set_curfew, "2": self.__ui_log, "3": self.__ui_view,
                   "4": self.__ui_update, "5": self.__ui_delete, "6": self.__ui_wind_down}
        while True:
            print("\n=== REST & RESET (Sleep Module) ===")
            print("1. Set bedtime & digital curfew")
            print("2. Log sleep session")
            print("3. View sleep logs, debt & score")
            print("4. Modify a sleep log")
            print("5. Delete a sleep log")
            print("6. Wind-down coach")
            print("0. Back to dashboard")
            choice = input("Select: ").strip()
            if choice == "0":
                return
            action = actions.get(choice)
            if action is None:
                print("Invalid option.")
                continue
            try:
                action()
            except (ValueError, IndexError, TypeError) as err:
                print(f"Error: {err}")

    # ----- UI helpers -----
    def __ui_set_curfew(self):
        bedtime = input("Target bedtime (HH:MM, e.g. 23:30): ").strip()
        buf = input(f"Screen-free buffer in mins [{self.__screen_buffer_mins}]: ").strip()
        curfew = self.set_curfew(bedtime, int(buf)) if buf else self.set_curfew(bedtime)
        print(f"Curfew start: {curfew}. Put screens away from then until bedtime ({bedtime}).")

    def __ui_log(self):
        hours = float(input("Hours slept: "))
        quality = int(input("Sleep quality (1-5): "))
        screen = input("Screen-free before bed? (y/n): ").strip().lower() == "y"
        self.log_sleep_session(hours, quality, screen)
        print(f"Logged. Cumulative 7-day sleep debt: {self.__cumulative_sleep_debt} h")

    def __ui_view(self):
        if not self.__sleep_logs:
            print("No sleep logs yet.")
        for i, r in enumerate(self.__sleep_logs, 1):
            print(f"{i}. {r['date']} | {r['hours_slept']} h | quality {r['sleep_quality']} | "
                  f"screen-free: {'Yes' if r['screen_free_compliant'] else 'No'}")
        print(f"Bedtime {self.__target_bedtime}, curfew {self.get_curfew()}")
        print(f"7-day sleep debt: {self.__cumulative_sleep_debt} h | Sleep score: {self._daily_score}/100")

    def __ui_update(self):
        self.__ui_view()
        idx = int(input("Record number to modify: "))
        h = input("New hours (blank = keep): ").strip()
        q = input("New quality 1-5 (blank = keep): ").strip()
        self.update_sleep_record(idx, float(h) if h else None, int(q) if q else None)
        print("Record updated.")

    def __ui_delete(self):
        self.__ui_view()
        idx = int(input("Record number to delete: "))
        self.delete_sleep_record(idx)
        print(f"Deleted. 7-day sleep debt now {self.__cumulative_sleep_debt} h")

    def __ui_wind_down(self):
        cat = input("Category (Breathing/Journaling/Stretching, blank = random): ").strip().title()
        print(self.generate_wind_down(cat or None))
