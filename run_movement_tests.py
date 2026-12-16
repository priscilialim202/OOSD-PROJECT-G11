
"""
YouthVital - Movement Module Testing
TC-M01 to TC-M08
Temporary testing script
"""

import json
from pathlib import Path
from movement_module import MovementModule

TEST_DATA = Path(__file__).parent / "movement_test_data.json"


def create_test_data(food_score=0, sleep_quality=0):
    data = {
        "user_id": "student_01",
        "date": "2026-12-16",
        "food": {
            "nourishment_score": food_score,
            "water_ml": 1500,
            "high_sugar_alert": False
        },
        "sleep": {
            "sleep_quality": sleep_quality,
            "hours_slept": 7.0,
            "sleep_debt": 0.0,
            "sleep_score": 75
        },
        "movement": {
            "active_minutes": 0,
            "vitality_points": 0,
            "movement_score": 0,
            "daily_steps": 0,
            "break_compliance": 0
        },
        "connection": {
            "social_score": 0,
            "mood": "Normal"
        }
    }

    with open(TEST_DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def new_module(food_score=0, sleep_quality=0):
    create_test_data(food_score, sleep_quality)
    return MovementModule(db_path=str(TEST_DATA))


def check(condition, message):
    if condition:
        print("PASS:", message)
    else:
        print("FAIL:", message)


try:

    # TC-M01: 3-Minute Movement Break
    print("\n========== TC-M01 ==========")
    m = new_module()
    result = m.generate_break(3)
    check(result == "Movement break generated successfully.",
          "3-minute movement break")

    # TC-M02: 5-Minute Movement Break
    print("\n========== TC-M02 ==========")
    m = new_module()
    result = m.generate_break(5)
    check(result == "Movement break generated successfully.",
          "5-minute movement break")

    # TC-M03: Invalid Duration
    print("\n========== TC-M03 ==========")
    m = new_module()
    result = m.generate_break(10)
    check(result == "Please choose 3 or 5 minutes.",
          "Invalid duration rejected")

    # TC-M04: Workout Recommendation
    print("\n========== TC-M04 ==========")
    m = new_module(food_score=86.25, sleep_quality=3)
    result = m.recommend_workout()
    check(result == "Moderate walking or light bodyweight exercise",
          "Energy-adaptive workout recommendation")

    # TC-M05: Daily Movement
    print("\n========== TC-M05 ==========")
    m = new_module()
    points = m.record_movement(8500, 35, 4, 5)
    check(points == 30, "30 Vitality Points awarded")
    check(round(m.calculate_score(), 2) == 93.33,
          "Movement Score is 93.33")

    # TC-M06: Negative Steps
    print("\n========== TC-M06 ==========")
    m = new_module()
    try:
        m.record_movement(-100, 30, 4, 5)
        check(False, "Negative steps rejected")
    except ValueError as e:
        check(str(e) == "Steps and active minutes cannot be negative.",
              "Negative steps rejected")

    # TC-M07: Completed Breaks > Planned Breaks
    print("\n========== TC-M07 ==========")
    m = new_module()
    try:
        m.record_movement(5000, 30, 6, 5)
        check(False, "Invalid completed break count rejected")
    except ValueError as e:
        check(str(e) == "Invalid completed break count.",
              "Invalid completed break count rejected")

    # TC-M08: Zero Planned Breaks
    print("\n========== TC-M08 ==========")
    m = new_module()
    try:
        m.record_movement(5000, 30, 0, 0)
        check(False, "Zero planned breaks rejected")
    except ValueError as e:
        check(str(e) == "Planned breaks must be greater than zero.",
              "Zero planned breaks rejected")

    print("\n========== TESTING COMPLETED ==========")

finally:
    if TEST_DATA.exists():
        TEST_DATA.unlink()
