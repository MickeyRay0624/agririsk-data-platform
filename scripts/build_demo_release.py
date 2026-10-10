"""Create reproducible invented records for framework development, never real evidence."""

from datetime import UTC, date, datetime
from decimal import Decimal
from hashlib import sha256

from agririsk.config import ROOT
from agririsk.domain.schemas import (
    AdminLevel,
    CandidateFact,
    DataStatus,
    EvidenceKind,
    Location,
    Metric,
    Observation,
    ReleaseArtifact,
    ReleaseManifest,
    ReleaseRecords,
    Source,
    Unit,
)


def build_demo_release() -> None:
    provinces = (
        ("demo-isabela", "Isabela", Decimal("3.2"), Decimal("0.05"), 1800),
        ("demo-cagayan", "Cagayan", Decimal("3.0"), Decimal("0.045"), 2000),
        ("demo-nueva-ecija", "Nueva Ecija", Decimal("4.1"), Decimal("0.05"), 1600),
    )
    source = Source(
        source_id="synthetic_statistics",
        title="Invented annual agricultural and climate records",
        publisher="AgriRisk development fixture",
        license_status="project_generated_synthetic",
        description="Invented values for testing. They are not PSA or NASA observations.",
    )
    report_source = Source(
        source_id="synthetic_report",
        title="Invented national insurance review example",
        publisher="AgriRisk development fixture",
        license_status="project_generated_synthetic",
        description=(
            "Manually prepared review example. No real insurer or AI extraction is claimed."
        ),
    )
    locations = [
        Location(
            location_id="demo-philippines",
            display_name="Philippines",
            admin_level=AdminLevel.COUNTRY,
        )
    ]
    observations = []

    def add(location_id, year, metric, value, unit, sampling_method=None):
        observation_id = f"{location_id}:{metric.value}:{year}"
        observations.append(
            Observation(
                observation_id=observation_id,
                source_id=source.source_id,
                source_record_id=observation_id,
                location_id=location_id,
                admin_level=AdminLevel.PROVINCE,
                crop="palay",
                ecosystem="total",
                period_start=date(year, 1, 1),
                period_end=date(year, 12, 31),
                period_type="annual",
                is_complete_period=True,
                metric=metric,
                value=value,
                unit=unit,
                raw_value=str(value),
                raw_unit=unit.value,
                evidence_kind=EvidenceKind.SYNTHETIC,
                data_status=DataStatus.VALID,
                sampling_method=sampling_method,
            )
        )

    for location_id, name, intercept, slope, rain_base in provinces:
        locations.append(
            Location(
                location_id=location_id,
                display_name=name,
                admin_level=AdminLevel.PROVINCE,
                parent_id="demo-philippines",
            )
        )
        for year in range(2000, 2024):
            yield_value = intercept + slope * (year - 2000)
            shocks = {
                ("demo-isabela", 2011): "0.82",
                ("demo-isabela", 2023): "0.80",
                ("demo-cagayan", 2018): "0.78",
                ("demo-nueva-ecija", 2021): "0.90",
            }
            yield_value *= Decimal(shocks.get((location_id, year), "1"))
            area = Decimal(100000 + (year - 2000) * 300)
            add(location_id, year, Metric.PRODUCTION, yield_value * area, Unit.TONNES)
            add(location_id, year, Metric.HARVESTED_AREA, area, Unit.HECTARES)
        for year in range(1981, 2024):
            rainfall = Decimal(rain_base + (year % 7 - 3) * 120)
            temperature = Decimal("26.0") + Decimal("0.015") * (year - 1981)
            add(
                location_id,
                year,
                Metric.RAINFALL,
                rainfall,
                Unit.MILLIMETRES,
                "synthetic_annual_weather",
            )
            add(
                location_id,
                year,
                Metric.TEMPERATURE,
                temperature,
                Unit.CELSIUS,
                "synthetic_annual_weather",
            )
    candidate = CandidateFact(
        candidate_id="demo-national-claims-2023",
        source_id=report_source.source_id,
        source_page=1,
        source_table="Synthetic example",
        metric=Metric.CLAIMS,
        raw_value="1.250",
        value=Decimal(1_250_000),
        raw_unit="PHP million",
        unit=Unit.PHP,
        location_id="demo-philippines",
        aggregation_level=AdminLevel.COUNTRY,
        crop_raw="Rice",
        crop="source_defined",
        period_start=date(2023, 1, 1),
        period_end=date(2023, 12, 31),
        evidence_excerpt=(
            "SYNTHETIC DEMO REPORT. Invented example: Philippines national, Rice, 2023. "
            "Reported claims: 1.250 PHP million. This is not a PCIC reported amount."
        ),
        evidence_kind=EvidenceKind.SYNTHETIC,
        extraction_mode="manual",
    )
    records = ReleaseRecords(
        sources=(source, report_source),
        locations=tuple(locations),
        observations=tuple(observations),
        candidates=(candidate,),
    )
    relative_path = "data/demo_synthetic/records.json"
    artifact_path = ROOT / relative_path
    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    content = (records.model_dump_json(indent=2) + "\n").encode()
    artifact_path.write_bytes(content)
    manifest = ReleaseManifest(
        schema_version="1.0.0",
        release_id="demo_synthetic_v1",
        evidence_kind=EvidenceKind.SYNTHETIC,
        generated_at=datetime(2026, 10, 10, tzinfo=UTC),
        transform_version="synthetic_generator_v1",
        description="Invented development fixture. All quantities are synthetic, not public data.",
        files=(ReleaseArtifact(path=relative_path, sha256=sha256(content).hexdigest()),),
    )
    manifest_path = ROOT / "releases/demo_synthetic_v1.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(manifest.model_dump_json(indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(observations)} synthetic observations; release {manifest.release_id}")


if __name__ == "__main__":
    build_demo_release()
