# Test Cases - Sleep Module (Rest & Reset)
Created by: Priscilia Lim Jyi Rou (112064). Fill in Tested by, Actual Result, Pass/Fail, Comments (with reproduction steps for any fail).

| Module | TC ID | Test Case Name | Created by | Date Created | Tested by | Preconditions | Test Inputs | Actions | Expected Output | Actual Result | Pass/Fail | Comments |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sleep | TC-01 | Digital curfew calculation | Priscilia (112064) | 08/12/2026 | | Program running, Sleep menu open | Bedtime `23:00`, buffer `30` | Menu 1, enter bedtime and buffer | Curfew start 22:30 | | | |
| Sleep | TC-02 | Sleep debt calculation | Priscilia (112064) | 08/12/2026 | | No existing sleep logs | Hours `5.5`, quality `3`, screen-free `n` | Menu 2, then Menu 3 | 7-day sleep debt 2.5 h | | | |
| Sleep | TC-03 | Wind-down coach | Priscilia (112064) | 08/12/2026 | | Sleep menu open | Category blank (random) | Menu 6, press Enter | A 5-minute offline activity prompt is displayed | | | |
| Sleep | TC-04 | Delete erroneous log | Priscilia (112064) | 08/12/2026 | | Two logs: 5.5 h and 4 h | Record number `2` | Menu 5, enter `2`, then Menu 3 | Record removed, debt recalculates to 2.5 h, JSON updated | | | |
| Sleep | TC-05 | Invalid hours rejected | Priscilia (112064) | 08/12/2026 | | Sleep menu open | Hours `30`, quality `3` | Menu 2, enter values | Error: hours must be between 0 and 24, nothing saved | | | |

# Test Cases - Movement Module (Rise & Active)

Created by: Nik Nur Erlin Binti Mohammad Farhan (105393).

The following test cases evaluate the functionality, input validation, movement score calculation and shared JSON integration of the Movement Module.

| Module | Test Case ID | Test Case Name | Created by | Date Created | Tested by | Preconditions / Test Inputs | Actions | Expected Output | Actual Result | Pass / Fail | Comments |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Rise & Active | TC-M01 | Generate 3-Minute Movement Break | Nik Nur Erlin Binti Mohammad Farhan | 12/12/2026 | Pending | MovementModule object created. Duration = 3. | Call generate_break(3). | Three activities displayed: Neck and shoulder stretches, Standing desk stretches, Marching in place. | Three suggested activities displayed successfully. | PASS | Function executed as expected. |
| Rise & Active | TC-M02 | Generate 5-Minute Movement Break | Nik Nur Erlin Binti Mohammad Farhan | 12/12/2026 | Pending | MovementModule object created. Duration = 5. | Call generate_break(5). | Three activities displayed: Desk push-ups, Full body stretching, Walking around the block. | Three suggested activities displayed successfully. | PASS | Function executed as expected. |
| Rise & Active | TC-M03 | Reject Invalid Movement Break Duration | Nik Nur Erlin Binti Mohammad Farhan | 12/12/2026 | Pending | MovementModule object created. Duration = 10. | Call generate_break(10). | Returns "Please choose 3 or 5 minutes." | Invalid duration rejected with the correct message. | PASS | Function executed as expected. |
| Rise & Active | TC-M04 | Recommend Workout Based on Sleep and Nourishment | Nik Nur Erlin Binti Mohammad Farhan | 12/12/2026 | Pending | sleep_quality = 3; nourishment_score = 86.25. | Call recommend_workout(). | Recommends moderate walking or light bodyweight exercise. | Sleep Quality: 3/5. Nourishment Score: 86.25/100. Moderate workout recommended successfully. | PASS | Function executed as expected. |
| Rise & Active | TC-M05 | Record Daily Movement and Calculate Vitality Points | Nik Nur Erlin Binti Mohammad Farhan | 12/12/2026 | Pending | Steps = 8500; active minutes = 35; completed breaks = 4; planned breaks = 5. | Call record_movement(8500, 35, 4, 5). | 30 Vitality Points; Movement Score approximately 93.33/100; data saved. | 8500 steps, 35 active minutes, 80% compliance, 30 points and score 93.33/100. Data saved successfully. | PASS | Function executed as expected. |
| Rise & Active | TC-M06 | Reject Negative Steps | Nik Nur Erlin Binti Mohammad Farhan | 12/12/2026 | Pending | Steps = -100; active minutes = 30; completed = 4; planned = 5. | Call record_movement(-100, 30, 4, 5). | Raises ValueError: Steps and active minutes cannot be negative. | Negative steps rejected with the expected ValueError. | PASS | Function executed as expected. |
| Rise & Active | TC-M07 | Reject Completed Breaks Greater Than Planned Breaks | Nik Nur Erlin Binti Mohammad Farhan | 12/12/2026 | Pending | Steps = 5000; active minutes = 30; completed = 6; planned = 5. | Call record_movement(5000, 30, 6, 5). | Raises ValueError: Invalid completed break count. | Invalid completed break count rejected with the expected ValueError. | PASS | Function executed as expected. |
| Rise & Active | TC-M08 | Reject Zero Planned Breaks | Nik Nur Erlin Binti Mohammad Farhan | 12/12/2026 | Pending | Steps = 5000; active minutes = 30; completed = 0; planned = 0. | Call record_movement(5000, 30, 0, 0). | Raises ValueError: Planned breaks must be greater than zero. | Zero planned breaks rejected with the expected ValueError. | PASS | Function executed as expected. |
