"""The stall window: how long a session has gone without growth, and when that becomes a case for the judge.

Growth is what the run's stall mode counts (arena/run.py `progress_count`): any progress event of the Referee
(`progress`, ruleset v1) or its growth events (`production`: a milestone, or a first recipe or item near the tier
frontier; referee/production.py). With the judge on, a quiet window is only a candidate: it is looked at between
episodes (the game is paused there anyway), and an episode that runs on well past the window is wrapped up first so
that the judge does not wait for ever. With the judge off, a quiet window ends the run at once, as before.
"""

from __future__ import annotations

from datetime import datetime, timezone

BACKSTOP_S = 30 * 60  # an episode still running this long after the window closed is wrapped up for the judge


class Stall:
    def __init__(self, stall_s: float, judge: bool, count: int, now_active: float):
        self.stall_s = stall_s
        self.judge = judge
        self.seen = count
        self.since = now_active
        self.since_wall = datetime.now(timezone.utc)

    def observe(self, count: int, now_active: float) -> bool:
        """A new count of growth events; True if it grew (the window starts again)."""
        if count == self.seen:
            return False
        self.seen = count
        self.reset(now_active)
        return True

    def reset(self, now_active: float):
        self.since = now_active
        self.since_wall = datetime.now(timezone.utc)

    def quiet(self, now_active: float) -> float:
        """Active seconds since the last growth."""
        return max(0.0, now_active - self.since)

    def due(self, now_active: float) -> bool:
        return self.quiet(now_active) >= self.stall_s

    def during_episode(self, now_active: float) -> str | None:
        """The stop reason for a running episode, if any: "stalled" (no judge), "stall_check" (the judge's turn)."""
        if not self.due(now_active):
            return None
        if not self.judge:
            return "stalled"
        return "stall_check" if self.quiet(now_active) >= self.stall_s + BACKSTOP_S else None

    def after(self, verdict: str, now_active: float) -> bool:
        """The judge's verdict on a candidate: True ends the run as stalled; growth or unclear start a new window."""
        if verdict == "no_growth":
            return True
        self.reset(now_active)
        return False
