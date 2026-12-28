import numpy as np

from radar.group import Grouper, Report


def report(number, hours, *vector):
    vector = np.array(vector, dtype=float)
    return Report(number, hours, f"report {number}", vector / np.linalg.norm(vector))


def yes_to_all(reports):
    return "a problem", [r.number for r in reports]


def make(confirm, **settings):
    return Grouper(confirm, **({"link": 0.9, "join": 0.9, "window": 24, "fresh": 2} | settings))


def feed(grouper, reports):
    return [problem for r in reports if (problem := grouper.add(r))]


def test_alarm_at_the_fourth_similar_report():
    alarms = feed(make(yes_to_all), [report(n, n, 1, 0) for n in range(1, 7)])
    assert len(alarms) == 1
    assert alarms[0].raised == 4
    assert [r.number for r in alarms[0].reports] == [1, 2, 3, 4, 5, 6]  # later ones join


def test_no_alarm_when_reports_are_different_or_far_apart():
    assert not feed(make(yes_to_all), [report(1, 1, 1, 0), report(2, 2, 0, 1), report(3, 3, 1, 0), report(4, 4, 0, 1)])
    assert not feed(make(yes_to_all), [report(n, n * 30, 1, 0) for n in range(1, 7)])


def test_no_alarm_when_gemini_says_no():
    assert not feed(make(lambda reports: ("", [])), [report(n, n, 1, 0) for n in range(1, 9)])


def test_no_chaining():
    """B looks like A, and C looks like B, but C must not join the group of A."""
    grouper = make(yes_to_all)
    feed(grouper, [report(n, 1, 1, 0) for n in range(1, 5)])
    grouper.add(report(5, 2, 1, 0.45))   # similar to A (0.91)
    grouper.add(report(6, 3, 1, 1.0))    # similar to 5 (0.95), not to A (0.71)
    assert [r.number for r in grouper.problems[0].reports] == [1, 2, 3, 4, 5]


def test_gemini_never_sees_a_later_report():
    seen = []

    def confirm(reports):
        seen.append([r.number for r in reports])
        return "", []

    feed(make(confirm), [report(n, n, 1, 0) for n in range(1, 12)])
    assert all(numbers == sorted(numbers) for numbers in seen)
    assert seen[0] == [1, 2, 3, 4]


def test_a_daily_complaint_is_not_an_alarm():
    """Four reports a day are normal here, so four more are no surprise. Forty are."""
    grouper = make(yes_to_all, faster=6)
    grouper.confirm = lambda reports: ("", [])
    feed(grouper, [report(n, n * 6, 1, 0) for n in range(1, 80)])
    grouper.confirm = yes_to_all
    assert not feed(grouper, [report(100 + n, 480 + n / 10, 1, 0) for n in range(4)])
    assert feed(grouper, [report(200 + n, 481 + n / 100, 1, 0) for n in range(40)])


def test_the_same_text_posted_again_counts_once():
    reports = [report(n, n / 60, 1, 0) for n in range(1, 9)]
    for r in reports:
        r.text = "All Claude Models Crash"
    assert not feed(make(yes_to_all), reports)


def test_a_second_group_with_the_same_name_is_not_a_new_alarm():
    grouper = make(yes_to_all, join=2)  # nobody can join, so a second group forms
    assert len(feed(grouper, [report(n, n, 1, 0) for n in range(1, 9)])) == 1
    assert len(grouper.problems[0].reports) == 8
