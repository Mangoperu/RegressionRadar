import random

from radar.finder import search, keyword_search, hybrid_search
from radar.store import db

original = dict(db.execute("SELECT number, original FROM repeats WHERE original IS NOT NULL"))

def group(number):
    while number in original:
        number = original[number]
    return number


def get_repeats():
    seen, repeats = set(), []
    for (number,) in db.execute("SELECT number FROM reports WHERE created_at < '2026-09-01' ORDER BY number"):
        if group(number) in seen:      # an older report of this group exists
            repeats.append(number)
        seen.add(group(number))
    return repeats

def meaning_search(*report):
    return [match.metadata["number"] for match in search(*report)]


def recall_at_5(repeats, find):
    hits = 0
    for number in repeats:
        report = db.execute("SELECT number, title, body FROM reports WHERE number = ?", (number,)).fetchone()
        results = find(*report)
        if any(group(r) == group(number) for r in results):
            hits += 1
    return hits/len(repeats)


if __name__ == "__main__":
    random.seed(42)                    # the same repeats every time, so scores can be compared
    repeats = random.sample(get_repeats(), 1000)
    for name, find in [("Meaning", meaning_search), ("Keyword", keyword_search), ("Hybrid", hybrid_search)]:
        print(name, round(recall_at_5(repeats, find), 3), flush=True)
