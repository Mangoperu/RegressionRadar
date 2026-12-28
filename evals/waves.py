"""The truth list for the alarm: real problems that hit many people at once."""
import sys
import time
from datetime import datetime

import requests

from radar.collect import HEADERS, URL
from radar.store import db

original = dict(db.execute("SELECT number, original FROM repeats WHERE original IS NOT NULL"))
META = {253136, 253137}  # collection reports for many different problems, not one bug


def group(number):
    """Follow the repeat links to the first report of the problem."""
    seen = set()  # stops a circle of links from running forever
    while number in original and number not in seen:
        seen.add(number)
        number = original[number]
    return number


def hours(created_at):
    """Turn a GitHub time into a number of hours, so times are easy to compare."""
    return datetime.fromisoformat(created_at.replace("Z", "+00:00")).timestamp() / 3600


def most_within(times, window):
    """The most reports that fall inside any window of this many hours."""
    return max(sum(start <= t <= start + window for t in times) for start in times)


def get_waves(start, end, size=5, window=48):
    """Problems with 5 or more linked reports within 48 hours: {group: [report numbers]}."""
    members = {}
    for number, created_at in db.execute(
        "SELECT number, created_at FROM reports WHERE created_at >= ? AND created_at < ? ORDER BY created_at", (start, end)
    ):
        members.setdefault(group(number), []).append((number, hours(created_at)))
    return {
        name: [number for number, _ in reports]
        for name, reports in members.items()
        if name not in META and len(reports) >= size and most_within([t for _, t in reports], window) >= size
    }


def download_quick_fixes(start, end):
    """Save the bugs that Microsoft considered for a quick fix, with their comments and reactions."""
    db.execute("CREATE TABLE IF NOT EXISTS quick_fixes (number INTEGER PRIMARY KEY, activity INTEGER)")
    page = 1
    while True:
        params = {"q": f"repo:microsoft/vscode is:issue label:candidate created:{start}..{end}", "per_page": 100, "page": page}
        response = requests.get(URL, headers=HEADERS, params=params, timeout=30)
        response.raise_for_status()
        items = response.json()["items"]
        for item in items:
            activity = item["comments"] + item["reactions"]["total_count"]
            db.execute("INSERT OR REPLACE INTO quick_fixes VALUES (?, ?)", (item["number"], activity))
        db.commit()
        if len(items) < 100:
            break
        page += 1
        time.sleep(2)


if __name__ == "__main__":
    start, end = sys.argv[1:3] if len(sys.argv) > 2 else ("2026-01-01", "2026-08-31")
    download_quick_fixes(start, end)
    busy = db.execute("""SELECT number, activity, title FROM quick_fixes JOIN reports USING (number)
        WHERE activity >= 10 AND created_at >= ? AND created_at <= ? ORDER BY number""", (start, end + "T24")).fetchall()
    print("Quick fixes with 10 or more comments and reactions:", len(busy))
    for number, activity, title in busy:
        print("  ", number, activity, title[:80])
    waves = get_waves(start, end + "T24")
    print("Waves:", len(waves), "| busy quick fixes that are also a wave:", sum(group(n) in waves for n, _, _ in busy))
