"""Load a fixed, validated release. External retrieval happens outside UI requests."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from agririsk.domain.schemas import EvidenceKind, ReleaseManifest, ReleaseRecords


class ReleaseValidationError(ValueError):
    """A release cannot safely be interpreted using the declared contracts."""


@dataclass(frozen=True)
class ReleaseBundle:
    manifest: ReleaseManifest
    records: ReleaseRecords
    release_hash: str


def load_release(manifest_path: Path, repo_root: Path) -> ReleaseBundle:
    manifest_bytes = manifest_path.read_bytes()
    manifest = ReleaseManifest.model_validate_json(manifest_bytes)
    if len(manifest.files) != 1:
        raise ReleaseValidationError("Scaffold releases require one canonical records artifact")
    artifact = manifest.files[0]
    root = repo_root.resolve()
    file_path = (root / artifact.path).resolve()
    if not file_path.is_relative_to(root):
        raise ReleaseValidationError("Artifact path escapes the repository")
    content = file_path.read_bytes()
    if sha256(content).hexdigest() != artifact.sha256:
        raise ReleaseValidationError("Artifact content does not match the release hash")
    records = ReleaseRecords.model_validate_json(content)
    source_ids = [source.source_id for source in records.sources]
    location_ids = [location.location_id for location in records.locations]
    observation_ids = [obs.observation_id for obs in records.observations]
    candidate_ids = [candidate.candidate_id for candidate in records.candidates]
    source_record_keys = [(obs.source_id, obs.source_record_id) for obs in records.observations]
    for ids in (source_ids, location_ids, observation_ids, candidate_ids, source_record_keys):
        if len(set(ids)) != len(ids):
            raise ReleaseValidationError("Duplicate entity identifiers")
    locations = {location.location_id: location for location in records.locations}
    keys = set()
    for obs in records.observations:
        if obs.source_id not in source_ids or obs.location_id not in locations:
            raise ReleaseValidationError("Observation has an unknown source or location")
        if obs.admin_level != locations[obs.location_id].admin_level:
            raise ReleaseValidationError("Observation grain differs from its location")
        if obs.privacy_class != "public":
            raise ReleaseValidationError("This scaffold loads only shareable release data")
        if (obs.evidence_kind == EvidenceKind.SYNTHETIC) != (
            manifest.evidence_kind == EvidenceKind.SYNTHETIC
        ):
            raise ReleaseValidationError("Synthetic records must have a separate release")
        if obs.semantic_key() in keys:
            raise ReleaseValidationError("Conflicting semantic keys require explicit resolution")
        keys.add(obs.semantic_key())
    for candidate in records.candidates:
        if candidate.source_id not in source_ids or candidate.location_id not in locations:
            raise ReleaseValidationError("Candidate has an unknown source or location")
        if candidate.aggregation_level != locations[candidate.location_id].admin_level:
            raise ReleaseValidationError("Candidate aggregation differs from its location")
        if (candidate.evidence_kind == EvidenceKind.SYNTHETIC) != (
            manifest.evidence_kind == EvidenceKind.SYNTHETIC
        ):
            raise ReleaseValidationError("Synthetic candidates must have a separate release")
    return ReleaseBundle(manifest, records, sha256(manifest_bytes).hexdigest())
