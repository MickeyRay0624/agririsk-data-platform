from datetime import date
from decimal import Decimal

import pytest

from agririsk.config import ROOT, Settings
from agririsk.domain.schemas import (
    AdminLevel,
    DataStatus,
    EvidenceKind,
    Metric,
    Observation,
    Unit,
)
from agririsk.services.ingestion import load_release


@pytest.fixture
def bundle():
    return load_release(ROOT / "releases/demo_synthetic_v1.json", ROOT)


@pytest.fixture
def settings(tmp_path):
    return Settings(
        repo_root=ROOT,
        manifest_path=ROOT / "releases/demo_synthetic_v1.json",
        sqlite_path=tmp_path / "review.sqlite",
    )


@pytest.fixture
def observation_factory():
    def make(metric=Metric.PRODUCTION, value=Decimal(400000), **overrides):
        arguments = dict(
            observation_id=f"test:{metric.value}",
            source_id="test",
            source_record_id=metric.value,
            location_id="demo-isabela",
            admin_level=AdminLevel.PROVINCE,
            crop="palay",
            ecosystem="total",
            period_start=date(2023, 1, 1),
            period_end=date(2023, 12, 31),
            period_type="annual",
            is_complete_period=True,
            metric=metric,
            value=value,
            unit=Unit.HECTARES if metric == Metric.HARVESTED_AREA else Unit.TONNES,
            raw_unit="ha" if metric == Metric.HARVESTED_AREA else "t",
            evidence_kind=EvidenceKind.SYNTHETIC,
            data_status=DataStatus.MISSING if value is None else DataStatus.VALID,
        )
        arguments.update(overrides)
        return Observation(**arguments)

    return make
