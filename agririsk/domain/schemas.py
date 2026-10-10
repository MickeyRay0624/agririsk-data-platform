"""Canonical contracts: units, grain, provenance and evidence type are explicit."""

from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, allow_inf_nan=False)


class EvidenceKind(StrEnum):
    SOURCE_REPORTED = "SOURCE_REPORTED"
    DERIVED = "DERIVED"
    MODEL_ESTIMATE = "MODEL_ESTIMATE"
    SYNTHETIC = "SYNTHETIC"


class AdminLevel(StrEnum):
    COUNTRY = "country"
    REGION = "region"
    PROVINCE = "province"
    REPORTING_OFFICE = "reporting_office"


class Metric(StrEnum):
    PRODUCTION = "production"
    HARVESTED_AREA = "harvested_area"
    RAINFALL = "annual_rainfall"
    TEMPERATURE = "annual_mean_temperature"
    CLAIMS = "reported_insurance_claims"


class Unit(StrEnum):
    TONNES = "t"
    HECTARES = "ha"
    MILLIMETRES = "mm"
    CELSIUS = "degC"
    PHP = "PHP"


METRIC_UNITS = {
    Metric.PRODUCTION: Unit.TONNES,
    Metric.HARVESTED_AREA: Unit.HECTARES,
    Metric.RAINFALL: Unit.MILLIMETRES,
    Metric.TEMPERATURE: Unit.CELSIUS,
    Metric.CLAIMS: Unit.PHP,
}


class DataStatus(StrEnum):
    VALID = "VALID"
    MISSING = "MISSING"
    INVALID = "INVALID"
    CONFLICT = "CONFLICT"


class ReviewStatus(StrEnum):
    ACCEPTED = "ACCEPTED"
    PENDING = "PENDING"
    REJECTED = "REJECTED"


class Availability(StrEnum):
    AVAILABLE = "AVAILABLE"
    UNAVAILABLE = "UNAVAILABLE"


class Location(Contract):
    location_id: str
    display_name: str
    country: str = "Philippines"
    admin_level: AdminLevel
    parent_id: str | None = None
    source_geography_code: str | None = None
    boundary_version: str | None = None


class Source(Contract):
    source_id: str
    title: str
    publisher: str
    url: str | None = None
    license_status: str
    description: str


class Observation(Contract):
    observation_id: str
    source_id: str
    source_record_id: str
    location_id: str
    admin_level: AdminLevel
    crop: Literal["palay", "all_commodities", "source_defined"]
    ecosystem: Literal["total", "irrigated", "rainfed", "not_applicable"]
    period_start: date
    period_end: date
    period_type: Literal["annual", "quarterly", "daily", "source_defined"]
    is_complete_period: bool
    metric: Metric
    value: Decimal | None
    unit: Unit
    raw_value: str | None = None
    raw_unit: str
    evidence_kind: EvidenceKind
    data_status: DataStatus
    review_status: ReviewStatus = ReviewStatus.ACCEPTED
    source_page: int | None = Field(default=None, gt=0)
    source_table: str | None = None
    sampling_method: str | None = None
    privacy_class: Literal["public", "internal", "partner_restricted"] = "public"

    @model_validator(mode="after")
    def validate_meaning(self):
        if self.period_end < self.period_start:
            raise ValueError("Period end precedes period start")
        if self.unit != METRIC_UNITS[self.metric]:
            raise ValueError("Unit is incompatible with the metric")
        if self.data_status == DataStatus.VALID and self.value is None:
            raise ValueError("A valid observation must have a value; missing is not zero")
        if self.data_status == DataStatus.MISSING and self.value is not None:
            raise ValueError("A missing observation must have a null value")
        if self.period_type == "annual":
            if self.period_start != date(self.period_start.year, 1, 1):
                raise ValueError("Annual periods must start on 1 January")
            if self.is_complete_period and self.period_end != date(self.period_start.year, 12, 31):
                raise ValueError("Complete annual periods must end on 31 December")
        return self

    def semantic_key(self) -> tuple:
        return (
            self.metric,
            self.location_id,
            self.admin_level,
            self.crop,
            self.ecosystem,
            self.period_start,
            self.period_end,
            self.period_type,
            self.sampling_method,
        )


class ReleaseArtifact(Contract):
    path: str
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")


class ReleaseManifest(Contract):
    schema_version: Literal["1.0.0"]
    release_id: str
    evidence_kind: EvidenceKind
    generated_at: datetime
    transform_version: str
    description: str
    files: tuple[ReleaseArtifact, ...]


class CandidateFact(Contract):
    candidate_id: str
    source_id: str
    source_page: int = Field(gt=0)
    source_table: str
    metric: Metric
    raw_value: str
    value: Decimal
    raw_unit: str
    unit: Unit
    location_id: str
    aggregation_level: AdminLevel
    crop_raw: str
    crop: Literal["palay", "all_commodities", "source_defined"]
    period_start: date
    period_end: date
    evidence_excerpt: str
    evidence_kind: EvidenceKind
    missing_fields: tuple[str, ...] = ()
    validation_issues: tuple[str, ...] = ()
    extraction_mode: Literal["manual", "live_ai", "reviewed_replay"] = "manual"
    model_id: str | None = None
    prompt_version: str | None = None

    @model_validator(mode="after")
    def validate_candidate(self):
        if self.unit != METRIC_UNITS[self.metric]:
            raise ValueError("Candidate unit is incompatible with the metric")
        if self.period_end < self.period_start:
            raise ValueError("Candidate period is invalid")
        if self.extraction_mode == "live_ai" and not (self.model_id and self.prompt_version):
            raise ValueError("Live AI candidates require model and prompt provenance")
        return self


class ReleaseRecords(Contract):
    sources: tuple[Source, ...]
    locations: tuple[Location, ...]
    observations: tuple[Observation, ...]
    candidates: tuple[CandidateFact, ...] = ()


class YieldPoint(Contract):
    year: int
    value_t_ha: float | None
    evidence_kind: EvidenceKind = EvidenceKind.DERIVED
    status: Availability
    reason: str | None = None
    input_observation_ids: tuple[str, ...]


class YieldEstimate(Contract):
    method_version: str = "trend_ols_prior10_min8_v1"
    evidence_kind: EvidenceKind
    target_year: int
    observed_yield_t_ha: float | None
    reference_yield_t_ha: float | None = None
    yield_shortfall_fraction: float | None = Field(default=None, ge=0, le=1)
    signed_gap_fraction: float | None = None
    alternate_reference_t_ha: float | None = None
    alternate_shortfall_fraction: float | None = Field(default=None, ge=0, le=1)
    historical_yield_cv: float | None = None
    trend_slope_t_ha_per_year: float | None = None
    training_years: tuple[int, ...] = ()
    training_observation_ids: tuple[str, ...] = ()
    status: Availability
    reason: str | None = None


class ClimateContext(Contract):
    rainfall_mm: float | None = None
    mean_temperature_c: float | None = None
    rainfall_standardized_anomaly: float | None = None
    normal_years: tuple[int, ...] = ()
    sampling_method: str | None = None


class ProvinceEvidence(Contract):
    schema_version: Literal["1.0.0"] = "1.0.0"
    release_id: str
    release_hash: str
    evidence_kind: EvidenceKind
    location: Location
    crop: Literal["palay"] = "palay"
    ecosystem: Literal["total"] = "total"
    target_year: int
    yield_series: tuple[YieldPoint, ...]
    estimate: YieldEstimate
    climate: ClimateContext
    selected_observations: tuple[Observation, ...]
    limitations: tuple[str, ...] = (
        "Yield shortfall is a reference-model proxy, not disaster-attributable loss.",
        "Lost planted or harvested area is not measured by this yield-only estimate.",
        "Compatible province-level claims are unavailable for validation.",
    )
