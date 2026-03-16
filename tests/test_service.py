from __future__ import annotations

import tempfile
import unittest
from datetime import datetime, timedelta, timezone

from analytics_tool.artsy_client import ArtsyClient
from analytics_tool.models import ArtistSnapshot
from analytics_tool.service import AnalyticsService
from analytics_tool.storage import SnapshotStore


class ServiceTests(unittest.TestCase):
    def test_collect_and_report(self):
        payload = {
            "artists": [
                {
                    "id": "a1",
                    "name": "Artist A",
                    "followers": 100,
                    "artworks_for_sale": 3,
                    "avg_price_usd": 1000,
                }
            ]
        }

        with tempfile.TemporaryDirectory() as td:
            db_path = f"{td}/analytics.db"
            service = AnalyticsService(ArtsyClient(lambda: payload), SnapshotStore(db_path))

            count = service.collect()
            self.assertEqual(count, 1)

            report = service.build_report("daily")
            self.assertIn("Snapshots in window: 1", report)

    def test_price_drop_rule(self):
        with tempfile.TemporaryDirectory() as td:
            store = SnapshotStore(f"{td}/analytics.db")
            now = datetime.now(tz=timezone.utc)
            store.save_snapshots(
                [
                    ArtistSnapshot("a1", "Artist A", 50, 5, 1000, now - timedelta(days=1)),
                    ArtistSnapshot("a1", "Artist A", 80, 5, 600, now),
                ]
            )
            service = AnalyticsService(ArtsyClient(lambda: {"artists": []}), store)
            report = service.build_report("weekly")
            self.assertIn("Average price dropped", report)


if __name__ == "__main__":
    unittest.main()
