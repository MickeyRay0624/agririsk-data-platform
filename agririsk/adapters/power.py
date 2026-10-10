"""Normalize verified daily series; live NASA POWER retrieval is a follow-up task."""

from datetime import datetime
from decimal import Decimal

from agririsk.domain.metrics import DailyWeather


def normalize_verified_series(
    precipitation: dict[str, float | int | None],
    temperature: dict[str, float | int | None],
    *,
    precipitation_unit: str,
    temperature_unit: str,
    missing_value: Decimal,
) -> tuple[DailyWeather, ...]:
    """Units and fill value must be taken from verified source metadata, not inferred."""
    if precipitation_unit not in ("mm/day", "mm") or temperature_unit not in ("degC", "C"):
        raise ValueError("Verify parameter definitions and convert unsupported weather units first")

    def value(raw):
        if raw is None:
            return None
        decimal = Decimal(str(raw))
        if decimal == missing_value:
            return None
        if not decimal.is_finite():
            raise ValueError("Nonfinite weather value")
        return decimal

    rows = []
    for key in sorted(set(precipitation) | set(temperature)):
        day = datetime.strptime(key, "%Y%m%d").date()
        rain = value(precipitation.get(key))
        if rain is not None and rain < 0:
            raise ValueError("Negative precipitation requires source review")
        rows.append(DailyWeather(day, rain, value(temperature.get(key))))
    return tuple(rows)
