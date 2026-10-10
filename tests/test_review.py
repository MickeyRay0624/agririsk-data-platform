import json
import sqlite3
from dataclasses import replace
from decimal import Decimal

import pytest

from agririsk.config import AppProfile
from agririsk.domain.schemas import AdminLevel, EvidenceKind
from agririsk.services.review import review_candidate
from agririsk.storage import ReviewConflict


def test_public_viewer_cannot_create_or_commit_review_storage(bundle, settings):
    viewer = replace(settings, profile=AppProfile.PUBLIC_VIEWER)
    with pytest.raises(PermissionError):
        review_candidate(
            viewer,
            bundle,
            bundle.records.candidates[0].candidate_id,
            "accept",
            "reviewer",
            "Checked source",
        )
    assert not settings.sqlite_path.exists()


def test_review_preserves_scope_currency_and_final_decision(bundle, settings):
    candidate = bundle.records.candidates[0]
    accepted = review_candidate(
        settings,
        bundle,
        candidate.candidate_id,
        "accept",
        "reviewer",
        "Checked synthetic source and unit",
    )
    assert accepted.admin_level == AdminLevel.COUNTRY
    assert accepted.crop == "source_defined"
    assert accepted.value == Decimal(1_250_000)
    assert accepted.evidence_kind == EvidenceKind.SYNTHETIC
    with pytest.raises(ReviewConflict):
        review_candidate(settings, bundle, candidate.candidate_id, "reject", "reviewer", "Again")
    with sqlite3.connect(settings.sqlite_path) as connection:
        rows = connection.execute("SELECT payload_json FROM accepted_observation").fetchall()
        assert len(rows) == 1
        assert json.loads(rows[0][0])["admin_level"] == "country"


def test_unverified_currency_scale_blocks_commit(bundle, settings):
    candidate = bundle.records.candidates[0].model_copy(update={"value": Decimal(1)})
    changed = replace(
        bundle, records=bundle.records.model_copy(update={"candidates": (candidate,)})
    )
    with pytest.raises(ValueError, match="Canonical amount"):
        review_candidate(settings, changed, candidate.candidate_id, "accept", "reviewer", "Checked")
    assert not settings.sqlite_path.exists()


def test_rejection_creates_no_accepted_observation(bundle, settings):
    result = review_candidate(
        settings,
        bundle,
        bundle.records.candidates[0].candidate_id,
        "reject",
        "reviewer",
        "Rejected synthetic example",
    )
    assert result is None
    with sqlite3.connect(settings.sqlite_path) as connection:
        assert connection.execute("SELECT count(*) FROM accepted_observation").fetchone()[0] == 0
