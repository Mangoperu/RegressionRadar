"""Replay history and score the alarm against the truth list."""
import json
import re
import sys
from collections import Counter

import numpy as np

from evals.waves import get_waves, group, hours, original
from radar.alarm import replay
from radar.clean import short_text, worth_reading
from radar.group import Problem, Report
from radar.store import db

VECTORS = "data/short_vectors.npz"


def load_reports(start, end):
    """All reports from start up to (not including) end, in the order they arrived."""
    saved = np.load(VECTORS)
    vectors = dict(zip(saved["numbers"].tolist(), saved["vectors"]))
    rows = db.execute("""SELECT number, title, body, created_at FROM reports
        WHERE created_at >= ? AND created_at < ? ORDER BY created_at, number""", (start, end))
    return [Report(n, hours(created_at), short_text(title, body), vectors[n])
            for n, title, body, created_at in rows if worth_reading(title, body)]


def simple_alarm(reports, need=4, window=24, remember=24 * 14):
    """The alarm to beat: 4 titles that share at least half of their words within 24 hours."""
    recent, problems = [], []
    for report in reports:
        words = set(re.findall(r"\w+", report.text.split("\n")[0].lower()))
        alike = lambda other: len(words & other) >= 0.5 * len(words | other) if words else False
        recent = [(r, w) for r, w in recent if report.hours - r.hours <= window]
        problems = [p for p in problems if report.hours - p[0].reports[-1].hours <= remember]
        known = next((p for p in problems if alike(p[1])), None)
        if known:
            known[0].reports.append(report)
            continue
        similar = [r for r, w in recent if alike(w)]
        recent.append((report, words))
        if len(similar) + 1 >= need:
            problem = Problem(report.text.split("\n")[0], similar + [report], raised=report.hours)
            problems.append((problem, words))
            yield problem


def at_alarm(problem):
    """The reports that were in the group at the moment of the alarm."""
    return [r for r in problem.reports if r.hours <= problem.raised]


LINKED = Counter(group(number) for number in original)


def main_group(problem):
    """The answer key group that this alarm is about, or None if the answer key can't tell.

    Most repeats were never linked by Microsoft, so a report without a link says nothing.
    Of the linked reports, at least 2 and at least half must be in the same group.
    """
    groups = Counter(group(r.number) for r in at_alarm(problem) if group(r.number) in LINKED)
    if not groups:
        return None
    best, count = groups.most_common(1)[0]
    return best if count >= 2 and count * 2 >= groups.total() else None


def score(alarms, reports, start, end):
    """Count caught waves, alarms that the answer key supports, and hours until the alarm."""
    waves = get_waves(start, end)
    when = {r.number: r.hours for r in reports}
    caught = {}
    for problem in alarms:
        name = main_group(problem)
        if name in waves and name not in caught:
            caught[name] = problem.raised - at_alarm(problem)[0].hours
    linked = sum(main_group(problem) is not None for problem in alarms)
    weeks = (max(when.values()) - min(when.values())) / 168
    return {
        "waves": len(waves),
        "caught": len(caught),
        "alarms": len(alarms),
        "supported": linked,  # the rest may be real too: nobody linked those reports
        "unsupported per week": round((len(alarms) - linked) / weeks, 2),
        "median hours": round(float(np.median(list(caught.values()))), 1) if caught else None,
        "missed": sorted(set(waves) - set(caught)),
    }


if __name__ == "__main__":
    start, end = sys.argv[1:3] if len(sys.argv) > 2 else ("2026-01-01", "2026-09-01")
    reports = load_reports(start, end)
    print("Reports:", len(reports))
    print("Simple alarm: ", score(list(simple_alarm(reports)), reports, start, end), flush=True)
    alarms = replay(reports)
    print("RegressionRadar:", score(alarms, reports, start, end))
    saved = [{"problem": p.name, "raised": p.raised, "at_alarm": [r.number for r in at_alarm(p)],
              "reports": [r.number for r in p.reports], "wave": main_group(p)} for p in alarms]
    with open(f"data/alarms_{start}.json", "w", encoding="utf-8") as f:
        json.dump(saved, f, indent=1)
