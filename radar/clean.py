import re


def clean(text):
    """Remove the computer details that VS Code adds, keep what the person wrote."""
    text = text or ""
    text = re.sub(r"<details>\s*<summary>System Info</summary>.*?</details>", "", text, flags=re.DOTALL)
    text = re.sub(r"<details>\s*<summary>A/B Experiments</summary>.*?</details>", "", text, flags=re.DOTALL)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    return text


if __name__ == "__main__":
    from radar.store import db
    # body = db.execute("SELECT body FROM reports WHERE number = 306733").fetchone()[0]
    # print(body, "->", clean(body))
    # print(clean(body))

