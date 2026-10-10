import pytest

from agririsk.domain.schemas import Availability, EvidenceKind, YieldPoint
from agririsk.services.estimation import estimate_shortfall, rainfall_anomaly


def points(years=range(2013, 2023)):
    return tuple(
        YieldPoint(
            year=year,
            value_t_ha=4.0 + 0.1 * (year - 2013),
            status=Availability.AVAILABLE,
            input_observation_ids=(f"test:{year}",),
        )
        for year in years
    )


def test_independent_worked_example():
    result = estimate_shortfall(points(), 2023, 4.0, EvidenceKind.SYNTHETIC)
    assert result.reference_yield_t_ha == pytest.approx(5.0)
    assert result.yield_shortfall_fraction == pytest.approx(0.2)
    assert len(result.training_years) == 10


def test_estimate_from_public_inputs_is_not_source_reported():
    result = estimate_shortfall(points(), 2023, 4.0, EvidenceKind.SOURCE_REPORTED)
    assert result.evidence_kind == EvidenceKind.MODEL_ESTIMATE


def test_reference_cannot_see_target_or_future_yields():
    original = estimate_shortfall(points(), 2023, 4.0, EvidenceKind.SYNTHETIC)
    future = tuple(
        YieldPoint(
            year=year,
            value_t_ha=9000.0,
            status=Availability.AVAILABLE,
            input_observation_ids=(f"future:{year}",),
        )
        for year in (2023, 2024, 2025)
    )
    changed = estimate_shortfall(points() + future, 2023, 6.0, EvidenceKind.SYNTHETIC)
    assert changed.reference_yield_t_ha == original.reference_yield_t_ha
    assert changed.training_observation_ids == original.training_observation_ids
    assert changed.yield_shortfall_fraction == 0
    assert changed.signed_gap_fraction < 0


def test_reference_requires_eight_prior_years():
    result = estimate_shortfall(points(range(2016, 2023)), 2023, 4.0, EvidenceKind.SYNTHETIC)
    assert result.status == Availability.UNAVAILABLE
    assert result.reference_yield_t_ha is None
    assert result.observed_yield_t_ha == 4.0


def test_nonpositive_reference_does_not_produce_a_percentage():
    zeros = tuple(point.model_copy(update={"value_t_ha": 0.0}) for point in points())
    result = estimate_shortfall(zeros, 2023, 0.0, EvidenceKind.SYNTHETIC)
    assert result.status == Availability.UNAVAILABLE
    assert result.yield_shortfall_fraction is None


def test_rainfall_normal_is_prior_only_and_requires_coverage():
    totals = {year: float(1000 + (year - 2003) * 10) for year in range(2003, 2024)}
    anomaly, years = rainfall_anomaly(totals, 2023)
    changed, changed_years = rainfall_anomaly(totals | {2024: 999999.0}, 2023)
    assert anomaly == changed
    assert years == changed_years
    assert max(years) == 2022
    assert rainfall_anomaly({2023: 2000.0}, 2023)[0] is None
