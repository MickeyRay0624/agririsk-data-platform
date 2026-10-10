"""Human review is the only path from a candidate to an accepted observation."""

from datetime import date
from decimal import Decimal
from typing import Literal

from agririsk.config import Settings
from agririsk.domain.schemas import DataStatus, Metric, Observation, ReviewStatus
from agririsk.services.ingestion import ReleaseBundle
from agririsk.storage import ReviewRepository


def review_candidate(
    settings: Settings,
    bundle: ReleaseBundle,
    candidate_id: str,
    decision: Literal["accept", "reject"],
    actor_id: str,
    reason: str,
) -> Observation | None:
    if not settings.can_review:
        raise PermissionError("The public viewer profile cannot commit reviews")
    if not actor_id.strip() or not reason.strip():
        raise ValueError("A reviewer identifier and review note are required")
    if decision not in ("accept", "reject"):
        raise ValueError("Unknown review decision")
    candidate = next(
        (item for item in bundle.records.candidates if item.candidate_id == candidate_id), None
    )
    if candidate is None:
        raise ValueError("Unknown candidate")
    accepted = None
    if decision == "accept":
        if candidate.missing_fields or candidate.validation_issues:
            raise ValueError("Unresolved candidate issues block acceptance")
        if candidate.raw_value not in candidate.evidence_excerpt:
            raise ValueError("The cited excerpt does not contain the raw value")
        scales = {"PHP million": Decimal(1_000_000), "PHP": Decimal(1)}
        if candidate.metric == Metric.CLAIMS:
            if candidate.raw_unit not in scales:
                raise ValueError("The currency scale requires explicit verification")
            if (
                Decimal(candidate.raw_value.replace(",", "")) * scales[candidate.raw_unit]
                != candidate.value
            ):
                raise ValueError("Canonical amount does not match the source amount and unit")
        if candidate.value < 0 and candidate.metric != Metric.TEMPERATURE:
            raise ValueError("Negative amounts require resolution")
        full_year = candidate.period_start == date(
            candidate.period_start.year, 1, 1
        ) and candidate.period_end == date(candidate.period_start.year, 12, 31)
        accepted = Observation(
            observation_id=f"reviewed:{candidate.candidate_id}",
            source_id=candidate.source_id,
            source_record_id=candidate.candidate_id,
            location_id=candidate.location_id,
            admin_level=candidate.aggregation_level,
            crop=candidate.crop,
            ecosystem="not_applicable",
            period_start=candidate.period_start,
            period_end=candidate.period_end,
            period_type="annual" if full_year else "source_defined",
            is_complete_period=full_year,
            metric=candidate.metric,
            value=candidate.value,
            unit=candidate.unit,
            raw_value=candidate.raw_value,
            raw_unit=candidate.raw_unit,
            evidence_kind=candidate.evidence_kind,
            data_status=DataStatus.VALID,
            review_status=ReviewStatus.ACCEPTED,
            source_page=candidate.source_page,
            source_table=candidate.source_table,
        )
    ReviewRepository(settings.sqlite_path).record(
        candidate, decision, actor_id.strip(), reason.strip(), accepted
    )
    return accepted
