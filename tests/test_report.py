from radar import alarm, report
from radar.group import Report
from radar.report import Incident, Sentence, to_markdown, versions, with_links

ROWS = [(n, "x is not a function", "x is not a function\nVS Code version: Code 1.113.0", "2026-03-31T12:00:00Z") for n in (1, 2)]


def test_a_sentence_without_a_real_link_is_dropped():
    lines = with_links([Sentence(text="Real.", reports=[1, 99]), Sentence(text="Made up.", reports=[99])], {1, 2})
    assert len(lines) == 1
    assert "/issues/1)" in lines[0] and "99" not in lines[0]


def make(error):
    incident = Incident(title="t", what_is_broken=[], who_is_affected=[], sample_error=error, guess="Maybe a rename.")
    return to_markdown("name", incident, ROWS, 0, versions([row[2] for row in ROWS]), versions([]), "1.113")


def test_only_a_real_error_is_shown():
    assert "## Sample error" in make("x is not a function")
    assert "## Sample error" not in make("the screen turns blue")


def test_the_cause_is_marked_as_a_guess():
    assert "a guess by AI" in make("")


def test_versions():
    assert versions(["VS Code version: Code 1.113.0 (abc)", "- VS Code Version: 1.122.0", None]) == {"1.113": 1, "1.122": 1}


def test_confirm_drops_made_up_numbers(monkeypatch):
    monkeypatch.setattr(alarm, "ask", lambda prompt: '{"specific": true, "problem": "p", "numbers": [1, 2, 99, 1]}')
    assert alarm.confirm([Report(1, 0, "a", None), Report(2, 0, "b", None)]) == ("p", [1, 2])


def test_confirm_survives_a_bad_reply(monkeypatch):
    monkeypatch.setattr(alarm, "ask", lambda prompt: "I can't do that")
    assert alarm.confirm([Report(1, 0, "a", None)]) == ("", [])


def test_a_guess_in_another_shape_is_accepted():
    """Gemini really sent this for clearMarks."""
    incident = Incident(title="t", what_is_broken=[], who_is_affected=[], sample_error=None, guess={"text": "", "reports": []})
    assert incident.guess == "" and incident.sample_error == ""


def test_an_unreadable_answer_does_not_blame_the_reports(monkeypatch):
    monkeypatch.setattr(report, "ask", lambda prompt: "I can't do that")
    monkeypatch.setattr(report, "release_notes", lambda version, problem: [])
    text = report.write_incident("clearMarks", ROWS, 0)
    assert "could not be written" in text and "don't say enough" not in text
    assert "/issues/1)" in text
