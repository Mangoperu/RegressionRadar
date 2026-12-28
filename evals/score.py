import random
import sys

from evals.waves import group
from radar.finder import search, keyword_search, hybrid_search
from radar.store import db

def get_repeats(start="2026-01-01", end="2026-09-01"):
    """Repeats opened from start up to (not including) end, with an older report of the same group."""
    seen, repeats = set(), []
    for number, created_at in db.execute("SELECT number, created_at FROM reports ORDER BY number"):
        if group(number) in seen and start <= created_at < end:
            repeats.append(number)
        seen.add(group(number))
    return repeats

def meaning_search(*report, k=5):
    return [match.metadata["number"] for match in search(*report, k=k)]


def recall(repeats, find, k=5):
    """How often is a report of the same group among the first k results?"""
    hits = 0
    for number in repeats:
        report = db.execute("SELECT number, title, body FROM reports WHERE number = ?", (number,)).fetchone()
        results = find(*report, k=k)
        if any(group(r) == group(number) for r in results):
            hits += 1
    return hits / len(repeats)


if __name__ == "__main__":
    start, end = sys.argv[1:3] if len(sys.argv) > 2 else ("2026-01-01", "2026-09-01")
    random.seed(42)                    # the same repeats every time, so scores can be compared
    repeats = get_repeats(start, end)
    repeats = random.sample(repeats, min(1000, len(repeats)))
    print("Repeats:", len(repeats))
    for name, find in [("Meaning", meaning_search), ("Keyword", keyword_search), ("Hybrid", hybrid_search)]:
        print(name, "top 5:", round(recall(repeats, find), 3), "top 7:", round(recall(repeats, find, k=7), 3), flush=True)
