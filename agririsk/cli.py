"""Local commands for release validation and reproducible evidence export."""

import argparse
from dataclasses import replace
from pathlib import Path

from agririsk.config import ROOT, Settings
from agririsk.services.evidence import get_province_evidence
from agririsk.services.export import evidence_brief, export_csv, export_json
from agririsk.services.ingestion import load_release
from agririsk.storage import ReviewRepository


def main() -> int:
    parser = argparse.ArgumentParser(description="AgriRisk release and evidence tools")
    parser.add_argument("--manifest", type=Path, help="Manifest path relative to the repository")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser(
        "validate-release", help="Validate contracts, hashes and evidence boundaries"
    )
    commands.add_parser("init-db", help="Initialize local review storage")
    export = commands.add_parser("export", help="Export evidence from a frozen release")
    export.add_argument("--location", required=True)
    export.add_argument("--year", type=int, required=True)
    export.add_argument("--format", choices=["json", "csv", "brief"], default="json")
    export.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        settings = Settings.from_env()
        if args.manifest:
            settings = replace(settings, manifest_path=ROOT / args.manifest)
        if args.command == "init-db":
            if not settings.can_review:
                raise PermissionError("The public viewer cannot initialize review storage")
            ReviewRepository(settings.sqlite_path)
            print("Local review storage initialized")
            return 0
        bundle = load_release(settings.manifest_path, settings.repo_root)
        if args.command == "validate-release":
            print(
                f"Validated {bundle.manifest.release_id}: "
                f"{len(bundle.records.observations)} observations"
            )
            print(
                f"Evidence type: {bundle.manifest.evidence_kind.value}; hash: {bundle.release_hash}"
            )
            return 0
        evidence = get_province_evidence(bundle, args.location, args.year)
        contents = {
            "json": lambda: export_json(evidence, bundle),
            "csv": lambda: export_csv(evidence, bundle),
            "brief": lambda: evidence_brief(evidence),
        }[args.format]()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(contents, encoding="utf-8")
        print(f"Exported {evidence.evidence_kind.value} evidence to {args.output}")
        return 0
    except (OSError, ValueError, PermissionError) as error:
        parser.exit(2, f"Error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
