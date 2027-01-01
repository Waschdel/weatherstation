"""The weather station: current readings plus everything computed from them."""

from collections.abc import Iterable, Mapping
from datetime import UTC, datetime, timedelta
from itertools import pairwise
from typing import Any

from .formulas import apparent_temperature, compass_point
from .history import RollingExtremes, RollingMean, SampledHistory
from .model import Source, WeatherData
from .precipitation import PrecipitationTracker

EXTREMES_WINDOW = timedelta(hours=24).total_seconds()
# Long enough to dampen a single outlier, short enough for a gust to be felt.
WIND_MEAN_WINDOW = timedelta(minutes=2).total_seconds()
MAX_PRESSURE_HOURS = 24
HISTORY_STEP = timedelta(minutes=5)
PRESSURE_MAX_GAP = timedelta(minutes=30).total_seconds()


class WeatherStation:
    """Combines the readings of all sources into one snapshot."""

    def __init__(self, pressure_hours: float, dry_after: timedelta) -> None:
        """
        Set up a station without readings.

        Args:
            pressure_hours: Period of the pressure change.
            dry_after: How long the counter has to stand still until the precipitation is over.

        """
        self._pressure_period = timedelta(hours=pressure_hours).total_seconds()
        self._readings: dict[Source, float] = {}
        self._extremes = RollingExtremes(EXTREMES_WINDOW)
        self._pressure = SampledHistory(
            timedelta(hours=MAX_PRESSURE_HOURS).total_seconds(), HISTORY_STEP.total_seconds(), PRESSURE_MAX_GAP
        )
        self._wind = RollingMean(WIND_MEAN_WINDOW)
        self._precipitation = PrecipitationTracker(dry_after.total_seconds())

    def update(self, source: Source, value: float | None, now: datetime) -> None:
        """Take in a new reading, or None while the source has none."""
        if value is None:
            self._readings.pop(source, None)
            if source is Source.PRECIPITATION:
                self._precipitation.interrupt()
            elif source is Source.WIND_SPEED:
                self._wind.clear()
            return
        self._readings[source] = value
        self._record(source, value, now)

    def advance(self, now: datetime) -> None:
        """Let time pass: readings that did not change still hold."""
        self._precipitation.advance(now)
        for source, value in self._readings.items():
            self._record(source, value, now)

    def replay(self, source: Source, readings: Iterable[tuple[datetime, float | None]], end: datetime) -> None:
        """
        Take in past readings of one source, as if it had been watched all along.

        Args:
            source: The source the readings belong to, without any history yet.
            readings: Times and values in order; None marks times without a value.
            end: Until when the last reading held.

        """
        for (time, value), (until, _) in pairwise([*readings, (end, None)]):
            self.update(source, value, time)
            if value is None:
                continue
            # Local time repeats or skips an hour when the clocks change, UTC does not.
            held = time.astimezone(UTC) + HISTORY_STEP
            while held < until.astimezone(UTC):
                self._record(source, value, held.astimezone(end.tzinfo))
                held += HISTORY_STEP
            # The pressure history is thinned: a sample here would displace the next reading.
            if source is not Source.PRESSURE:
                self._record(source, value, until)

    def _record(self, source: Source, value: float, now: datetime) -> None:
        match source:
            case Source.TEMPERATURE:
                self._extremes.add(now.timestamp(), value)
            case Source.PRESSURE:
                self._pressure.add(now.timestamp(), value)
            case Source.PRECIPITATION:
                self._precipitation.read(now, value)
            case Source.WIND_SPEED:
                self._wind.add(now.timestamp(), value)

    def snapshot(self, now: datetime, display_units: Mapping[Source, str]) -> WeatherData:
        """
        Compute every value for the given moment.

        Returns:
            The data the entities read.

        """
        temperature = self._readings.get(Source.TEMPERATURE)
        humidity = self._readings.get(Source.HUMIDITY)
        pressure = self._readings.get(Source.PRESSURE)
        counter = self._readings.get(Source.PRECIPITATION)
        wind_speed = self._readings.get(Source.WIND_SPEED)
        wind_direction = self._readings.get(Source.WIND_DIRECTION)

        apparent = None
        mean_wind_speed = self._wind.mean(now.timestamp())
        if temperature is not None and humidity is not None and mean_wind_speed is not None:
            apparent = apparent_temperature(temperature, humidity, mean_wind_speed)

        yesterday = self._precipitation.yesterday
        earlier = self._pressure.value_at(now.timestamp() - self._pressure_period)
        minimum, maximum = self._extremes.extremes(now.timestamp()) or (None, None)

        return WeatherData(
            temperature=temperature,
            humidity=humidity,
            pressure=pressure,
            precipitation=counter,
            wind_speed=wind_speed,
            wind_direction=wind_direction,
            apparent_temperature=apparent,
            temperature_min=minimum,
            temperature_max=maximum,
            pressure_change=None if pressure is None or earlier is None else round(pressure - earlier, 2),
            precipitation_rate=None if counter is None else round(self._precipitation.rate(), 3),
            precipitation_today=round(self._precipitation.today, 3) if self._precipitation.started else None,
            precipitation_yesterday=None if yesterday is None else round(yesterday, 3),
            precipitation_week=round(self._precipitation.this_week, 3) if self._precipitation.started else None,
            precipitation_active=None if counter is None else self._precipitation.is_active(now),
            wind_direction_name=None if wind_direction is None else compass_point(wind_direction),
            display_units=dict(display_units),
        )

    def dump(self) -> dict[Source, Any]:
        """
        Export the histories, keyed by the source they were built from.

        Returns:
            A JSON-serializable dict for `load`.

        """
        return {
            Source.TEMPERATURE: self._extremes.dump(),
            Source.PRESSURE: self._pressure.dump(),
            Source.PRECIPITATION: self._precipitation.dump(),
        }

    def load(self, stored: Mapping[str, Any]) -> None:
        """Restore the histories exported by `dump`; a missing source starts empty."""
        if (extremes := stored.get(Source.TEMPERATURE)) is not None:
            self._extremes.load(extremes)
        if (pressure := stored.get(Source.PRESSURE)) is not None:
            self._pressure.load(pressure)
        if (precipitation := stored.get(Source.PRECIPITATION)) is not None:
            self._precipitation.load(precipitation)
