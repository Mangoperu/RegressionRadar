import json , sqlite3
from pathlib import Path

Path('data').mkdir(exist_ok=True)  # a fresh copy of the project has no data folder yet
db = sqlite3.connect('data/radar.db', check_same_thread=False)  # the API uses more than one thread


def create_tables():
    db.execute("""CREATE TABLE IF NOT EXISTS reports (
        number INTEGER PRIMARY KEY,
        title TEXT,
        body TEXT,
        created_at TEXT,
        url TEXT
    )""")
    db.execute("""CREATE TABLE IF NOT EXISTS answer_key (
        number INTEGER PRIMARY KEY,
        labels TEXT,
        state_reason TEXT,
        closed_at TEXT
    )""")


def save_reports(items):
    for item in items:
        db.execute(
            "INSERT OR REPLACE INTO reports VALUES (?, ?, ?, ?, ?)",
            (item["number"], item["title"], item["body"], item["created_at"], item["html_url"]),
        )
        db.execute(
            "INSERT OR REPLACE INTO answer_key VALUES (?, ?, ?, ?)",
            (item["number"], json.dumps(item["labels"]), item["state_reason"], item["closed_at"]),
        )
    db.commit()


def saved_days():
    """Return the days that are already in the database, such as {"2026-03-31"}."""
    rows = db.execute("SELECT DISTINCT substr(created_at, 1, 10) FROM reports")
    return {row[0] for row in rows}


if __name__ == "__main__":
    create_tables()
    with open("data/2026-03-31.json", encoding="utf-8") as f:
        items = json.load(f)
    save_reports(items)
    print(db.execute("SELECT COUNT(*) FROM reports").fetchone()[0])
    print(db.execute("SELECT COUNT(*) FROM answer_key").fetchone()[0])
