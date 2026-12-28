import time
from datetime import date , timedelta
from radar.store import create_tables, save_reports, saved_days


import requests

from radar.config import github_token

URL = "https://api.github.com/search/issues"
HEADERS = {"Authorization": f"Bearer {github_token}"}


def get_reports(start, end):
    """Download every VS Code report created from start to end (YYYY-MM-DD)."""
    reports = []
    page = 1
    while True:
        params = {
            "q": f"repo:microsoft/vscode is:issue created:{start}..{end}",
            "sort": "created",
            "order": "asc",
            "per_page": 100,
            "page": page,
        }
        response = requests.get(URL, headers=HEADERS, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        if data["incomplete_results"]:
            raise RuntimeError(f"GitHub sent an incomplete answer for {start}, run again")
        reports.extend(data["items"])
        time.sleep(2)  # GitHub allows 30 searches a minute
        if len(data["items"]) < 100:  # a page that isn't full is the last one
            break
        page += 1
    return reports


if __name__ == "__main__":
    start_day = date(2026, 1, 1)
    end_day = date(2026, 12, 27)  # the last full day so far
    create_tables()
    done = saved_days()
    day = start_day
    while day <= end_day:
        if str(day) not in done:
            reports = get_reports(day, day)
            save_reports(reports)
            print(day, len(reports))
        day += timedelta(days=1)
