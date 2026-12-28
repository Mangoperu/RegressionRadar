"""The Grouper: joins new reports about the same problem, one report at a time."""
from dataclasses import dataclass, field

import numpy as np

USUAL_DAYS = 14  # we compare with the two weeks before


@dataclass
class Report:
    number: int
    hours: float        # when it was opened, as a number of hours
    text: str           # title and the first words (see short_text)
    vector: np.ndarray  # the same text as numbers


@dataclass
class Problem:
    """A group that Gemini confirmed: all its reports are about one specific problem."""
    name: str
    reports: list = field(default_factory=list)
    raised: float = 0.0  # when the alarm was raised, in hours


class Grouper:
    """Reads reports in the order they arrived. It never sees a later report."""

    def __init__(self, confirm, same_name=str.__eq__, link=0.91, join=0.93, need=4, window=48, faster=6, fresh=6, most=20, remember=24 * 14):
        self.confirm = confirm    # asks which reports are really the same problem
        self.same_name = same_name  # are these two names the same problem?
        self.join = join          # how similar a report must be to join an open problem
        self.link = link          # how similar two reports must be
        self.need = need          # how many reports make a group
        self.window = window      # within how many hours
        self.faster = faster      # how many times faster than usual they must arrive
        self.fresh = fresh        # ask Gemini again only after this many unseen reports
        self.most = most          # the most reports we show Gemini at once
        self.remember = remember  # how long a problem stays open without a new report
        self.past = []            # reports of the last days, to know what is usual
        self.first = None         # when we started reading
        self.problems = []
        self.asked = set()        # reports that Gemini has already looked at

    def add(self, report):
        """Add one report. Returns a new Problem when a group is confirmed, otherwise None."""
        self.first = report.hours if self.first is None else self.first
        self.past = [r for r in self.past if report.hours - r.hours <= self.window + USUAL_DAYS * 24]
        self.problems = [p for p in self.problems if report.hours - p.reports[-1].hours <= self.remember]
        if any(r.text == report.text and report.hours - r.hours <= 0.5 for r in self.past):
            return None  # the same text again within half an hour is one person, not two
        earlier, self.past = self.past, self.past + [report]

        known = self.find_problem(report)
        if known:
            known.reports.append(report)
            return None

        similar = self.most_similar(report, earlier)
        now = [r for r in similar if report.hours - r.hours <= self.window]
        if len(now) + 1 < self.need or len(now) + 1 < self.faster * self.usual(report, len(similar) - len(now)):
            return None

        taken = {r.number for p in self.problems for r in p.reports}
        now = [r for r in now if r.number not in taken][: self.most - 1]
        fresh = [r for r in now + [report] if r.number not in self.asked]
        if len(now) + 1 < self.need or len(fresh) < self.fresh:  # Gemini has seen most of these
            return None

        candidates = sorted(now + [report], key=lambda r: r.hours)
        self.asked.update(r.number for r in candidates)
        name, numbers = self.confirm(candidates)
        confirmed = [r for r in candidates if r.number in numbers]
        if len(confirmed) < self.need:
            return None
        known = next((p for p in self.problems if self.same_name(p.name, name)), None)
        if known:  # other words for a problem that already raised an alarm
            known.reports.extend(confirmed)
            return None
        problem = Problem(name, confirmed, raised=report.hours)
        self.problems.append(problem)
        return problem

    def most_similar(self, report, others):
        """All reports that are similar enough, the best first."""
        if not others:
            return []
        scores = np.array([r.vector for r in others]) @ report.vector
        return [others[i] for i in np.argsort(-scores) if scores[i] >= self.link]

    def usual(self, report, similar_before):
        """How many reports like this one normally arrive in one window."""
        days = min(USUAL_DAYS, (report.hours - self.first - self.window) / 24)
        return similar_before / days * self.window / 24 if days >= 3 else 0

    def find_problem(self, report):
        """An open problem that this report belongs to.

        It must be similar to at least half of the reports that Gemini confirmed.
        One similar report isn't enough: A can look like B, and B like C, while A and C
        are different bugs. That is how one giant wrong group would start.
        """
        best, best_score = None, 0
        for problem in self.problems:
            core = np.array([r.vector for r in problem.reports[: self.most]])
            score = float(np.median(core @ report.vector))
            if score >= self.join and score > best_score:
                best, best_score = problem, score
        return best
