from dataclasses import replace

import pytest

from agririsk.domain.schemas import EvidenceKind, Metric
from agririsk.services.evidence import get_province_evidence


def test_multiple_weather_samples_require_a_selection_rule(bundle):
    original = next(
        obs
        for obs in bundle.records.observations
        if obs.location_id == "demo-isabela" and obs.metric == Metric.RAINFALL
    )
    second_sample = original.model_copy(
        update={
            "observation_id": "second-weather-sample",
            "source_record_id": "second-weather-sample",
            "sampling_method": "another-weather-cell",
        }
    )
    ambiguous = replace(
        bundle,
        records=bundle.records.model_copy(
            update={
                "observations": bundle.records.observations + (second_sample,),
            }
        ),
    )
    with pytest.raises(ValueError, match="Multiple annual inputs"):
        get_province_evidence(ambiguous, "demo-isabela", 2023)


def test_synthetic_derivations_keep_their_evidence_type(bundle):
    evidence = get_province_evidence(bundle, "demo-isabela", 2023)
    assert evidence.estimate.evidence_kind == EvidenceKind.SYNTHETIC
    assert all(point.evidence_kind == EvidenceKind.SYNTHETIC for point in evidence.yield_series)
    with pytest.raises(ValueError, match="Unknown province"):
        get_province_evidence(bundle, "demo-philippines", 2023)
