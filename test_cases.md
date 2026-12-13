# Test Cases - Sleep Module (Rest & Reset)
Created by: Priscilia Lim Jyi Rou (112064). Fill in Tested by, Actual Result, Pass/Fail, Comments (with reproduction steps for any fail).

| Module | TC ID | Test Case Name | Created by | Date Created | Tested by | Preconditions | Test Inputs | Actions | Expected Output | Actual Result | Pass/Fail | Comments |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sleep | TC-01 | Digital curfew calculation | Priscilia (112064) | 08/12/2026 | | Program running, Sleep menu open | Bedtime `23:00`, buffer `30` | Menu 1, enter bedtime and buffer | Curfew start 22:30 | | | |
| Sleep | TC-02 | Sleep debt calculation | Priscilia (112064) | 08/12/2026 | | No existing sleep logs | Hours `5.5`, quality `3`, screen-free `n` | Menu 2, then Menu 3 | 7-day sleep debt 2.5 h | | | |
| Sleep | TC-03 | Wind-down coach | Priscilia (112064) | 08/12/2026 | | Sleep menu open | Category blank (random) | Menu 6, press Enter | A 5-minute offline activity prompt is displayed | | | |
| Sleep | TC-04 | Delete erroneous log | Priscilia (112064) | 08/12/2026 | | Two logs: 5.5 h and 4 h | Record number `2` | Menu 5, enter `2`, then Menu 3 | Record removed, debt recalculates to 2.5 h, JSON updated | | | |
| Sleep | TC-05 | Invalid hours rejected | Priscilia (112064) | 08/12/2026 | | Sleep menu open | Hours `30`, quality `3` | Menu 2, enter values | Error: hours must be between 0 and 24, nothing saved | | | |
