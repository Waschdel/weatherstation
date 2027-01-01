"""Precipitation amounts derived from an ever-increasing counter."""

from datetime import datetime, timedelta
from typing import Any

RATE_WINDOW = timedelta(hours=1).total_seconds()
GLITCH_WINDOW = timedelta(hours=1).total_seconds()
MAX_PLAUSIBLE_STEP = 10.0


class PrecipitationTracker:
    """
    Turns counter readings into amounts per hour, day and week.

    Amounts are in mm. Every time is passed in as local time, whose date decides where a day
    and a week begin.
    """

    def __init__(self, dry_after: float) -> None:
        """Set up without any reading; `dry_after` is in seconds."""
        self._dry_after = dry_after
        self._counter: float | None = None
        self._before_drop: float | None = None
        self._dropped_at = 0.0
        self._last_seen: float | None = None
        self._interrupted = False
        self._increments: list[tuple[float, float]] = []
        self._last_increase: float | None = None
        self._day: str | None = None
        self._week: str | None = None
        self.today = 0.0
        self.yesterday: float | None = None
        self.this_week = 0.0

    @property
    def started(self) -> bool:
        """Whether the counter has been read at least once."""
        return self._counter is not None

    def interrupt(self) -> None:
        """Note that the counter is not being watched, so the next increase has no known time."""
        self._interrupted = True

    def advance(self, now: datetime) -> None:
        """Start a new day or week when one has begun, and forget increments older than the rate window."""
        day = now.date()
        week = day - timedelta(days=day.weekday())
        if self._day != day.isoformat():
            watched_yesterday = self.started and self._day == (day - timedelta(days=1)).isoformat()
            self.yesterday = self.today if watched_yesterday else None
            self._day = day.isoformat()
            self.today = 0.0
        if self._week != week.isoformat():
            self._week = week.isoformat()
            self.this_week = 0.0
        start = now.timestamp() - RATE_WINDOW
        self._increments = [increment for increment in self._increments if increment[0] > start]

    def read(self, now: datetime, counter: float) -> None:
        """Take in a counter reading."""
        self.advance(now)
        time = now.timestamp()
        amount = self._amount(time, counter)
        if amount > 0:
            self.today += amount
            self.this_week += amount
            if not self._interrupted or (self._last_seen is not None and time - self._last_seen < RATE_WINDOW):
                self._increments.append((time, amount))
            if not self._interrupted:
                self._last_increase = time
        self._interrupted = False
        self._last_seen = time

    def rate(self) -> float:
        """
        Sum up the last hour.

        Returns:
            The amount in mm, which over one hour equals mm/h.

        """
        return sum(amount for _, amount in self._increments)

    def is_active(self, now: datetime) -> bool:
        """
        Tell whether the counter rose recently.

        Returns:
            True until the counter has not risen for the configured time.

        """
        return self._last_increase is not None and now.timestamp() - self._last_increase < self._dry_after

    def _amount(self, time: float, counter: float) -> float:
        """
        Compare a reading with the previous one.

        A drop is a restarted counter and counts as no precipitation. When the old level is back in a
        single step, the drop was a glitch and only the rise above that level counts. After an hour
        that takes a step too large for precipitation: a gauge restarted from a low total soon
        passes its old level for real.

        Returns:
            The precipitation since the previous reading in mm.

        """
        previous = self._counter
        self._counter = counter
        if previous is None:
            return 0.0
        if counter < previous:
            if self._before_drop is None:
                self._before_drop = previous
                self._dropped_at = time
            return 0.0
        if counter == previous:
            return 0.0
        before_drop, self._before_drop = self._before_drop, None
        amount = counter - previous
        is_glitch = time - self._dropped_at < GLITCH_WINDOW or amount > MAX_PLAUSIBLE_STEP
        if before_drop is not None and counter >= before_drop and is_glitch:
            return counter - before_drop
        return amount

    def dump(self) -> dict[str, Any]:
        """
        Export the state for storage.

        Returns:
            A JSON-serializable dict for `load`.

        """
        return {
            "counter": self._counter,
            "before_drop": self._before_drop,
            "dropped_at": self._dropped_at,
            "last_seen": self._last_seen,
            "increments": list(self._increments),
            "last_increase": self._last_increase,
            "day": self._day,
            "week": self._week,
            "today": self.today,
            "yesterday": self.yesterday,
            "this_week": self.this_week,
        }

    def load(self, stored: dict[str, Any]) -> None:
        """Restore a state exported by `dump`; the time in between counts as an interruption."""
        self._counter = stored["counter"]
        self._before_drop = stored["before_drop"]
        self._dropped_at = stored.get("dropped_at", 0.0)
        self._last_seen = stored["last_seen"]
        self._increments = [(time, amount) for time, amount in stored["increments"]]
        self._last_increase = stored["last_increase"]
        self._day = stored["day"]
        self._week = stored["week"]
        self.today = stored["today"]
        self.yesterday = stored.get("yesterday")
        self.this_week = stored["this_week"]
        self._interrupted = True
