"""Exports retain provenance and evidence type; restricted inputs are blocked."""

import csv
import io
import json

from agririsk.domain.schemas import EvidenceKind, ProvinceEvidence
from agririsk.services.ingestion import ReleaseBundle


def _inputs(evidence: ProvinceEvidence, bundle: ReleaseBundle):
    identifiers = set(evidence.estimate.training_observation_ids)
    identifiers.update(obs.observation_id for obs in evidence.selected_observations)
    # Include climate normal inputs so the anomaly can be reproduced.
    observations = tuple(
        obs
        for obs in bundle.records.observations
        if obs.observation_id in identifiers
        or (
            obs.location_id == evidence.location.location_id
            and obs.crop == evidence.crop
            and obs.ecosystem == evidence.ecosystem
            and obs.period_type == "annual"
            and obs.sampling_method == evidence.climate.sampling_method
            and obs.period_start.year in evidence.climate.normal_years
            and obs.metric.value == "annual_rainfall"
        )
    )
    if any(obs.privacy_class != "public" for obs in observations):
        raise PermissionError("Restricted observations cannot enter a shareable export")
    if evidence.release_hash != bundle.release_hash:
        raise ValueError("Evidence and source bundle belong to different releases")
    return observations


def export_json(evidence: ProvinceEvidence, bundle: ReleaseBundle) -> str:
    observations = _inputs(evidence, bundle)
    source_ids = {obs.source_id for obs in observations}
    package = {
        "schema_version": "1.0.0",
        "evidence": evidence.model_dump(mode="json"),
        "input_observations": [obs.model_dump(mode="json") for obs in observations],
        "sources": [
            source.model_dump(mode="json")
            for source in bundle.records.sources
            if source.source_id in source_ids
        ],
        "release_manifest": bundle.manifest.model_dump(mode="json"),
    }
    return json.dumps(package, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def _safe_text(value: str) -> str:
    # Text cells can be opened in Excel; never allow a source label to become a formula.
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def export_csv(evidence: ProvinceEvidence, bundle: ReleaseBundle) -> str:
    observations = _inputs(evidence, bundle)
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(
        [
            "release_id",
            "evidence_kind",
            "observation_id",
            "source_id",
            "location_id",
            "admin_level",
            "crop",
            "ecosystem",
            "period_start",
            "period_end",
            "metric",
            "value",
            "unit",
            "data_status",
            "sampling_method",
        ]
    )
    for obs in observations:
        writer.writerow(
            [
                _safe_text(evidence.release_id),
                obs.evidence_kind.value,
                _safe_text(obs.observation_id),
                _safe_text(obs.source_id),
                _safe_text(obs.location_id),
                obs.admin_level.value,
                obs.crop,
                obs.ecosystem,
                obs.period_start.isoformat(),
                obs.period_end.isoformat(),
                obs.metric.value,
                str(obs.value) if obs.value is not None else "",
                obs.unit.value,
                obs.data_status.value,
                _safe_text(obs.sampling_method or ""),
            ]
        )
    return output.getvalue()


def evidence_brief(evidence: ProvinceEvidence) -> str:
    result = evidence.estimate

    def number(value: float | None, suffix: str = "") -> str:
        return f"{value:.3f}{suffix}" if value is not None else "Unavailable"

    lines = [
        "# Agricultural evidence brief",
        f"Province: {evidence.location.display_name}",
        f"Crop: palay | Ecosystem: total | Year: {evidence.target_year}",
        f"Release: {evidence.release_id} | Evidence type: {evidence.evidence_kind.value}",
        f"Release hash: {evidence.release_hash}",
        "",
    ]
    if evidence.evidence_kind == EvidenceKind.SYNTHETIC:
        lines += [
            "SYNTHETIC DEMONSTRATION DATA. These are invented values, not public observations.",
            "",
        ]
    lines += [
        f"Input yield: {number(result.observed_yield_t_ha, ' t/ha')}",
        f"Trend reference: {number(result.reference_yield_t_ha, ' t/ha')}",
        "Yield shortfall proxy: "
        + number(
            result.yield_shortfall_fraction * 100
            if result.yield_shortfall_fraction is not None
            else None,
            "%",
        ),
        f"Method: {result.method_version}",
        "Training years: " + ", ".join(map(str, result.training_years)),
        f"Rainfall context: {number(evidence.climate.rainfall_mm, ' mm')}",
        f"Sampling: {evidence.climate.sampling_method or 'Unavailable'}",
        "",
        "Limitations:",
        *(f"- {item}" for item in evidence.limitations),
    ]
    if result.reason:
        lines.append(f"Availability note: {result.reason}")
    return "\n".join(lines) + "\n"
