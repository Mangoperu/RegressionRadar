import json
import time
from pathlib import Path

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
        items = response.json()["items"]
        if not items:
            break
        reports.extend(items)
        print(f"Page {page}: {len(items)} reports")
        page += 1
        time.sleep(2)  # GitHub allows 30 searches a minute
    return reports


if __name__ == "__main__":
    day = "2026-03-31"
    reports = get_reports(day, day)

    file = Path(f"data/{day}.json")
    file.parent.mkdir(exist_ok=True)
    file.write_text(json.dumps(reports), encoding="utf-8")

    print("Total:", len(reports))
    for report in reports[:5]:
        print(report["number"], report["title"])
