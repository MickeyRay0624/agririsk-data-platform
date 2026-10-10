"""Normalize a prepared CSV; raw PSA PxWeb export reshaping is a follow-up task.

Input columns are an explicit team contract, not a claim about PSA's export format.
Location identifiers must already be mapped using verified source metadata.
"""

import csv
from datetime import date
from decimal import Decimal
from pathlib import Path

from agririsk.domain.schemas import (
    AdminLevel,
    DataStatus,
    EvidenceKind,
    Metric,
    Observation,
    Source,
    Unit,
)

REQUIRED_COLUMNS = {
    "location_id",
    "admin_level",
    "crop",
    "ecosystem",
    "year",
    "period_complete",
    "production_t",
    "harvested_area_ha",
}


def load_prepared_csv(path: Path, source: Source) -> tuple[Observation, ...]:
    observations = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not REQUIRED_COLUMNS.issubset(reader.fieldnames or []):
            raise ValueError("Prepared PSA CSV is missing required canonical columns")
        for row_number, row in enumerate(reader, start=2):
            year = int(row["year"])
            if row["period_complete"].lower() not in ("true", "false"):
                raise ValueError(f"Row {row_number}: period_complete must be true or false")
            complete = row["period_complete"].lower() == "true"
            if not complete:
                raise ValueError("This annual CSV contract accepts complete years only")
            for column, metric, unit in (
                ("production_t", Metric.PRODUCTION, Unit.TONNES),
                ("harvested_area_ha", Metric.HARVESTED_AREA, Unit.HECTARES),
            ):
                raw = row[column].strip()
                value = Decimal(raw) if raw else None
                observations.append(
                    Observation(
                        observation_id=f"{source.source_id}:{row_number}:{column}",
                        source_id=source.source_id,
                        source_record_id=f"row:{row_number}:{column}",
                        location_id=row["location_id"],
                        admin_level=AdminLevel(row["admin_level"]),
                        crop=row["crop"],
                        ecosystem=row["ecosystem"],
                        period_start=date(year, 1, 1),
                        period_end=date(year, 12, 31),
                        period_type="annual",
                        is_complete_period=True,
                        metric=metric,
                        value=value,
                        unit=unit,
                        raw_value=raw or None,
                        raw_unit=unit.value,
                        evidence_kind=EvidenceKind.SOURCE_REPORTED,
                        data_status=DataStatus.MISSING if value is None else DataStatus.VALID,
                    )
                )
    return tuple(observations)
