from datetime import date, timedelta
from decimal import Decimal

import pytest

from agririsk.domain.metrics import (
    DailyWeather,
    DimensionMismatch,
    observed_yield,
    summarize_daily_weather,
)
from agririsk.domain.schemas import Availability, Metric


def test_yield_uses_matched_production_and_area(observation_factory):
    production = observation_factory()
    area = observation_factory(Metric.HARVESTED_AREA, Decimal(100000))
    result = observed_yield(production, area)
    assert result.value == Decimal("4.0")
    assert result.input_observation_ids == (production.observation_id, area.observation_id)


@pytest.mark.parametrize("value,expected", [(Decimal(0), Decimal(0)), (None, None)])
def test_zero_and_missing_production_are_distinct(observation_factory, value, expected):
    result = observed_yield(
        observation_factory(value=value),
        observation_factory(Metric.HARVESTED_AREA, Decimal(100000)),
    )
    assert result.value == expected
    assert (result.status == Availability.AVAILABLE) == (value is not None)


@pytest.mark.parametrize("value", [Decimal(0), Decimal(-1), None])
def test_invalid_area_blocks_yield(observation_factory, value):
    result = observed_yield(
        observation_factory(), observation_factory(Metric.HARVESTED_AREA, value)
    )
    assert result.value is None
    assert result.status == Availability.UNAVAILABLE
    assert result.reason


def test_mismatched_ecosystems_cannot_be_joined(observation_factory):
    with pytest.raises(DimensionMismatch):
        observed_yield(
            observation_factory(),
            observation_factory(Metric.HARVESTED_AREA, Decimal(100000), ecosystem="irrigated"),
        )


def test_incomplete_year_is_not_eligible(observation_factory):
    result = observed_yield(
        observation_factory(is_complete_period=False),
        observation_factory(Metric.HARVESTED_AREA, Decimal(100000)),
    )
    assert result.status == Availability.UNAVAILABLE


def test_leap_year_rainfall_requires_every_day():
    rows = tuple(
        DailyWeather(date(2020, 1, 1) + timedelta(days=i), Decimal(1), Decimal(26))
        for i in range(366)
    )
    complete = summarize_daily_weather(rows, 2020)
    partial = summarize_daily_weather(
        tuple(row for row in rows if row.day != date(2020, 2, 29)), 2020
    )
    assert complete.complete_precipitation_mm == Decimal(366)
    assert partial.expected_days == 366
    assert partial.precipitation_partial_total_mm == Decimal(365)
    assert partial.complete_precipitation_mm is None
    assert partial.mean_temperature_c == Decimal(26)


def test_temperature_coverage_threshold_is_enforced():
    rows = tuple(
        DailyWeather(date(2021, 1, 1) + timedelta(days=i), Decimal(0), Decimal(26))
        for i in range(346)
    )
    result = summarize_daily_weather(rows, 2021)
    assert result.mean_temperature_c is None
    assert result.precipitation_partial_total_mm == Decimal(0)


def test_duplicate_weather_day_is_rejected():
    row = DailyWeather(date(2021, 1, 1), Decimal(1), Decimal(26))
    with pytest.raises(ValueError, match="Duplicate"):
        summarize_daily_weather((row, row), 2021)
