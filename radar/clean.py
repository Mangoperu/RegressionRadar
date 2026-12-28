import re


def clean(text):
    """Remove the computer details that VS Code adds, keep what the person wrote."""
    text = text or ""
    text = re.sub(r"<details>\s*<summary>System Info</summary>.*?</details>", "", text, flags=re.DOTALL)
    text = re.sub(r"<details>\s*<summary>A/B Experiments</summary>.*?</details>", "", text, flags=re.DOTALL)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    return text


# Lines and phrases that VS Code's report form adds. They say nothing about the problem.
FORM = re.compile(
    r"Type: <b>.*?</b>"
    r"|^\W*(Extension version|VS ?Code version|OS version|Remote OS version|Modes|Copilot Chat Extension Version)\b.*$"
    r"|^.*Does this issue occur when all extensions are disabled.*$"
    r"|^\W*(Steps to Reproduce|Describe the (bug|issue)|Expected behaviou?r|Actual behaviou?r)\W*$"
    r"|We have written the needed data into your clipboard.*$"
    r"|<[^>]+>|!?\[[^\]]*\]\([^)]*\)|https?://\S+",
    re.IGNORECASE,
)


def own_words(text):
    """Only what the person typed: no form lines, logs, pictures or links."""
    text = re.sub(r"<details>.*?</details>|<!--.*?-->", " ", text or "", flags=re.DOTALL)
    lines = [FORM.sub(" ", line) for line in text.splitlines()]
    return " ".join(" ".join(lines).split())


def short_text(title, body, length=300):
    """The title and the first words of the person. The Grouper compares these."""
    return title.strip() + "\n" + own_words(body)[:length]


def hide_people(text):
    """Remove emails, usernames and home folders before anything becomes public."""
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[email]", text)
    text = re.sub(r"((?:[A-Za-z]:)?[\\/]+(?:Users|home)[\\/]+)[^\\/\s\"']+", r"\1[user]", text, flags=re.IGNORECASE)
    return re.sub(r"(?<![\w/@])@[A-Za-z0-9][\w-]*(?![\w/-])", "[user]", text)


ROBOT = re.compile(r"\[gh-aw\]|\[?flaky test|(test: )?disable .*(flaky|test)|test:|test plan item|\[testplan|verification tpi|.*\bendgame$", re.IGNORECASE)


def worth_reading(title, body):
    """The gate: skip empty reports, robot reports, test plans and feature requests."""
    if "Type: <b>Feature Request</b>" in (body or "") or ROBOT.match(title.strip()):
        return False
    own_text = re.sub(r"Type: <b>.*?</b>|(Extension version|VS Code version|OS version|Modes|Remote OS version):.*", "", clean(body))
    return len(title.strip()) >= 15 or len(own_text.strip()) >= 20
