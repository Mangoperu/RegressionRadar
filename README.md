# RegressionRadar

Spots a broken software update early. It reads new public bug reports, groups the ones about the same problem, and raises an alarm with links as proof.

A *regression* is something that worked before and broke after an update.

> Student project, not connected to Microsoft. It only reads public [VS Code issues](https://github.com/microsoft/vscode/issues) and never posts to them.

## Example

On 31 March 2026, VS Code's chat broke with the error `mgt.clearMarks is not a function`. In a replay of that day, RegressionRadar raised its alarm at 13:19 UTC, 37 minutes after the [first report in the group](https://github.com/microsoft/vscode/issues/306729) and more than 4 hours before that report was closed.

## How it works

```
New report -> Cleaner -> Finder -> Judge                    "Has anyone reported this before?"
                    \-> Grouper -> Alarm -> Reporter        "Are many people reporting this right now?"
```

| Part | Job |
|---|---|
| [Collector](radar/collect.py) | Downloads reports from GitHub |
| [Cleaner](radar/clean.py) | Removes form text, skips robot reports, hides personal details |
| [Finder](radar/finder.py) | RAG search over older reports: meaning (Chroma) and keywords (BM25) combined |
| [Judge](radar/judge.py) | Gemini decides if an older report is the same problem. Code checks that its quotes are real |
| [Grouper](radar/group.py) | Notices similar reports that arrive much faster than in the two weeks before |
| [Alarm](radar/alarm.py) | Gemini confirms the group. 4 confirmed reports raise an alarm |
| [Reporter](radar/report.py) | Writes an incident report. Sentences without a link to a real report are removed |

Three rules keep it honest:

1. **No looking into the future.** A report is only compared with older ones. Labels and repeat links are used for scoring, never as input.
2. **No link, no claim.** Quotes, report numbers and error messages from the LLM are checked by code.
3. **"Not enough information" is a good answer.**

## Results

39,791 reports from 2026. Everything was built on January to August, and September to December is the final exam.

| Search, final exam on 640 real repeats | Right report in the top 5 |
|---|---|
| Keywords only | 49.4% |
| Meaning only | 47.8% |
| **Both combined** | **55.8%** |

| Alarm, final exam on 4 months | Big problems caught | Alarms |
|---|---|---|
| Simple word matching | 0 of 8 | 6 |
| **RegressionRadar** | **4 of 8** | 10 |

For 3 of the 4 caught problems, the alarm came 8 to 111 hours before Microsoft closed the main report. The weakest part is the Judge: in the final exam it picked the right older report for 28 of 100 repeats. All scores, good and bad, are in [evals/results.md](evals/results.md).

## Run it

You need Python 3.13, a free [Gemini key](https://aistudio.google.com/) and a GitHub token with read access to public repositories.

```
python -m venv .venv
.venv\Scripts\Activate.ps1          # Linux and macOS: source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in both keys. Then:

| Command | What it does |
|---|---|
| `python -m radar.collect` | Downloads the 2026 reports |
| `python -m radar.finder` | Builds the search index (about 90 minutes on a laptop processor) |
| `python -m evals.pairs` | Builds the answer key of repeats |
| `python -m evals.score` | Scores the search |
| `python -m evals.score_judge` | Scores the Judge |
| `python -m evals.vectors` | Prepares the short texts for the alarm |
| `python -m evals.score_alarm` | Replays history and scores the alarm |
| `python -m radar.live` | Reads the newest reports and saves alarms in `alerts/` |
| `uvicorn app.api:app` | Starts the API, with a test page at `/docs` |
| `streamlit run app/site.py` | Starts the website |
| `python -m pytest` | Runs the automatic tests |

With Docker, `docker build -t regressionradar .` and `docker run -p 8501:8501 regressionradar` start the website.

## Limits

- The answer key comes from Microsoft's repeat links, and many repeats were never linked. So some "wrong" matches are really right.
- The free Gemini tier allows 500 questions a day. That is enough for the live run, but it slows down testing.
- An alarm needs several similar reports, so a rare but serious bug is missed.
