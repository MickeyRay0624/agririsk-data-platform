import json
from dataclasses import replace

import pytest

from agririsk.services.evidence import get_province_evidence
from agririsk.services.export import evidence_brief, export_csv, export_json


def test_exports_preserve_synthetic_labels_and_resolvable_lineage(bundle):
    evidence = get_province_evidence(bundle, "demo-isabela", 2023)
    payload = json.loads(export_json(evidence, bundle))
    identifiers = {obs["observation_id"] for obs in payload["input_observations"]}
    assert payload["evidence"]["evidence_kind"] == "SYNTHETIC"
    assert set(evidence.estimate.training_observation_ids).issubset(identifiers)
    assert payload["evidence"]["release_hash"] == bundle.release_hash
    assert "SYNTHETIC" in export_csv(evidence, bundle)
    assert "SYNTHETIC DEMONSTRATION" in evidence_brief(evidence)


def test_restricted_inputs_are_blocked_before_serialization(bundle):
    observations = tuple(
        obs.model_copy(update={"privacy_class": "partner_restricted"})
        if obs.location_id == "demo-isabela"
        else obs
        for obs in bundle.records.observations
    )
    restricted = replace(
        bundle, records=bundle.records.model_copy(update={"observations": observations})
    )
    evidence = get_province_evidence(restricted, "demo-isabela", 2023)
    with pytest.raises(PermissionError):
        export_json(evidence, restricted)
    with pytest.raises(PermissionError):
        export_csv(evidence, restricted)
