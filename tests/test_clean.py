from radar.clean import clean, hide_people, own_words, short_text, worth_reading


def test_clean_accepts_empty_text():
    assert clean(None) == ""
    assert short_text("Title", None) == "Title\n"


def test_clean_removes_system_info_but_keeps_logs():
    text = "It broke <details><summary>System Info</summary>CPU</details> <details><summary>Logs</summary>TypeError</details>"
    assert "CPU" not in clean(text)
    assert "TypeError" in clean(text)


def test_own_words_drops_form_lines():
    body = "Type: <b>Bug</b>\n\nThe terminal closes\n\nVS Code version: Code 1.113.0\nOS version: Linux x64"
    assert own_words(body) == "The terminal closes"


def test_hide_people():
    text = hide_people(r"Ask @anna or mail a.b@c.com, see C:\Users\John\log and /home/anna/log, uses @types/node")
    for private in ("anna", "John", "a.b@c.com"):
        assert private not in text
    assert "@types/node" in text


def test_the_gate():
    assert worth_reading("mgt.clearMarks is not a function", None)
    assert worth_reading("Error", "The terminal closes when I open it")
    assert not worth_reading("Hi", "")
    assert not worth_reading("[testplan-item] Auto-expand chat terminal output", "Complexity: 3")
    assert not worth_reading("A nice idea for the editor", "Type: <b>Feature Request</b>")
