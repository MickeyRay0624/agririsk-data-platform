"""Pure calculations. Missing data remains missing; zero remains a real value."""

import calendar
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from statistics import mean

from agririsk.domain.schemas import (
    Availability,
    DataStatus,
    Metric,
    Observation,
    ReviewStatus,
)


class DimensionMismatch(ValueError):
    """A seemingly valid ratio would join incompatible observations."""


@dataclass(frozen=True)
class MetricResult:
    value: Decimal | None
    status: Availability
    reason: str | None
    input_observation_ids: tuple[str, ...]


def observed_yield(production: Observation | None, area: Observation | None) -> MetricResult:
    ids = tuple(record.observation_id for record in (production, area) if record is not None)

    def unavailable(reason: str) -> MetricResult:
        return MetricResult(None, Availability.UNAVAILABLE, reason, ids)

    if production is None or area is None:
        return unavailable("Matched production and harvested-area inputs are missing")
    if production.metric != Metric.PRODUCTION or area.metric != Metric.HARVESTED_AREA:
        raise DimensionMismatch("Expected production and harvested area")
    if production.semantic_key()[1:] != area.semantic_key()[1:]:
        raise DimensionMismatch("Production and area have different reporting dimensions")
    if production.evidence_kind != area.evidence_kind:
        raise DimensionMismatch("Synthetic and source-reported evidence cannot be mixed")
    for record in (production, area):
        if record.review_status != ReviewStatus.ACCEPTED or record.data_status != DataStatus.VALID:
            return unavailable("Inputs are missing, invalid, conflicting or unreviewed")
        if record.period_type != "annual" or not record.is_complete_period:
            return unavailable("A complete annual period is required")
    if production.value is None or area.value is None:
        return unavailable("Input values are missing")
    if production.value < 0:
        return unavailable("Production is negative")
    if area.value <= 0:
        return unavailable("Harvested area must be positive")
    return MetricResult(production.value / area.value, Availability.AVAILABLE, None, ids)


@dataclass(frozen=True)
class DailyWeather:
    day: date
    precipitation_mm: Decimal | None
    temperature_c: Decimal | None


@dataclass(frozen=True)
class AnnualWeather:
    year: int
    expected_days: int
    precipitation_valid_days: int
    temperature_valid_days: int
    precipitation_partial_total_mm: Decimal | None
    complete_precipitation_mm: Decimal | None
    mean_temperature_c: Decimal | None


def summarize_daily_weather(rows: tuple[DailyWeather, ...], year: int) -> AnnualWeather:
    selected = [row for row in rows if row.day.year == year]
    if len({row.day for row in selected}) != len(selected):
        raise ValueError("Duplicate daily weather observations")
    rain = [row.precipitation_mm for row in selected if row.precipitation_mm is not None]
    temperatures = [row.temperature_c for row in selected if row.temperature_c is not None]
    if any(not value.is_finite() or value < 0 for value in rain):
        raise ValueError("Precipitation must be finite and nonnegative")
    if any(not value.is_finite() for value in temperatures):
        raise ValueError("Temperature must be finite")
    expected = 366 if calendar.isleap(year) else 365
    partial_total = sum(rain, Decimal(0)) if rain else None
    return AnnualWeather(
        year=year,
        expected_days=expected,
        precipitation_valid_days=len(rain),
        temperature_valid_days=len(temperatures),
        precipitation_partial_total_mm=partial_total,
        complete_precipitation_mm=partial_total if len(rain) == expected else None,
        mean_temperature_c=mean(temperatures) if len(temperatures) / expected >= 0.95 else None,
    )
