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
