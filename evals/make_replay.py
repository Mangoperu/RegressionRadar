"""Save a few real alarms as small files, so the website can show them without the database."""
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone

from evals.score_alarm import load_reports
from radar.clean import hide_people
from radar.report import write_incident
from radar.store import db

CASES = ["WSL webviews", "Extension icons fail", "clearMarks", "Screen shar"]
PERIODS = [("2026-01-01", "2026-09-01", "building months"), ("2026-09-01", "2027-01-01", "final exam")]


def show(hours):
    return f"{datetime.fromtimestamp(hours * 3600, timezone.utc):%d %b %Y, %H:%M} UTC"


def make_case(alarm, when):
    rows = [db.execute("SELECT number, title, body, created_at FROM reports WHERE number = ?", (n,)).fetchone()
            for n in alarm["at_alarm"]]
    # every report of the group, by hour, to show how the wave grew
    hourly = Counter(int(when[n]) for n in alarm["reports"] if when[n] <= alarm["raised"] + 48)
    hours = range(min(hourly), max(hourly) + 1)
    return {
        "name": f"{hide_people(alarm['problem'])} ({alarm['period']})",
        "first": show(min(when[n] for n in alarm["at_alarm"])),
        "raised": show(alarm["raised"]),
        "size": len(alarm["at_alarm"]),
        "hourly": [[datetime.fromtimestamp(h * 3600, timezone.utc).isoformat(), hourly.get(h, 0)] for h in hours],
        "incident": write_incident(alarm["problem"], rows, alarm["raised"]),
    }


if __name__ == "__main__":
    when, alarms = {}, []
    for start, end, period in PERIODS:
        when |= {r.number: r.hours for r in load_reports(start, end)}
        with open(f"data/alarms_{start}.json", encoding="utf-8") as f:
            alarms += [alarm | {"period": period} for alarm in json.load(f)]
    cases = []
    for words in sys.argv[1:] or CASES:
        found = next((a for a in alarms if re.search(words, a["problem"], re.IGNORECASE)), None)
        print(words, "->", found and found["problem"])
        if found:
            cases.append(make_case(found, when))
    with open("evals/replay.json", "w", encoding="utf-8") as f:
        json.dump(cases, f, indent=1, ensure_ascii=False)
