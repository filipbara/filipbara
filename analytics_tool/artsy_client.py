from __future__ import annotations

from datetime import datetime, timezone
from typing import Iterable

from .models import ArtistSnapshot


class ArtsyClient:
    """Tiny client wrapper around a hypothetical Artsy-generated API payload."""

    def __init__(self, payload_provider):
        self._payload_provider = payload_provider

    def fetch_artist_snapshots(self) -> Iterable[ArtistSnapshot]:
        payload = self._payload_provider()
        now = datetime.now(tz=timezone.utc)
        for artist in payload.get("artists", []):
            yield ArtistSnapshot(
                artist_id=str(artist["id"]),
                artist_name=artist["name"],
                followers=int(artist.get("followers", 0)),
                artworks_for_sale=int(artist.get("artworks_for_sale", 0)),
                avg_price_usd=float(artist.get("avg_price_usd", 0.0)),
                timestamp=now,
            )
