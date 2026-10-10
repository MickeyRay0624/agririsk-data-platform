"""Build province evidence from compatible accepted observations."""

from agririsk.domain.metrics import observed_yield
from agririsk.domain.schemas import (
    AdminLevel,
    ClimateContext,
    DataStatus,
    EvidenceKind,
    Location,
    Metric,
    ProvinceEvidence,
    ReviewStatus,
    YieldPoint,
)
from agririsk.services.estimation import estimate_shortfall, rainfall_anomaly
from agririsk.services.ingestion import ReleaseBundle


def list_locations(bundle: ReleaseBundle) -> tuple[Location, ...]:
    return tuple(
        location
        for location in bundle.records.locations
        if location.admin_level == AdminLevel.PROVINCE
    )


def get_province_evidence(
    bundle: ReleaseBundle, location_id: str, target_year: int
) -> ProvinceEvidence:
    location = next(
        (item for item in list_locations(bundle) if item.location_id == location_id), None
    )
    if location is None:
        raise ValueError("Unknown province selection")
    observations = [
        obs
        for obs in bundle.records.observations
        if obs.location_id == location_id
        and obs.crop == "palay"
        and obs.ecosystem == "total"
        and obs.period_type == "annual"
    ]
    index = {(obs.metric, obs.period_start.year): obs for obs in observations}
    if len(index) != len(observations):
        raise ValueError("Multiple annual inputs require an explicit period or sampling selection")
    yield_years = sorted(
        {
            obs.period_start.year
            for obs in observations
            if obs.metric in (Metric.PRODUCTION, Metric.HARVESTED_AREA)
        }
    )
    series = []
    for year in yield_years:
        result = observed_yield(
            index.get((Metric.PRODUCTION, year)), index.get((Metric.HARVESTED_AREA, year))
        )
        series.append(
            YieldPoint(
                year=year,
                value_t_ha=float(result.value) if result.value is not None else None,
                evidence_kind=(
                    EvidenceKind.SYNTHETIC
                    if bundle.manifest.evidence_kind == EvidenceKind.SYNTHETIC
                    else EvidenceKind.DERIVED
                ),
                status=result.status,
                reason=result.reason,
                input_observation_ids=result.input_observation_ids,
            )
        )
    series = tuple(series)
    target = next((point.value_t_ha for point in series if point.year == target_year), None)
    estimate = estimate_shortfall(series, target_year, target, bundle.manifest.evidence_kind)
    rain_totals = {
        obs.period_start.year: float(obs.value)
        for obs in observations
        if obs.metric == Metric.RAINFALL
        and obs.value is not None
        and obs.data_status == DataStatus.VALID
        and obs.review_status == ReviewStatus.ACCEPTED
        and obs.is_complete_period
    }
    anomaly, normal_years = rainfall_anomaly(rain_totals, target_year)
    temperature = index.get((Metric.TEMPERATURE, target_year))
    temp_value = (
        float(temperature.value)
        if temperature is not None
        and temperature.value is not None
        and temperature.data_status == DataStatus.VALID
        and temperature.review_status == ReviewStatus.ACCEPTED
        and temperature.is_complete_period
        else None
    )
    rainfall = index.get((Metric.RAINFALL, target_year))
    selected = tuple(obs for obs in observations if obs.period_start.year == target_year)
    return ProvinceEvidence(
        release_id=bundle.manifest.release_id,
        release_hash=bundle.release_hash,
        evidence_kind=bundle.manifest.evidence_kind,
        location=location,
        target_year=target_year,
        yield_series=series,
        estimate=estimate,
        climate=ClimateContext(
            rainfall_mm=rain_totals.get(target_year),
            mean_temperature_c=temp_value,
            rainfall_standardized_anomaly=anomaly,
            normal_years=normal_years,
            sampling_method=rainfall.sampling_method if rainfall else None,
        ),
        selected_observations=selected,
    )
