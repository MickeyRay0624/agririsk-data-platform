import json
from hashlib import sha256

import pytest

from agririsk.services.ingestion import ReleaseValidationError, load_release


def staged_release(tmp_path, bundle, mutate=None, artifact_path="records.json"):
    records = bundle.records.model_dump(mode="json")
    if mutate:
        mutate(records)
    content = json.dumps(records).encode()
    (tmp_path / "records.json").write_bytes(content)
    manifest = bundle.manifest.model_dump(mode="json")
    manifest["files"] = [{"path": artifact_path, "sha256": sha256(content).hexdigest()}]
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest))
    return path


def test_changed_file_cannot_keep_an_old_release_hash(tmp_path, bundle):
    manifest = staged_release(tmp_path, bundle)
    with (tmp_path / "records.json").open("a") as handle:
        handle.write(" ")
    with pytest.raises(ReleaseValidationError, match="hash"):
        load_release(manifest, tmp_path)


def test_artifact_path_cannot_escape_release_root(tmp_path, bundle):
    manifest = staged_release(tmp_path, bundle, artifact_path="../outside.json")
    with pytest.raises(ReleaseValidationError, match="escapes"):
        load_release(manifest, tmp_path)


def test_national_record_cannot_be_relabelled_as_province(tmp_path, bundle):
    def change(records):
        records["observations"][0]["admin_level"] = "country"

    manifest = staged_release(tmp_path, bundle, change)
    with pytest.raises(ReleaseValidationError, match="grain"):
        load_release(manifest, tmp_path)


def test_conflicting_observations_require_resolution(tmp_path, bundle):
    def change(records):
        duplicate = records["observations"][0] | {
            "observation_id": "new-id",
            "source_record_id": "new-source-row",
        }
        records["observations"].append(duplicate)

    manifest = staged_release(tmp_path, bundle, change)
    with pytest.raises(ReleaseValidationError, match="semantic"):
        load_release(manifest, tmp_path)


def test_synthetic_evidence_cannot_enter_a_source_reported_release(tmp_path, bundle):
    manifest = staged_release(tmp_path, bundle)
    record = json.loads(manifest.read_text())
    record["evidence_kind"] = "SOURCE_REPORTED"
    manifest.write_text(json.dumps(record))
    with pytest.raises(ReleaseValidationError, match="Synthetic"):
        load_release(manifest, tmp_path)
