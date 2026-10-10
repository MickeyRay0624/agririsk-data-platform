"""Transactional local review storage, separate from immutable input releases."""

import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

from agririsk.domain.schemas import CandidateFact, Observation

MIGRATION = """
CREATE TABLE IF NOT EXISTS candidate (
  candidate_id TEXT PRIMARY KEY,
  payload_json TEXT NOT NULL,
  payload_hash TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS review (
  candidate_id TEXT PRIMARY KEY REFERENCES candidate(candidate_id),
  decision TEXT NOT NULL CHECK (decision IN ('accept', 'reject')),
  actor_id TEXT NOT NULL,
  reason TEXT NOT NULL,
  reviewed_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS accepted_observation (
  observation_id TEXT PRIMARY KEY,
  candidate_id TEXT NOT NULL UNIQUE REFERENCES review(candidate_id),
  payload_json TEXT NOT NULL
);
PRAGMA user_version = 1;
"""


class ReviewConflict(ValueError):
    """A final decision or candidate cannot be silently overwritten."""


class ReviewRepository:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as connection:
            connection.executescript(MIGRATION)

    def _connect(self):
        connection = sqlite3.connect(self.path, timeout=5)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def decision_for(self, candidate_id: str) -> str | None:
        with closing(self._connect()) as connection:
            row = connection.execute(
                "SELECT decision FROM review WHERE candidate_id = ?", (candidate_id,)
            ).fetchone()
        return row[0] if row else None

    def record(
        self,
        candidate: CandidateFact,
        decision: str,
        actor_id: str,
        reason: str,
        accepted: Observation | None,
    ) -> None:
        payload = candidate.model_dump_json()
        digest = sha256(payload.encode()).hexdigest()
        with closing(self._connect()) as connection, connection:
            # Acquire the write lock before checking a final decision.
            connection.execute("BEGIN IMMEDIATE")
            existing = connection.execute(
                "SELECT payload_hash FROM candidate WHERE candidate_id = ?",
                (candidate.candidate_id,),
            ).fetchone()
            if existing and existing[0] != digest:
                raise ReviewConflict("Candidate content changed; a new revision is required")
            if connection.execute(
                "SELECT 1 FROM review WHERE candidate_id = ?", (candidate.candidate_id,)
            ).fetchone():
                raise ReviewConflict("Candidate already has a final review decision")
            connection.execute(
                "INSERT OR IGNORE INTO candidate VALUES (?, ?, ?)",
                (candidate.candidate_id, payload, digest),
            )
            connection.execute(
                "INSERT INTO review VALUES (?, ?, ?, ?, ?)",
                (candidate.candidate_id, decision, actor_id, reason, datetime.now(UTC).isoformat()),
            )
            if accepted is not None:
                connection.execute(
                    "INSERT INTO accepted_observation VALUES (?, ?, ?)",
                    (accepted.observation_id, candidate.candidate_id, accepted.model_dump_json()),
                )
