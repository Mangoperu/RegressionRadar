# Results

Data: 39,791 VS Code reports from 1 January to 27 December 2026. Everything was built and tuned on **January to August**. September to December is the **final exam**: opened only after the settings were frozen.

The answer key is made of Microsoft's own repeat links. It is not complete: many repeats were never linked, and the links have not been checked by hand yet.

## 1. Search: is the right report among the first 5?

Each repeat is compared only with older reports. "Right" means a report of the same linked group.

| Search | January to August (1,000 random repeats) | Final exam (all 640 repeats) |
|---|---|---|
| Keywords (BM25) | 50% | 49.4% |
| Meaning (multilingual-e5-small) | 52% | 47.8% |
| **Both combined (RRF)** | **54%** | **55.8%** |

The pool is every older report of 2026, up to 39,791. Scores from smaller pools are not comparable: fewer reports make the search easier.

## 2. Judge: does Gemini pick the right report?

January to August, 100 random repeats and 100 random reports that nobody marked as a repeat. Gemini sees 7 older reports.

| | Said "same" | Right by the answer key |
|---|---|---|
| 100 repeats | 59 | 38 (the search showed the right group for 62) |
| 100 other reports | 19 | 0 by definition |

The Judge is too eager. But a first reading, done by AI and not yet by a person, found that about 10 of the 19 "false" matches do look like the same problem that nobody linked.

**Final exam: not finished.** It stopped at the free daily limit of Gemini.

## 3. Alarm: does it notice the big problems?

The truth list has 32 waves from January to August: problems with 5 or more linked reports within 48 hours. The alarm to beat fires when 4 titles share half of their words within 24 hours. A wave is caught if, of the alarm's linked reports, at least 2 and at least half belong to it.

| January to August | Waves caught | Alarms | Alarms a week that the answer key doesn't support |
|---|---|---|---|
| Simple word matching | 6 of 32 | 80 | 1.82 |
| **RegressionRadar, first version** | **17 of 32** | 60 | 1.07 |

- The first scoring rule counted reports that nobody linked as wrong. With that rule the first version caught 14, and the simple alarm 6. The rule was changed after reading the alarms, for both.
- "Not supported" doesn't always mean false: some are real problems that nobody linked. Others really are false, such as test plans, robot reports and one person posting the same text five times.
- A second version fixes those false alarms. **Its test and the final exam are not finished**, for the same reason as above.

## Not measured yet

Judge and alarm on the final exam, the second version of the alarm, a check of 50 links by hand, a rating of the incident reports by a person, and two weeks of live running.
