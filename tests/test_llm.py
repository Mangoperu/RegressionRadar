import pytest

from radar import llm


class FakeModel:
    def __init__(self, *answers):
        self.answers = list(answers)

    def invoke(self, prompt):
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return type("Reply", (), {"text": answer})()


@pytest.fixture(autouse=True)
def no_waiting_and_no_real_cache(monkeypatch, tmp_path):
    monkeypatch.setattr(llm.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(llm, "cache_file", tmp_path / "cache.json")
    monkeypatch.setattr(llm, "cache", {})


def test_waits_when_we_are_too_fast(monkeypatch):
    monkeypatch.setattr(llm, "model", FakeModel(RuntimeError("429 RESOURCE_EXHAUSTED PerMinute"), "hello"))
    assert llm.ask("hi") == "hello"


def test_waits_when_gemini_is_busy(monkeypatch):
    monkeypatch.setattr(llm, "model", FakeModel(RuntimeError("503 UNAVAILABLE"), "hello"))
    assert llm.ask("hi") == "hello"


def test_the_daily_limit_stops_at_once(monkeypatch):
    monkeypatch.setattr(llm, "model", FakeModel(RuntimeError("429 RESOURCE_EXHAUSTED PerDay"), "hello"))
    with pytest.raises(RuntimeError):
        llm.ask("hi")


def test_the_same_question_is_asked_once(monkeypatch):
    monkeypatch.setattr(llm, "model", FakeModel("hello"))
    assert llm.ask("hi") == llm.ask("hi") == "hello"
