"""Local configuration; a public viewer cannot perform review mutations."""

import os
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


class AppProfile(StrEnum):
    LOCAL_OPERATOR = "local_operator"
    PUBLIC_VIEWER = "public_viewer"


@dataclass(frozen=True)
class Settings:
    repo_root: Path
    manifest_path: Path
    sqlite_path: Path
    profile: AppProfile = AppProfile.LOCAL_OPERATOR
    live_ai_enabled: bool = False
    max_upload_mb: int = 10
    max_pdf_pages: int = 20

    @property
    def can_review(self) -> bool:
        return self.profile == AppProfile.LOCAL_OPERATOR

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv(ROOT / ".env", override=False)
        return cls(
            repo_root=ROOT,
            manifest_path=ROOT / os.getenv("DATA_MANIFEST", "releases/demo_synthetic_v1.json"),
            sqlite_path=ROOT / os.getenv("SQLITE_PATH", "runtime/agririsk.sqlite"),
            profile=AppProfile(os.getenv("APP_PROFILE", "local_operator")),
            live_ai_enabled=os.getenv("LIVE_AI_ENABLED", "false").lower() == "true",
            max_upload_mb=int(os.getenv("MAX_UPLOAD_MB", "10")),
            max_pdf_pages=int(os.getenv("MAX_PDF_PAGES", "20")),
        )
