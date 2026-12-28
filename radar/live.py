"""The live run: read the newest reports, raise alarms and save them in alerts/."""
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from radar.alarm import replay
from radar.clean import hide_people, short_text, worth_reading
from radar.collect import get_reports
from radar.embeddings import embeddings
from radar.group import Report
from radar.report import write_incident

ALERTS = Path("alerts")
DAYS = 16  # two days to look for groups, and the two weeks before to know what is usual


def in_hours(created_at):
    return datetime.fromisoformat(created_at.replace("Z", "+00:00")).timestamp() / 3600


def make_reports(items):
    """Turn downloaded reports into the form that the Grouper reads, oldest first."""
    items = [item for item in items if worth_reading(item["title"], item["body"])]
    items = sorted(items, key=lambda item: (item["created_at"], item["number"]))
    texts = [short_text(item["title"], item["body"]) for item in items]
    vectors = embeddings.embed_documents(["query: " + text for text in texts])
    return [
        Report(item["number"], in_hours(item["created_at"]), text, vector)
        for item, text, vector in zip(items, texts, vectors)
    ]


def load_alerts():
    file = ALERTS / "alerts.json"
    return json.loads(file.read_text(encoding="utf-8")) if file.exists() else []


def save_alarms(alarms, items, now):
    """Save new alarms, and update the ones that we already know. Returns the new ones."""
    by_number = {item["number"]: item for item in items}
    alerts, new = load_alerts(), []
    for problem in alarms:
        numbers = [report.number for report in problem.reports]
        known = next((alert for alert in alerts if set(alert["reports"]) & set(numbers)), None)
        if known:
            known["reports"] = sorted(set(known["reports"]) | set(numbers))
            continue
        name = re.sub(r"[^a-z0-9]+", "-", problem.name.lower()).strip("-")[:60]
        alert = {
            "problem": hide_people(problem.name),
            "file": f"{now:%Y-%m-%d}-{name}.md",
            "saved_at": now.isoformat(timespec="seconds"),  # the commit time proves this
            "reports": numbers,
        }
        rows = [(n, by_number[n]["title"], by_number[n]["body"], by_number[n]["created_at"]) for n in numbers]
        (ALERTS / alert["file"]).write_text(write_incident(problem.name, rows, problem.raised), encoding="utf-8")
        alerts.append(alert)
        new.append(alert)
    (ALERTS / "alerts.json").write_text(json.dumps(alerts, indent=1), encoding="utf-8")
    return new


def run(today=None):
    ALERTS.mkdir(exist_ok=True)
    today = today or datetime.now(timezone.utc).date()
    items = []
    for back in range(DAYS, -1, -1):
        day = today - timedelta(days=back)
        items += get_reports(day, day)
    alarms = replay(make_reports(items))
    new = save_alarms(alarms, items, datetime.now(timezone.utc))
    status = {"last_run": datetime.now(timezone.utc).isoformat(timespec="seconds"), "reports_read": len(items), "alarms": len(alarms), "new_alerts": len(new)}
    (ALERTS / "status.json").write_text(json.dumps(status, indent=1), encoding="utf-8")
    print(status)


if __name__ == "__main__":
    run()
