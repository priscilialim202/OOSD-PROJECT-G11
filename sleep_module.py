# *************************************************************************
# Class SleepModule
# Implemented by Priscilia Lim Jyi Rou (112064)
# Tested by Muhammad Izzad Firdauz Wan Azhal Bin Abdullah (111129)
# Module 2: Rest & Reset (The Sleep Module)
# Project: YouthVital - The Holistic Youth Health & Balanced Lifestyle Optimizer
# Course: TMN2223 Object Oriented Software Development

# AI usage:
#   Tool: Antigravity
#   Full log: ai_usage_log.md
# *************************************************************************

from datetime import date as dt_date, datetime, time as dt_time, timedelta
from functools import singledispatchmethod
import random
from typing import Any, Optional, Union

from wellness_module import WellnessModule


class SleepModule(WellnessModule):
    """
    Module 2: Rest & Reset (SleepModule).
    Inherits from WellnessModule and manages digital curfew tracking,
    7-day sleep debt & quality scoring, 5-minute offline wind-down routines,
    and shared vital_data.json persistence.
    """

    DEFAULT_WIND_DOWN_ROUTINES = {
        "Breathing": [
            {
                "name": "4-7-8 Box Breathing",
                "instructions": (
                    "Inhale through your nose for 4 seconds, hold for 7 seconds, "
                    "and exhale slowly through your mouth for 8 seconds. Repeat for 5 minutes."
                ),
            },
            {
                "name": "Cyclic Physiological Sigh",
                "instructions": (
                    "Take two quick inhales through the nose followed by one long, "
                    "slow exhale through the mouth. Continue calmly for 5 minutes."
                ),
            },
        ],
        "Journaling": [
            {
                "name": "Brain-Dump Journaling",
                "instructions": (
                    "Write down every lingering thought, worry, or task on paper "
                    "so your mind can let go before sleep. Spend 5 minutes offline."
                ),
            },
            {
                "name": "Three Gratitude Anchors",
                "instructions": (
                    "List 3 small wins or calm moments from today on paper "
                    "to shift away from late-night scrolling for 5 minutes."
                ),
            },
        ],
        "Stretching": [
            {
                "name": "Neck & Shoulder Release",
                "instructions": (
                    "Roll shoulders slowly backward 10 times, gently tilt ear to shoulder "
                    "for 30 seconds each side, and breathe deeply for 5 minutes."
                ),
            },
            {
                "name": "Progressive Muscle Relaxation",
                "instructions": (
                    "Tense each muscle group from toes to shoulders for 5 seconds, "
                    "then release completely for 10 seconds over 5 minutes."
                ),
            },
        ],
    }

    def __init__(
        self,
        target_bedtime: Union[str, dt_time] = "23:30",
        screen_buffer_mins: int = 45,
        target_hours: float = 8.0,
        data_file: str = "vital_data.json",
    ) -> None:
        super().__init__(module_name="Rest & Reset (SleepModule)", data_file=data_file)
        self.__target_bedtime: str = self._parse_time(target_bedtime).strftime("%H:%M")
        self.__screen_buffer_mins: int = self._validate_buffer(screen_buffer_mins)
        self.__target_hours: float = self._validate_positive_hours(target_hours, "Target hours")
        self.__sleep_logs: list[dict[str, Any]] = []
        self.__cumulative_sleep_debt: float = 0.0
        self.__screen_free_compliant: Optional[bool] = None
        self.__curfew_time: str = self._compute_curfew_str(
            self.__target_bedtime, self.__screen_buffer_mins
        )
        self.__wind_down_routines: dict[str, list[dict[str, str]]] = {
            category: list(items)
            for category, items in self.DEFAULT_WIND_DOWN_ROUTINES.items()
        }
        self._load_from_json()

    # --- Polymorphism (Overloading via @singledispatchmethod) ---
    @singledispatchmethod
    def _parse_time(self, value: Any) -> dt_time:
        """Parse a bedtime/wake-time input from either str ('HH:MM') or datetime.time."""
        raise TypeError(f"Unsupported time type: {type(value).__name__}. Use 'HH:MM' or datetime.time.")

    @_parse_time.register
    def _(self, value: str) -> dt_time:
        cleaned = value.strip()
        try:
            return datetime.strptime(cleaned, "%H:%M").time()
        except ValueError as exc:
            raise ValueError(f"Invalid time format '{value}'. Expected 'HH:MM' (24-hour).") from exc

    @_parse_time.register
    def _(self, value: dt_time) -> dt_time:
        return value.replace(second=0, microsecond=0)

    # --- Validation & Internal Helpers ---
    @staticmethod
    def _validate_buffer(minutes: int) -> int:
        if not isinstance(minutes, int) or isinstance(minutes, bool) or minutes < 0 or minutes > 360:
            raise ValueError("Screen buffer minutes must be an integer between 0 and 360.")
        return minutes

    @staticmethod
    def _validate_positive_hours(hours: float, label: str = "Hours") -> float:
        if isinstance(hours, bool) or not isinstance(hours, (int, float)):
            raise ValueError(f"{label} must be a numeric value.")
        value = float(hours)
        if value <= 0 or value > 24:
            raise ValueError(f"{label} must be greater than 0 and at most 24.")
        return round(value, 2)

    @staticmethod
    def _validate_quality(quality: int) -> int:
        if isinstance(quality, bool) or not isinstance(quality, int) or quality < 1 or quality > 5:
            raise ValueError("Sleep quality must be an integer between 1 and 5.")
        return quality

    def _compute_curfew_str(self, target_bedtime_str: str, buffer_mins: int) -> str:
        parsed_time = self._parse_time(target_bedtime_str)
        base_dt = datetime.combine(dt_date.today(), parsed_time)
        curfew_dt = base_dt - timedelta(minutes=buffer_mins)
        return curfew_dt.strftime("%H:%M")

    def _recalculate_cumulative_debt(self) -> float:
        """Sum daily sleep debt across the most recent 7 logged entries."""
        recent_logs = self.__sleep_logs[-7:]
        total_debt = sum(float(entry.get("daily_debt", 0.0)) for entry in recent_logs)
        self.__cumulative_sleep_debt = round(total_debt, 2)
        return self.__cumulative_sleep_debt

    def _load_from_json(self) -> None:
        """Restore saved sleep state from vital_data.json if present."""
        data = self.load_vital_data()
        sleep_section = data.get("sleep")
        if not isinstance(sleep_section, dict):
            return

        if "target_bedtime" in sleep_section:
            try:
                self.__target_bedtime = self._parse_time(sleep_section["target_bedtime"]).strftime("%H:%M")
            except (TypeError, ValueError):
                pass
        if "screen_buffer_mins" in sleep_section:
            try:
                self.__screen_buffer_mins = self._validate_buffer(int(sleep_section["screen_buffer_mins"]))
            except (TypeError, ValueError):
                pass
        if "target_hours" in sleep_section:
            try:
                self.__target_hours = self._validate_positive_hours(
                    float(sleep_section["target_hours"]), "Target hours"
                )
            except (TypeError, ValueError):
                pass

        self.__curfew_time = self._compute_curfew_str(
            self.__target_bedtime, self.__screen_buffer_mins
        )
        if isinstance(sleep_section.get("screen_free_compliant"), bool):
            self.__screen_free_compliant = sleep_section["screen_free_compliant"]

        logs = sleep_section.get("sleep_logs")
        if isinstance(logs, list):
            self.__sleep_logs = [dict(item) for item in logs if isinstance(item, dict)]

        self._recalculate_cumulative_debt()
        self.calculate_score()

    def _sync_to_json(self) -> None:
        """Write sleep state, sleep_quality, and hours_slept to vital_data.json (FR-2.4)."""
        data = self.load_vital_data()
        latest_log = self.__sleep_logs[-1] if self.__sleep_logs else None

        latest_quality = latest_log["sleep_quality"] if latest_log else None
        latest_hours = latest_log["hours_slept"] if latest_log else None
        current_score = self.get_score()

        # Top-level collaborative keys for Modules 3 & 4 and Dashboard integration
        data["sleep_quality"] = latest_quality
        data["hours_slept"] = latest_hours
        data["sleep_score"] = current_score

        data["sleep"] = {
            "target_bedtime": self.__target_bedtime,
            "screen_buffer_mins": self.__screen_buffer_mins,
            "curfew_start": self.__curfew_time,
            "screen_free_compliant": self.__screen_free_compliant,
            "target_hours": self.__target_hours,
            "cumulative_sleep_debt": self.__cumulative_sleep_debt,
            "sleep_score": current_score,
            "sleep_quality": latest_quality,
            "hours_slept": latest_hours,
            "sleep_logs": list(self.__sleep_logs),
        }
        self.save_vital_data(data)

    # --- Encapsulation: Public Getters & Setters ---
    def get_target_bedtime(self) -> str:
        return self.__target_bedtime

    def get_screen_buffer_mins(self) -> int:
        return self.__screen_buffer_mins

    def get_curfew_time(self) -> str:
        return self.__curfew_time

    def is_screen_free_compliant(self) -> Optional[bool]:
        return self.__screen_free_compliant

    def get_target_hours(self) -> float:
        return self.__target_hours

    def set_target_hours(self, target_hours: float) -> None:
        self.__target_hours = self._validate_positive_hours(target_hours, "Target hours")
        self._sync_to_json()

    def get_sleep_logs(self) -> list[dict[str, Any]]:
        """Return a copy of sleep log records to preserve encapsulation."""
        return [dict(entry) for entry in self.__sleep_logs]

    def get_cumulative_sleep_debt(self) -> float:
        return self.__cumulative_sleep_debt

    # --- Core Module Methods ---
    def set_curfew(
        self,
        target_bedtime: Union[str, dt_time],
        screen_buffer_mins: int = 45,
        screen_free_compliant: Optional[bool] = None,
    ) -> dict[str, Any]:
        """
        FR-2.1 (Digital Curfew):
        Accepts target bedtime (str 'HH:MM' or datetime.time) and buffer minutes
        (overloaded via flexible parameters & time dispatch), calculates curfew
        start time, and records optional screen_free_compliant check-in.
        """
        parsed_time = self._parse_time(target_bedtime)
        validated_buffer = self._validate_buffer(screen_buffer_mins)

        self.__target_bedtime = parsed_time.strftime("%H:%M")
        self.__screen_buffer_mins = validated_buffer
        self.__curfew_time = self._compute_curfew_str(
            self.__target_bedtime, self.__screen_buffer_mins
        )
        if screen_free_compliant is not None:
            if not isinstance(screen_free_compliant, bool):
                raise ValueError("screen_free_compliant must be a boolean.")
            self.__screen_free_compliant = screen_free_compliant

        self._sync_to_json()
        return {
            "target_bedtime": self.__target_bedtime,
            "screen_buffer_mins": self.__screen_buffer_mins,
            "curfew_start": self.__curfew_time,
            "screen_free_compliant": self.__screen_free_compliant,
        }

    def log_sleep_session(
        self,
        hours_slept: Optional[float] = None,
        sleep_quality: int = 3,
        target_hours: Optional[float] = None,
        screen_free_compliant: bool = True,
        bedtime: Optional[Union[str, dt_time]] = None,
        wake_time: Optional[Union[str, dt_time]] = None,
        date: Optional[str] = None,
    ) -> dict[str, Any]:
        """
        FR-2.2 & FR-2.4 (Sleep Debt, Quality & JSON Output):
        Overloaded signature supporting either direct hours_slept OR bedtime + wake_time.
        Computes Daily Debt = max(0, Target Hours - Actual Hours Slept), updates 7-day
        cumulative sleep debt, recalculates 0-100 score, and saves to vital_data.json.
        """
        if hours_slept is None:
            if bedtime is None or wake_time is None:
                raise ValueError("Provide either hours_slept or both bedtime and wake_time.")
            bed_t = self._parse_time(bedtime)
            wake_t = self._parse_time(wake_time)
            bed_dt = datetime.combine(dt_date.today(), bed_t)
            wake_dt = datetime.combine(dt_date.today(), wake_t)
            if wake_dt <= bed_dt:
                wake_dt += timedelta(days=1)
            computed_hours = (wake_dt - bed_dt).total_seconds() / 3600.0
            actual_hours = self._validate_positive_hours(computed_hours, "Hours slept")
        else:
            actual_hours = self._validate_positive_hours(hours_slept, "Hours slept")

        validated_quality = self._validate_quality(sleep_quality)
        effective_target = (
            self._validate_positive_hours(target_hours, "Target hours")
            if target_hours is not None
            else self.__target_hours
        )
        if not isinstance(screen_free_compliant, bool):
            raise ValueError("screen_free_compliant must be a boolean.")

        daily_debt = round(max(0.0, effective_target - actual_hours), 2)
        entry_date = date.strip() if isinstance(date, str) and date.strip() else dt_date.today().isoformat()

        record = {
            "date": entry_date,
            "hours_slept": actual_hours,
            "target_hours": effective_target,
            "sleep_quality": validated_quality,
            "daily_debt": daily_debt,
            "screen_free_compliant": screen_free_compliant,
        }
        self.__sleep_logs.append(record)
        self.__screen_free_compliant = screen_free_compliant
        self._recalculate_cumulative_debt()
        self.calculate_score()
        self._sync_to_json()
        return dict(record)

    def calculate_score(
        self,
        sleep_quality: Optional[int] = None,
        hours_slept: Optional[float] = None,
        target_hours: Optional[float] = None,
    ) -> float:
        """
        Overrides WellnessModule.calculate_score() and supports optional parameters.
        Converts sleep quality (1-5) and hours slept into a 0-100 dashboard score:
          Score = (sleep_quality / 5) * 50 + min(1.0, hours_slept / target_hours) * 50
        """
        if sleep_quality is None and hours_slept is None:
            if not self.__sleep_logs:
                self._set_score(0.0)
                return 0.0
            latest = self.__sleep_logs[-1]
            quality_val = int(latest["sleep_quality"])
            hours_val = float(latest["hours_slept"])
            target_val = float(latest.get("target_hours", self.__target_hours))
        else:
            if sleep_quality is None or hours_slept is None:
                raise ValueError("Both sleep_quality and hours_slept must be provided together.")
            quality_val = self._validate_quality(sleep_quality)
            hours_val = self._validate_positive_hours(hours_slept, "Hours slept")
            target_val = (
                self._validate_positive_hours(target_hours, "Target hours")
                if target_hours is not None
                else self.__target_hours
            )

        quality_component = (quality_val / 5.0) * 50.0
        duration_component = min(1.0, hours_val / target_val) * 50.0
        score = round(quality_component + duration_component, 2)
        self._set_score(score)
        return self.get_score()

    def generate_wind_down(self, category: Optional[str] = None) -> dict[str, Any]:
        """
        FR-2.3 (Wind-Down Coach):
        Overloaded signature: randomly picks a 5-minute offline routine across all
        categories when category is None, or from the requested category when specified.
        """
        if category is None:
            chosen_category = random.choice(list(self.__wind_down_routines.keys()))
        else:
            matched = next(
                (key for key in self.__wind_down_routines if key.lower() == category.strip().lower()),
                None,
            )
            if matched is None:
                valid = ", ".join(self.__wind_down_routines.keys())
                raise ValueError(f"Unknown wind-down category '{category}'. Choose from: {valid}.")
            chosen_category = matched

        selected = random.choice(self.__wind_down_routines[chosen_category])
        return {
            "category": chosen_category,
            "routine": selected["name"],
            "duration_mins": 5,
            "instructions": selected["instructions"],
            "prompt": f"[5-Min {chosen_category}] {selected['name']}: {selected['instructions']}",
        }

    def update_sleep_record(
        self,
        record_index: int,
        action: str = "modify",
        hours_slept: Optional[float] = None,
        sleep_quality: Optional[int] = None,
        target_hours: Optional[float] = None,
        screen_free_compliant: Optional[bool] = None,
    ) -> Optional[dict[str, Any]]:
        """
        Supports core modify and delete operations on __sleep_logs by 0-based index.
        Recalculates daily debt, 7-day cumulative sleep debt, dashboard score, and
        syncs updated data to vital_data.json.
        """
        if not isinstance(record_index, int) or isinstance(record_index, bool):
            raise ValueError("Record index must be an integer.")
        if record_index < 0 or record_index >= len(self.__sleep_logs):
            raise IndexError(f"Sleep record index {record_index} out of range.")

        normalized_action = action.strip().lower()
        if normalized_action == "delete":
            removed = self.__sleep_logs.pop(record_index)
            self._recalculate_cumulative_debt()
            self.calculate_score()
            self._sync_to_json()
            return dict(removed)

        if normalized_action != "modify":
            raise ValueError("Action must be 'modify' or 'delete'.")

        record = self.__sleep_logs[record_index]
        if hours_slept is not None:
            record["hours_slept"] = self._validate_positive_hours(hours_slept, "Hours slept")
        if sleep_quality is not None:
            record["sleep_quality"] = self._validate_quality(sleep_quality)
        if target_hours is not None:
            record["target_hours"] = self._validate_positive_hours(target_hours, "Target hours")
        if screen_free_compliant is not None:
            if not isinstance(screen_free_compliant, bool):
                raise ValueError("screen_free_compliant must be a boolean.")
            record["screen_free_compliant"] = screen_free_compliant

        record["daily_debt"] = round(
            max(0.0, float(record["target_hours"]) - float(record["hours_slept"])), 2
        )
        self._recalculate_cumulative_debt()
        self.calculate_score()
        self._sync_to_json()
        return dict(record)

    def delete_sleep_record(self, record_index: int) -> dict[str, Any]:
        """Convenience method to delete an erroneous sleep log entry by 0-based index."""
        deleted = self.update_sleep_record(record_index, action="delete")
        assert deleted is not None
        return deleted

    # --- Polymorphism (Overriding Base Abstract Methods) ---
    def get_summary(self) -> str:
        """Overrides WellnessModule.get_summary() with SleepModule metrics."""
        compliance_text = (
            "Compliant"
            if self.__screen_free_compliant is True
            else "Non-Compliant"
            if self.__screen_free_compliant is False
            else "Not Checked In"
        )
        latest = self.__sleep_logs[-1] if self.__sleep_logs else None
        latest_text = (
            f"{latest['hours_slept']} hrs (Quality {latest['sleep_quality']}/5, Date {latest['date']})"
            if latest
            else "No sleep logs yet"
        )
        return (
            f"--- {self.get_module_name()} ---\n"
            f"Target Bedtime       : {self.__target_bedtime} (Buffer: {self.__screen_buffer_mins} mins)\n"
            f"Digital Curfew Start : {self.__curfew_time} | Check-In: {compliance_text}\n"
            f"Latest Sleep Entry   : {latest_text}\n"
            f"7-Day Sleep Debt     : {self.__cumulative_sleep_debt} hrs\n"
            f"Sleep Score (0-100)  : {self.get_score()}"
        )

    def display_menu(self) -> None:
        """Overrides WellnessModule.display_menu() with modular CLI UI for SleepModule."""
        while True:
            print("\n========================================")
            print("  MODULE 2: REST & RESET (SLEEP MODULE)")
            print("========================================")
            print("1. Set Digital Curfew (set_curfew)")
            print("2. Log Sleep Session (log_sleep_session)")
            print("3. Wind-Down Coach (generate_wind_down)")
            print("4. Update / Delete Sleep Record (update_sleep_record)")
            print("5. View Sleep Logs & 7-Day Debt")
            print("6. View Sleep Summary & Score (calculate_score)")
            print("0. Return to Main Dashboard")

            choice = input("Enter command [0-6]: ").strip()
            try:
                if choice == "1":
                    bedtime = input("Target bedtime (HH:MM, e.g. 23:30): ").strip()
                    buffer_raw = input("Screen-free buffer minutes [default 45]: ").strip()
                    buffer_mins = int(buffer_raw) if buffer_raw else 45
                    checkin = input("Screen-free compliant before curfew? (y/n/skip): ").strip().lower()
                    compliant = True if checkin == "y" else False if checkin == "n" else None
                    result = self.set_curfew(bedtime, buffer_mins, compliant)
                    print(
                        f"\n[Curfew Saved] Target: {result['target_bedtime']} | "
                        f"Curfew Starts: {result['curfew_start']} | "
                        f"Compliant: {result['screen_free_compliant']}"
                    )

                elif choice == "2":
                    mode = input("Log by (1) Hours slept or (2) Bedtime & Wake-up time? [1/2]: ").strip()
                    quality = int(input("Sleep quality (1-5): ").strip())
                    target_raw = input(f"Target sleep hours [default {self.__target_hours}]: ").strip()
                    target_hrs = float(target_raw) if target_raw else self.__target_hours
                    compliant_raw = input("Screen-free compliant last night? (y/n) [default y]: ").strip().lower()
                    compliant = compliant_raw != "n"

                    if mode == "2":
                        bed = input("Actual bedtime (HH:MM): ").strip()
                        wake = input("Wake-up time (HH:MM): ").strip()
                        entry = self.log_sleep_session(
                            sleep_quality=quality,
                            target_hours=target_hrs,
                            screen_free_compliant=compliant,
                            bedtime=bed,
                            wake_time=wake,
                        )
                    else:
                        hours = float(input("Hours slept (e.g. 7.5): ").strip())
                        entry = self.log_sleep_session(
                            hours_slept=hours,
                            sleep_quality=quality,
                            target_hours=target_hrs,
                            screen_free_compliant=compliant,
                        )
                    print(
                        f"\n[Logged] {entry['hours_slept']} hrs | Quality: {entry['sleep_quality']}/5 | "
                        f"Daily Debt: {entry['daily_debt']} hrs | 7-Day Debt: {self.__cumulative_sleep_debt} hrs | "
                        f"Score: {self.get_score()}/100"
                    )

                elif choice == "3":
                    cat = input("Category (Breathing/Journaling/Stretching or Enter for random): ").strip()
                    routine = self.generate_wind_down(cat if cat else None)
                    print(f"\n[Wind-Down Coach]\n{routine['prompt']}")

                elif choice == "4":
                    if not self.__sleep_logs:
                        print("\nNo sleep records found.")
                        continue
                    self._print_logs()
                    idx = int(input("Enter record number to edit/delete: ").strip()) - 1
                    action = input("Action ('modify' or 'delete'): ").strip().lower()
                    if action == "delete":
                        removed = self.delete_sleep_record(idx)
                        print(
                            f"\n[Deleted] Removed record ({removed['date']}, {removed['hours_slept']} hrs). "
                            f"New 7-Day Debt: {self.__cumulative_sleep_debt} hrs | Score: {self.get_score()}/100"
                        )
                    elif action == "modify":
                        hrs_raw = input("New hours slept (Enter to keep): ").strip()
                        qual_raw = input("New sleep quality 1-5 (Enter to keep): ").strip()
                        updated = self.update_sleep_record(
                            idx,
                            action="modify",
                            hours_slept=float(hrs_raw) if hrs_raw else None,
                            sleep_quality=int(qual_raw) if qual_raw else None,
                        )
                        print(
                            f"\n[Updated] {updated['hours_slept']} hrs | Quality: {updated['sleep_quality']}/5 | "
                            f"7-Day Debt: {self.__cumulative_sleep_debt} hrs | Score: {self.get_score()}/100"
                        )
                    else:
                        print("\nInvalid action. Enter 'modify' or 'delete'.")

                elif choice == "5":
                    self._print_logs()
                    print(f"7-Day Cumulative Sleep Debt: {self.__cumulative_sleep_debt} hrs")

                elif choice == "6":
                    self.calculate_score()
                    print(f"\n{self.get_summary()}")

                elif choice == "0":
                    break

                else:
                    print("\nInvalid command. Please choose 0-6.")
            except (ValueError, IndexError, TypeError) as err:
                print(f"\n[Error] {err}")

    def _print_logs(self) -> None:
        print("\n--- Sleep Logs ---")
        if not self.__sleep_logs:
            print("(No entries recorded)")
            return
        for i, entry in enumerate(self.__sleep_logs, start=1):
            print(
                f"{i}. Date: {entry['date']} | Slept: {entry['hours_slept']}h / {entry['target_hours']}h | "
                f"Quality: {entry['sleep_quality']}/5 | Debt: {entry['daily_debt']}h | "
                f"Screen-Free: {entry['screen_free_compliant']}"
            )
