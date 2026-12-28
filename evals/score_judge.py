"""Test the Judge on real repeats and on reports that nobody marked as repeats."""
import json
import random
import sys

from langchain_core.exceptions import OutputParserException

from evals.score import get_repeats, group
from radar.finder import hybrid_search
from radar.judge import judge
from radar.store import db


def get_others(start, end):
    """Reports from start up to (not including) end that nobody marked as a duplicate."""
    rows = db.execute("""SELECT number FROM reports JOIN answer_key USING (number)
        WHERE created_at >= ? AND created_at < ? AND COALESCE(state_reason, '') != 'duplicate'
        AND number NOT IN (SELECT number FROM repeats) ORDER BY number""", (start, end))
    return [number for (number,) in rows]


def test(numbers):
    """Judge every report and return one line of facts for each."""
    lines = []
    for number in numbers:
        report = db.execute("SELECT number, title, body FROM reports WHERE number = ?", (number,)).fetchone()
        shown = hybrid_search(*report)
        try:
            verdict = judge(*report)
            answer, match = verdict.answer, verdict.match
        except OutputParserException:  # Gemini didn't follow the form
            answer, match = "unreadable", None
        said_same = answer == "same"
        lines.append({
            "number": number,
            "answer": answer,
            "match": match,
            "right": said_same and group(match) == group(number),
            "wrong": said_same and group(match) != group(number),
            "found": any(group(n) == group(number) for n in shown),  # could the Judge get it right?
        })
    return lines


def show(name, lines):
    total = {key: sum(line[key] for line in lines) for key in ("right", "wrong", "found")}
    answers = {a: sum(line["answer"] == a for line in lines) for a in ("same", "none", "not_enough_info", "unreadable")}
    print(name, len(lines), "reports:", total, answers, flush=True)


if __name__ == "__main__":
    start, end = sys.argv[1:3] if len(sys.argv) > 2 else ("2026-01-01", "2026-09-01")
    random.seed(42)
    repeats = random.sample(get_repeats(start, end), 100)
    others = random.sample(get_others(start, end), 100)
    results = {"repeats": test(repeats)}
    show("Repeats", results["repeats"])
    results["others"] = test(others)
    show("Others ", results["others"])
    with open(f"data/judge_{start}.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=1)
