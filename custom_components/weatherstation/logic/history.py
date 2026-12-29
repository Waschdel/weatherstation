"""Rolling histories. Times are Unix timestamps in seconds, passed in by the caller."""

from bisect import bisect_right
from collections.abc import Iterable

type Sample = tuple[float, float]


class RollingExtremes:
    """
    Minimum and maximum over a sliding window.

    Keeps only samples that can still become an extreme, so memory stays small however often a
    source reports. A value that stays constant has to be added again now and then.
    """

    def __init__(self, window: float) -> None:
        """Set up an empty window of the given length in seconds."""
        self._window = window
        self._low: list[Sample] = []
        self._high: list[Sample] = []

    def add(self, time: float, value: float) -> None:
        """Record a value."""
        while self._low and self._low[-1][1] >= value:
            self._low.pop()
        self._low.append((time, value))
        while self._high and self._high[-1][1] <= value:
            self._high.pop()
        self._high.append((time, value))

    def extremes(self, time: float) -> tuple[float, float] | None:
        """
        Drop expired samples and read the window.

        Returns:
            The minimum and maximum, or None while the window holds no sample.

        """
        start = time - self._window
        self._low = [sample for sample in self._low if sample[0] >= start]
        self._high = [sample for sample in self._high if sample[0] >= start]
        if not self._low or not self._high:
            return None
        return self._low[0][1], self._high[0][1]

    def dump(self) -> dict[str, list[Sample]]:
        """
        Export the state for storage.

        Returns:
            A JSON-serializable dict for `load`.

        """
        return {"low": list(self._low), "high": list(self._high)}

    def load(self, stored: dict[str, Iterable[Iterable[float]]]) -> None:
        """Restore a state exported by `dump`."""
        self._low = _samples(stored["low"])
        self._high = _samples(stored["high"])


class SampledHistory:
    """Evenly thinned history that can tell the value at an earlier time."""

    def __init__(self, retention: float, spacing: float, max_gap: float) -> None:
        """
        Set up an empty history.

        Args:
            retention: How far back values can be read, in seconds.
            spacing: Minimum distance between two kept samples.
            max_gap: Longest hole between two samples that is still interpolated.

        """
        self._retention = retention
        self._spacing = spacing
        self._max_gap = max_gap
        self._samples: list[Sample] = []

    def add(self, time: float, value: float) -> None:
        """Record a value unless the previous sample is too recent."""
        if self._samples and time - self._samples[-1][0] < self._spacing:
            return
        self._samples.append((time, value))
        # One sample older than the retention stays, to interpolate towards its edge.
        keep_from = max(0, bisect_right(self._samples, time - self._retention, key=_time) - 1)
        del self._samples[:keep_from]

    def value_at(self, time: float) -> float | None:
        """
        Read the value at an earlier time, interpolated between its neighbours.

        Returns:
            The value, or None when the history does not cover that time.

        """
        index = bisect_right(self._samples, time, key=_time)
        if index == 0:
            return None
        before_time, before = self._samples[index - 1]
        if before_time == time:
            return before
        if index == len(self._samples):
            return before if time - before_time <= self._max_gap else None
        after_time, after = self._samples[index]
        if after_time - before_time > self._max_gap:
            return None
        return before + (after - before) * (time - before_time) / (after_time - before_time)

    def dump(self) -> list[Sample]:
        """
        Export the state for storage.

        Returns:
            A JSON-serializable list for `load`.

        """
        return list(self._samples)

    def load(self, stored: Iterable[Iterable[float]]) -> None:
        """Restore a state exported by `dump`."""
        self._samples = _samples(stored)


class RollingMean:
    """Mean over a sliding window, weighted by how long each value held."""

    def __init__(self, window: float) -> None:
        """Set up an empty window of the given length in seconds."""
        self._window = window
        self._samples: list[Sample] = []

    def add(self, time: float, value: float) -> None:
        """Record a value that holds from now on."""
        if self._samples and self._samples[-1][1] == value:
            return
        self._samples.append((time, value))
        # The value that held when the window began stays.
        keep_from = max(0, bisect_right(self._samples, time - self._window, key=_time) - 1)
        del self._samples[:keep_from]

    def clear(self) -> None:
        """Forget everything, so that a time without values does not count."""
        self._samples.clear()

    def mean(self, time: float) -> float | None:
        """
        Read the mean of the window that ends at the given time.

        Returns:
            The mean of the part of the window that is covered, or None without any value.

        """
        if not self._samples:
            return None
        start = time - self._window
        ends = [*(sample[0] for sample in self._samples[1:]), time]
        total = duration = 0.0
        for (begin, value), end in zip(self._samples, ends, strict=True):
            held = max(0.0, end - max(begin, start))
            total += value * held
            duration += held
        return total / duration if duration else self._samples[-1][1]


def _time(sample: Sample) -> float:
    return sample[0]


def _samples(stored: Iterable[Iterable[float]]) -> list[Sample]:
    return [(time, value) for time, value in stored]
