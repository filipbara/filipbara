from __future__ import annotations

from datetime import datetime, timezone

from .artsy_client import ArtsyClient
from .rules import evaluate_rules
from .storage import SnapshotStore


class AnalyticsService:
    def __init__(self, client: ArtsyClient, store: SnapshotStore):
        self.client = client
        self.store = store

    def collect(self) -> int:
        snapshots = list(self.client.fetch_artist_snapshots())
        return self.store.save_snapshots(snapshots)

    def build_report(self, period: str) -> str:
        windows = {
            "daily": 1,
            "weekly": 7,
            "monthly": 30,
        }
        if period not in windows:
            raise ValueError(f"Unsupported period: {period}")

        snapshots = self.store.query_window(days=windows[period])
        alerts = evaluate_rules(snapshots)
        now = datetime.now(tz=timezone.utc).isoformat()

        lines = [f"Artsy analytics report ({period}) - generated {now}", ""]
        lines.append(f"Snapshots in window: {len(snapshots)}")
        lines.append(f"Triggered alerts: {len(alerts)}")
        lines.append("")

        if alerts:
            for alert in alerts:
                lines.append(
                    f"[{alert.severity.upper()}] {alert.artist_name} ({alert.artist_id}): {alert.message}"
                )
        else:
            lines.append("No rules triggered.")

        return "\n".join(lines)
