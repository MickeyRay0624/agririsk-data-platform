"""A descriptive prior-only reference model, not a calibrated disaster model."""

import numpy as np

from agririsk.domain.schemas import Availability, EvidenceKind, YieldEstimate, YieldPoint


def estimate_shortfall(
    history: tuple[YieldPoint, ...],
    target_year: int,
    target_yield: float | None,
    evidence_kind: EvidenceKind,
) -> YieldEstimate:
    common = {
        "target_year": target_year,
        "observed_yield_t_ha": target_yield,
        "evidence_kind": (
            EvidenceKind.SYNTHETIC
            if evidence_kind == EvidenceKind.SYNTHETIC
            else EvidenceKind.MODEL_ESTIMATE
        ),
    }
    if len({point.year for point in history}) != len(history):
        raise ValueError("Duplicate annual yield observations")
    if target_yield is None or not np.isfinite(target_yield) or target_yield < 0:
        # Never include a NaN in a JSON contract.
        common["observed_yield_t_ha"] = None
        return YieldEstimate(
            **common, status=Availability.UNAVAILABLE, reason="Target yield is unavailable"
        )
    prior = sorted(
        (
            point
            for point in history
            if target_year - 10 <= point.year < target_year
            and point.status == Availability.AVAILABLE
            and point.value_t_ha is not None
            and np.isfinite(point.value_t_ha)
            and point.value_t_ha >= 0
        ),
        key=lambda point: point.year,
    )
    if len(prior) < 8:
        return YieldEstimate(
            **common,
            status=Availability.UNAVAILABLE,
            reason="Reference requires eight valid years in the prior ten calendar years",
            training_years=tuple(point.year for point in prior),
        )
    years = np.array([point.year for point in prior], dtype=float)
    values = np.array([point.value_t_ha for point in prior], dtype=float)
    center = float(years.mean())
    design = np.column_stack([np.ones(len(years)), years - center])
    alpha, beta = np.linalg.lstsq(design, values, rcond=None)[0]
    reference = float(alpha + beta * (target_year - center))
    provenance = {
        "training_years": tuple(point.year for point in prior),
        "training_observation_ids": tuple(
            obs_id for point in prior for obs_id in point.input_observation_ids
        ),
    }
    if not np.isfinite(reference) or reference <= 0:
        return YieldEstimate(
            **common,
            **provenance,
            status=Availability.UNAVAILABLE,
            reason="Reference yield is nonpositive or nonfinite",
        )
    alternate_values = [
        point.value_t_ha for point in prior if target_year - 5 <= point.year < target_year
    ]
    alternate = float(np.median(alternate_values)) if len(alternate_values) >= 4 else None
    if alternate is not None and alternate <= 0:
        alternate = None
    average = float(values.mean())
    cv = float(values.std(ddof=1) / average) if average > 0 else None
    signed = (reference - target_yield) / reference
    return YieldEstimate(
        **common,
        **provenance,
        status=Availability.AVAILABLE,
        reference_yield_t_ha=reference,
        yield_shortfall_fraction=max(0.0, signed),
        signed_gap_fraction=signed,
        alternate_reference_t_ha=alternate,
        alternate_shortfall_fraction=(
            max(0.0, (alternate - target_yield) / alternate) if alternate else None
        ),
        historical_yield_cv=cv,
        trend_slope_t_ha_per_year=float(beta),
    )


def rainfall_anomaly(
    annual_totals: dict[int, float], target_year: int
) -> tuple[float | None, tuple[int, ...]]:
    normal_years = tuple(
        sorted(
            year
            for year, value in annual_totals.items()
            if target_year - 20 <= year < target_year and np.isfinite(value) and value >= 0
        )
    )
    if target_year not in annual_totals or len(normal_years) < 15:
        return None, normal_years
    target = annual_totals[target_year]
    if not np.isfinite(target) or target < 0:
        return None, normal_years
    values = np.array([annual_totals[year] for year in normal_years])
    deviation = float(values.std(ddof=1))
    if deviation <= 0:
        return None, normal_years
    return float((target - values.mean()) / deviation), normal_years
