"""Build the answer key: which older report does each duplicate repeat?"""
import re
import time

import requests

from radar.config import github_token
from radar.store import db

URL = "https://api.github.com/graphql"
HEADERS = {"Authorization": f"Bearer {github_token}"}

# What we ask GitHub about each report. It keeps the link in three places.
FIELDS = """
    duplicateOf { number repository { nameWithOwner } }
    timelineItems(last: 5, itemTypes: [MARKED_AS_DUPLICATE_EVENT]) {
        nodes { ... on MarkedAsDuplicateEvent {
            canonical { ... on Issue { number repository { nameWithOwner } } } } }
    }
    comments(first: 50) { nodes { body } }
"""
COMMENT = re.compile(
    r"duplicate(?:\s*of)?:?\s+(?:https://github\.com/microsoft/vscode/issues/|microsoft/vscode#|#)(\d+)",
    re.IGNORECASE,
)


def find_original(number, issue):
    """Return (original number, where we found it), or (None, None)."""
    links = [("field", issue["duplicateOf"])]
    links += [("event", node.get("canonical")) for node in issue["timelineItems"]["nodes"]]
    for source, link in links:
        # some events only say that another report repeats this one, so skip links to itself
        if link and link["number"] != number and link["repository"]["nameWithOwner"] == "microsoft/vscode":
            return link["number"], source
    for comment in issue["comments"]["nodes"]:
        match = COMMENT.search(comment["body"])
        if match and int(match.group(1)) != number:
            return int(match.group(1)), "comment"
    return None, None


def ask_github(numbers):
    """Ask about many reports in one request."""
    parts = [f"r{n}: issue(number: {n}) {{ {FIELDS} }}" for n in numbers]
    query = '{ repository(owner: "microsoft", name: "vscode") { ' + " ".join(parts) + " } }"
    for attempt in range(4):
        response = requests.post(URL, json={"query": query}, headers=HEADERS, timeout=60)
        if response.ok and response.json().get("data"):
            return response.json()["data"]["repository"]
        time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"GitHub did not answer: {response.status_code} {response.text[:200]}")


def build_pairs(limit=None):
    """Save the original of every duplicate in the table 'repeats'."""
    db.execute("""CREATE TABLE IF NOT EXISTS repeats (
        number INTEGER PRIMARY KEY, original INTEGER, source TEXT)""")
    rows = db.execute("""SELECT number FROM answer_key
        WHERE (state_reason = 'duplicate' OR labels LIKE '%"*duplicate"%')
        AND number NOT IN (SELECT number FROM repeats) ORDER BY number""").fetchall()
    numbers = [row[0] for row in rows][:limit]

    for i in range(0, len(numbers), 50):
        batch = numbers[i:i + 50]
        answers = ask_github(batch)
        for number in batch:
            issue = answers.get(f"r{number}")
            original, source = find_original(number, issue) if issue else (None, None)
            db.execute("INSERT OR REPLACE INTO repeats VALUES (?, ?, ?)", (number, original, source))
        db.commit()
        print("Checked", i + len(batch), "of", len(numbers))


if __name__ == "__main__":
    build_pairs()
    for source, count in db.execute("SELECT source, COUNT(*) FROM repeats GROUP BY source"):
        print(source or "no link found", count)
