
"""
- YouthVital – The Holistic Youth Health & Balanced Lifestyle Optimizer
- File          : movement_module.py
- Class(es)     : MovementModule
- Module        : Module 3 - Rise & Active
- Implemented by: Nik Nur Erlin Binti Mohammad Farhan (<105393>)
- Tested by     : <Tester Name> (<Matric Number>)
- AI usage      : ChatGPT
-                 Modified: Adapted to inherit from WellnessModuleAbstract in wellness_module.py and use the shared vital_data.json structure for data structure.
"""

from wellness_module import WellnessModule


class MovementModule(WellnessModule):
    """Rise & Active - Movement Module."""

    def __init__(self, user_id="student_01", db_path="vital_data.json"):

        super().__init__(
            module_name="Rise & Active",
            user_id=user_id,
            db_path=db_path
        )

        self.__daily_steps = 0
        self.__active_minutes = 0
        self.__break_compliance = 0.0
        self.__vitality_points = 0
        self.__movement_goal = 8000
        self.__break_count = 0

        # Restore existing movement data
        data = self.load_data()
        movement_data = data.get("movement", {})

        self.__daily_steps = int(
            movement_data.get("daily_steps", 0)
        )

        self.__active_minutes = int(
            movement_data.get("active_minutes", 0)
        )

        self.__break_compliance = float(
            movement_data.get("break_compliance", 0.0)
        )

        self.__vitality_points = int(
            movement_data.get("vitality_points", 0)
        )

        self._daily_score = float(
            movement_data.get("movement_score", 0.0)
        )

    def generate_break(self, duration=3):
        """FR-3.1: Generate short movement breaks."""

        activities = {
            3: [
                "Neck and shoulder stretches",
                "Standing desk stretches",
                "Marching in place"
            ],
            5: [
                "Desk push-ups",
                "Full body stretching",
                "Walking around the block"
            ]
        }

        if duration not in activities:
            return "Please choose 3 or 5 minutes."

        print("\n=== MOVEMENT BREAK ===")
        print("Duration:", duration, "minutes")
        print("Suggested Activities:")

        for index, activity in enumerate(activities[duration], 1):
            print(str(index) + ".", activity)

        self.__break_count += 1

        return "Movement break generated successfully."

    def recommend_workout(self):
        """FR-3.2: Recommend workouts based on sleep and food quality."""

        data = self.load_data()

        sleep_data = data.get("sleep", {})
        food_data = data.get("food", {})

        sleep_quality = int(
            sleep_data.get("sleep_quality", 3)
        )

        food_score = float(
            food_data.get("nourishment_score", 50)
        )

        print("\n=== ENERGY-ADAPTIVE WORKOUT ===")
        print("Sleep Quality:", sleep_quality, "/ 5")
        print("Nourishment Score:", food_score, "/ 100")

        if sleep_quality <= 2 and food_score < 50:
            recommendation = "Rest and gentle stretching"
            reason = "Both sleep and nutrition quality are low."

        elif sleep_quality <= 2:
            recommendation = "Light walking and gentle stretching"
            reason = "Low sleep quality. Avoid intense workouts."

        elif food_score < 50:
            recommendation = "Gentle movement and short walking"
            reason = "Low nourishment score. Choose light activity."

        else:
            recommendation = "Moderate walking or light bodyweight exercise"
            reason = (
                "Sleep and nutrition conditions support moderate activity."
            )

        print("\nRecommended Workout:", recommendation)
        print("Reason:", reason)

        return recommendation

    def record_movement(
        self,
        daily_steps,
        active_minutes,
        completed_breaks,
        planned_breaks
    ):
        """FR-3.3: Record movement and award Vitality Points."""

        # Validate movement information
        if daily_steps < 0 or active_minutes < 0:
            raise ValueError(
                "Steps and active minutes cannot be negative."
            )

        if planned_breaks <= 0:
            raise ValueError(
                "Planned breaks must be greater than zero."
            )

        if completed_breaks < 0 or completed_breaks > planned_breaks:
            raise ValueError("Invalid completed break count.")

        # Store daily movement information
        self.__daily_steps = daily_steps
        self.__active_minutes = active_minutes

        # Calculate break compliance
        self.__break_compliance = (
            completed_breaks / planned_breaks
        ) * 100

        # Calculate Vitality Points
        points = 0

        if daily_steps >= self.__movement_goal:
            points += 10

        if active_minutes >= 30:
            points += 10

        if self.__break_compliance >= 80:
            points += 10

        self.__vitality_points = points

        self.calculate_score()

        # Save movement information
        self._sync_to_json()

        print("\n=== DAILY MOVEMENT PROGRESS ===")
        print("Daily Steps:", self.__daily_steps)
        print("Active Minutes:", self.__active_minutes)
        print(
            "Break Compliance:",
            round(self.__break_compliance, 2), "%"
        )
        print("Vitality Points:", self.__vitality_points)

        return self.__vitality_points

    def _sync_to_json(self):
        """FR-3.4: Save movement data to shared JSON."""

        # Update only the movement section
        self.update_section("movement", {
            "daily_steps": self.__daily_steps,
            "active_minutes": self.__active_minutes,
            "break_compliance": round(
                self.__break_compliance, 2
            ),
            "vitality_points": self.__vitality_points,
            "movement_score": self._daily_score
        })

        print("Movement data saved successfully.")

    def calculate_score(self):
        """Calculate normalized Movement Score (0-100)."""

        step_score = min(
            100,
            (self.__daily_steps / self.__movement_goal) * 100
        )

        active_score = min(
            100,
            (self.__active_minutes / 30) * 100
        )

        break_score = self.__break_compliance

        self._daily_score = (
            step_score + active_score + break_score
        ) / 3

        return self._daily_score

    def display_menu(self):
        """Display interactive Movement Module menu."""

        while True:

            print("\n=== RISE & ACTIVE ===")
            print("1. Generate Movement Break")
            print("2. Recommend Workout")
            print("3. Record Daily Movement")
            print("4. View Movement Score")
            print("0. Return to Main Dashboard")

            choice = input("Select option: ").strip()

            try:

                if choice == "1":

                    duration = int(
                        input("Enter duration (3 or 5): ")
                    )

                    print(self.generate_break(duration))

                elif choice == "2":

                    self.recommend_workout()

                elif choice == "3":

                    steps = int(input("Enter daily steps: "))
                    minutes = int(input("Enter active minutes: "))
                    completed = int(input("Completed breaks: "))
                    planned = int(input("Planned breaks: "))

                    self.record_movement(
                        steps,
                        minutes,
                        completed,
                        planned
                    )

                elif choice == "4":

                    print(
                        "Movement Score:",
                        round(self.calculate_score(), 2),
                        "/100"
                    )

                elif choice == "0":

                    print("Returning to Main Dashboard...")
                    break

                else:

                    print("Invalid option. Please choose 0-4.")

            except ValueError as e:

                print("Input Error:", e)

