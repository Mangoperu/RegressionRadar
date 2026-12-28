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
| 100 other reports | 19 | 0 |

The Judge is too eager. But a first reading, done by AI and not yet by a person, found that about 10 of the 19 "false" matches do look like the same problem that nobody linked.

**Final exam, run once** on September to December, with 100 random repeats and 100 random other reports:

| | Said "same" | Right by the answer key |
|---|---|---|
| 100 repeats | 50 | 28 (the search showed the right group for 63) |
| 100 other reports | 7 | 0 |

So by the answer key, the Judge is right about 28 of the 50 repeats that it matched. Missing links make this number look worse than it is, but nobody has measured by how much. The Judge is the weakest part of the project.

## 3. Alarm: does it notice the big problems?

The truth list has 32 waves from January to August: problems with 5 or more linked reports within 48 hours. The alarm to beat fires when 4 titles share half of their words within 24 hours. A wave is caught if, of the alarm's linked reports, at least 2 and at least half belong to it.

| January to August | Waves caught | Alarms | Alarms a week that the answer key doesn't support |
|---|---|---|---|
| Simple word matching | 6 of 32 | 80 | 1.82 |
| **RegressionRadar, first version** | **17 of 32** | 60 | 1.07 |

- The first scoring rule counted reports that nobody linked as wrong. With that rule the first version caught 14, and the simple alarm 6. The rule was changed after reading the alarms, for both.
- "Not supported" doesn't always mean false: some are real problems that nobody linked. Others really are false, such as test plans, robot reports and one person posting the same text five times.
- A second version fixes those false alarms. It was frozen before the exam. To save questions, it was not replayed with Gemini on January to August.

**Final exam, run once** with the second version: September to December, 9,221 reports, 8 waves.

| Final exam | Waves caught | Alarms | Alarms a week that the answer key doesn't support |
|---|---|---|---|
| Simple word matching | 0 of 8 | 6 | 0.24 |
| **RegressionRadar** | **4 of 8** | 10 | 0.30 |

The four waves it caught:

| Problem | Hours after the first linked report | Compared with Microsoft closing the main report |
|---|---|---|
| [Icons missing in Remote-SSH](https://github.com/microsoft/vscode/issues/334144) | 47.9 | 111 hours before |
| [WSL webviews fail with error 401](https://github.com/microsoft/vscode/issues/341396) | 4.5 | 8 hours before |
| [Copilot Chat very slow after an update](https://github.com/microsoft/vscode/issues/341543) | 37.9 | 21 hours before |
| [Terminal text extremely small](https://github.com/microsoft/vscode/issues/348261) | 14.9 | 12 hours after |

All 10 alarms were read by AI, not yet by a person: 8 are about one real problem that several people reported. Two of those 8 repeat an earlier alarm in other words, so there are 6 different problems. The other 2 look like one developer filing several related reports, not a wave.

The four missed waves: a broken menu button, a side bar that forgets its width, sign-in prompts with GitHub Enterprise, and a collection of feedback about Copilot's changes.

Eight waves is a small number, so read this as "4 of 8", not as "50% accurate".

## 4. Incident reports and live run

- Four incident reports were written with Gemini, and they are on the website's replay page. In the first one, a person has to correct a link: one sentence names two reports, but only one of them says it. The code checks that a link belongs to the group, not that the report supports the sentence.
- One live run on 28 December 2026 read the 726 reports of the last 16 days in 2 minutes. It showed Gemini one suspicious group and raised no alarm.

## Not measured yet

A check of 50 links by hand, a rating of 20 incident reports by a person, and two weeks of live running.
