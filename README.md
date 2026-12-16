# YouthVital - TMN2223 Group 11

Holistic Youth Health & Balanced Lifestyle Optimizer (Python 3.10+, no external libraries).

## Run
```
python main.py
```
No login is implemented, so there are no usernames/passwords.

## Members and modules
| Member | Matric | Module |
|---|---|---|
| Muhammad Izzad Firdauz Wan Azhal Bin Abdullah | 111129 | FoodModule (Fuel & Nourish) |
| Priscilia Lim Jyi Rou | 112064 | SleepModule (Rest & Reset) |
| Nik Nur Erlin Binti Mohammad Farhan | 105393 | MovementModule (Rise & Active) |
| Nur Amirah Izzati Binti Amir Hamzah | 102822 | ConnectionModule (Bond & Connect) |

## Structure
- `wellness_module.py` - abstract base class `WellnessModule`
- `food_module.py`, `sleep_module.py`, `movement_module.py`, `connection_module.py` - subclasses
- `main.py` - dashboard, Vitality Score
- `vital_data.json` - shared data (each module writes only its own section)

## Shared JSON keys used by the dashboard
`food.nourishment_score`, `sleep.sleep_score`, `movement.movement_score`, `connection.social_score` (all 0-100).
Sleep also writes `sleep_quality`, `hours_slept`, `sleep_debt` for Modules 3 and 4.

## Movement Module – Rise & Active (Module 3)

### Overview

The Movement Module, known as **Rise & Active**, is designed to encourage users to maintain an active lifestyle through daily movement tracking, short movement breaks, and energy-adaptive workout recommendations.

It is implemented by Student 3 as part of the YouthVital system and inherits from the shared `WellnessModule` abstract base class.

### Features

**1. Movement Break Generator (FR-3.1)**
- Generates short movement break activities.
- Supports 3-minute and 5-minute sessions.
- Provides suggested physical activities to reduce sedentary behaviour.

**2. Energy-Adaptive Workout Recommendation (FR-3.2)**
- Retrieves Sleep Quality from the Sleep section.
- Retrieves Nourishment Score from the Food section.
- Recommends suitable activities based on sleep and nutrition conditions.
- Suggests gentle activities when sleep or nutrition scores are low.

**3. Daily Movement Logging (FR-3.3)**
- Records daily steps.
- Records active minutes.
- Tracks completed and planned movement breaks.
- Calculates break compliance percentage.
- Awards Vitality Points based on movement achievements.

**4. Shared JSON Integration (FR-3.4)**
- Uses the shared `vital_data.json` file.
- Reads existing movement information.
- Updates only the movement section without intentionally replacing other modules' sections.

### Movement Score Calculation

The Movement Score is calculated using three components:

- Step Score: Based on daily steps against an 8,000-step goal.
- Active Score: Based on active minutes against a 30-minute goal.
- Break Score: Based on movement break compliance.

Formula:

Movement Score = (Step Score + Active Score + Break Score) / 3

Each component is capped at 100.

### Vitality Points

Users can earn up to 30 Vitality Points:

| Achievement | Points |
|---|---:|
| Reach 8,000 daily steps | 10 |
| Complete at least 30 active minutes | 10 |
| Achieve at least 80% break compliance | 10 |

### Input Validation

The module validates movement records by rejecting:
- Negative daily steps.
- Negative active minutes.
- Zero or negative planned breaks.
- Completed breaks exceeding planned breaks.
- Negative completed breaks.

### Testing Summary

The Movement Module was tested for:
- 3-minute and 5-minute movement break generation.
- Invalid movement break duration.
- Workout recommendations using shared Food and Sleep data.
- Daily movement recording and Vitality Points calculation.
- Movement Score calculation.
- Negative input validation.
- Invalid break count validation.
- Zero planned breaks validation.
- Main Dashboard integration.

### How to Access the Movement Module

Run the main program:

```bash
python main.py
```

Select option `3` to open Rise & Active.

Available menu options:
1. Generate Movement Break
2. Recommend Workout
3. Record Daily Movement
4. View Movement Score
0. Return to Main Dashboard
