"""
/**************************
- YouthVital – The Holistic Youth Health & Balanced Lifestyle Optimizer
- File          : connection_module.py
- Class(es)     : ConnectionModule
- Module        : Module 4 - Bond & Connect
- Implemented by: Nur Amirah Izzati Binti Amir Hamzah (102822)
- Tested by     : Nik Nur Erlin Binti Mohammad Farhan (105393)
- AI usage      : Gemini / ChatGPT — Full log: ai_usage_log.md
-                 Modified: Adapted to inherit from WellnessModule in wellness_module.py and use shared vital_data.json structure.
 **************************/
"""

from datetime import date, datetime
from wellness_module import WellnessModule


class ConnectionModule(WellnessModule):
    """Module 4: Bond & Connect - Social and emotional well-being."""

    MOOD_SCORES = {
        "Lonely": 35,
        "Exhausted": 40,
        "Normal": 70,
        "Socially Energized": 90,
    }

    def __init__(self, user_id="student_01", db_path="vital_data.json"):
        super().__init__("Bond & Connect", user_id, db_path)

        self.__current_mood = "Normal"
        self.__social_battery_level = 50
        self.__contacts_list = []
        self.__social_score = 0.0

        self.__load_saved_state()

    # ---------- Encapsulation: Getters ----------

    @property
    def current_mood(self):
        return self.__current_mood

    @property
    def social_battery_level(self):
        return self.__social_battery_level

    @property
    def contacts_list(self):
        return [contact.copy() for contact in self.__contacts_list]

    @property
    def social_score(self):
        return self.__social_score

    # ---------- Load saved data ----------

    def __load_saved_state(self):
        data = self.load_data()
        connection = data.get("connection", {})

        self.__current_mood = connection.get("mood", "Normal")
        self.__social_battery_level = connection.get(
            "social_battery_level", 50
        )
        self.__contacts_list = connection.get("contacts", [])
        self.__social_score = connection.get("social_score", 0.0)

        self.calculate_score()

    def __sync_to_json(self):
        self.update_section("connection", {
            "mood": self.__current_mood,
            "social_battery_level": self.__social_battery_level,
            "contacts": self.__contacts_list,
            "social_score": self.__social_score,
        })

    # ---------- FR-4.1: Mood and Social Battery Check-in ----------

    def check_in_mood(self, mood, battery_level):
        if mood not in self.MOOD_SCORES:
            raise ValueError(
                "Mood must be Lonely, Exhausted, Normal, "
                "or Socially Energized."
            )

        if (
            isinstance(battery_level, bool)
            or not isinstance(battery_level, int)
            or not 0 <= battery_level <= 100
        ):
            raise ValueError("Social battery must be between 0 and 100.")

        self.__current_mood = mood
        self.__social_battery_level = battery_level

        self.calculate_score()
        self.__sync_to_json()

        return self.__current_mood, self.__social_battery_level

    # ---------- FR-4.2: Friendship Connection Pinger ----------

    def manage_friend(self, person, interval_days=7):
        if not isinstance(person, str) or not person.strip():
            raise ValueError("Friend's name cannot be empty.")

        if (
            isinstance(interval_days, bool)
            or not isinstance(interval_days, int)
            or interval_days <= 0
        ):
            raise ValueError("Target interval must be a positive number.")

        person = person.strip()

        for contact in self.__contacts_list:
            if contact["name"].lower() == person.lower():
                contact["interval_days"] = interval_days
                self.__sync_to_json()
                return "Friend's target interval updated."

        self.__contacts_list.append({
            "name": person,
            "interval_days": interval_days,
            "last_contact": date.today().isoformat(),
        })

        self.__sync_to_json()
        return "Friend registered successfully."

    def record_contact(self, person):
        for contact in self.__contacts_list:
            if contact["name"].lower() == person.strip().lower():
                contact["last_contact"] = date.today().isoformat()
                self.__sync_to_json()
                return True

        return False

    def delete_friend(self, person):
        for idx, contact in enumerate(self.__contacts_list):
            if contact["name"].lower() == person.strip().lower():
                self.__contacts_list.pop(idx)
                self.__sync_to_json()
                return True

        return False

    def check_overdue_connections(self):
        overdue = []
        today = date.today()

        for contact in self.__contacts_list:
            last_contact = datetime.strptime(
                contact["last_contact"], "%Y-%m-%d"
            ).date()

            days_since_contact = (today - last_contact).days

            if days_since_contact >= contact["interval_days"]:
                overdue.append({
                    "name": contact["name"],
                    "days_since_contact": days_since_contact,
                    "target_interval": contact["interval_days"],
                })

        return overdue

    # ---------- FR-4.3: Low-pressure Event Planner ----------

    def plan_low_pressure_outing(self):
        if self.__social_battery_level <= 30:
            return [
                "Take a relaxing walk with one close friend.",
                "Have a quiet coffee or tea session.",
                "Spend time together at a peaceful park.",
            ]

        elif self.__social_battery_level <= 60:
            return [
                "Have a small picnic with two or three friends.",
                "Visit a library or bookstore together.",
                "Try a casual board game session.",
            ]

        else:
            return [
                "Organise a small group outing.",
                "Try a group sports or recreational activity.",
                "Plan a potluck or casual gathering.",
            ]

    def get_icebreakers(self):
        return [
            "What is one good thing that happened this week?",
            "What activity would you like to try together?",
            "What is something you are looking forward to?",
        ]

    # ---------- Polymorphism: Method Overriding ----------

    def calculate_score(self):
        mood_score = self.MOOD_SCORES.get(
            self.__current_mood, 70
        )

        self.__social_score = round(
            (mood_score + self.__social_battery_level) / 2,
            2
        )

        self._daily_score = self.__social_score
        return self._daily_score

    # ---------- User Interface ----------

    def display_menu(self):
        while True:
            print("\n=== BOND & CONNECT ===")
            print(f"Mood: {self.__current_mood}")
            print(f"Social Battery: {self.__social_battery_level}/100")
            print(f"Social Score: {self.calculate_score()}/100")

            print("\n1. Mood and Social Battery Check-in")
            print("2. Register / Update Friend")
            print("3. Record Contact with Friend")
            print("4. Check Overdue Connections")
            print("5. Plan a Low-pressure Outing")
            print("6. View Icebreakers")
            print("7. View Friends")
            print("8. Delete Friend")
            print("0. Return to Dashboard")

            choice = input("\nSelect option: ").strip()

            try:
                if choice == "1":
                    print("\nAvailable moods:")
                    for mood in self.MOOD_SCORES:
                        print("-", mood)

                    mood = input("Enter current mood: ").strip().title()
                    battery = int(input("Social battery (0-100): "))

                    self.check_in_mood(mood, battery)
                    print("Mood check-in saved successfully.")

                elif choice == "2":
                    name = input("Friend's name: ").strip()
                    interval = int(
                        input("Target contact interval (days): ")
                    )
                    print(self.manage_friend(name, interval))

                elif choice == "3":
                    name = input("Friend's name: ").strip()

                    if self.record_contact(name):
                        print("Contact date updated successfully.")
                    else:
                        print("Friend not found.")

                elif choice == "4":
                    overdue = self.check_overdue_connections()

                    if not overdue:
                        print("No overdue connections!")

                    for friend in overdue:
                        print(
                            f"{friend['name']} - "
                            f"{friend['days_since_contact']} days "
                            f"since last contact."
                        )

                elif choice == "5":
                    print("\nSuggested activities:")
                    for activity in self.plan_low_pressure_outing():
                        print("-", activity)

                elif choice == "6":
                    print("\nConversation starters:")
                    for question in self.get_icebreakers():
                        print("-", question)

                elif choice == "7":
                    if not self.__contacts_list:
                        print("No friends registered yet.")

                    for contact in self.__contacts_list:
                        print(
                            f"{contact['name']} | "
                            f"Every {contact['interval_days']} days | "
                            f"Last contact: {contact['last_contact']}"
                        )

                elif choice == "8":
                    name = input("Friend's name to delete: ").strip()

                    if self.delete_friend(name):
                        print("Friend deleted successfully.")
                    else:
                        print("Friend not found.")

                elif choice == "0":
                    break

                else:
                    print("Invalid option. Please select 0-8.")

            except (ValueError, TypeError) as error:
                print("Error:", error)
