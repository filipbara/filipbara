from __future__ import annotations

import argparse
import json
from pathlib import Path

from .artsy_client import ArtsyClient
from .service import AnalyticsService
from .storage import SnapshotStore


def _payload_provider_from_file(path: Path):
    def _provider():
        return json.loads(path.read_text())

    return _provider


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Artsy analytics collector and reporter")
    parser.add_argument("--db", default="analytics.db", help="Path to sqlite db")
    parser.add_argument("--payload", required=True, help="Path to Artsy API JSON payload")

    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("collect", help="Collect and persist a new snapshot")

    report = sub.add_parser("report", help="Generate report")
    report.add_argument("--period", choices=["daily", "weekly", "monthly"], default="daily")
    return parser


def main() -> None:
    args = build_parser().parse_args()

    payload_path = Path(args.payload)
    service = AnalyticsService(
        client=ArtsyClient(_payload_provider_from_file(payload_path)),
        store=SnapshotStore(args.db),
    )

    if args.command == "collect":
        count = service.collect()
        print(f"Saved {count} snapshots")
        return

    if args.command == "report":
        print(service.build_report(args.period))
        return

    raise RuntimeError("Unknown command")


if __name__ == "__main__":
    main()
