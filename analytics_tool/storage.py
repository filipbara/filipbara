from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable

from .models import ArtistSnapshot


class SnapshotStore:
    def __init__(self, db_path: str = "analytics.db"):
        self.db_path = Path(db_path)
        self._ensure_schema()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _ensure_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS snapshots (
                    artist_id TEXT NOT NULL,
                    artist_name TEXT NOT NULL,
                    followers INTEGER NOT NULL,
                    artworks_for_sale INTEGER NOT NULL,
                    avg_price_usd REAL NOT NULL,
                    timestamp TEXT NOT NULL
                )
                """
            )

    def save_snapshots(self, snapshots: Iterable[ArtistSnapshot]) -> int:
        rows = [
            (
                s.artist_id,
                s.artist_name,
                s.followers,
                s.artworks_for_sale,
                s.avg_price_usd,
                s.timestamp.isoformat(),
            )
            for s in snapshots
        ]
        with self._connect() as conn:
            conn.executemany(
                """
                INSERT INTO snapshots (
                    artist_id, artist_name, followers, artworks_for_sale, avg_price_usd, timestamp
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                rows,
            )
        return len(rows)

    def query_window(self, days: int) -> list[ArtistSnapshot]:
        threshold = datetime.now(tz=timezone.utc) - timedelta(days=days)
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT artist_id, artist_name, followers, artworks_for_sale, avg_price_usd, timestamp
                FROM snapshots
                WHERE timestamp >= ?
                ORDER BY artist_id, timestamp ASC
                """,
                (threshold.isoformat(),),
            ).fetchall()
        return [
            ArtistSnapshot(
                artist_id=row[0],
                artist_name=row[1],
                followers=row[2],
                artworks_for_sale=row[3],
                avg_price_usd=row[4],
                timestamp=datetime.fromisoformat(row[5]),
            )
            for row in rows
        ]
