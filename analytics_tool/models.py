from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class ArtistSnapshot:
    artist_id: str
    artist_name: str
    followers: int
    artworks_for_sale: int
    avg_price_usd: float
    timestamp: datetime


@dataclass(frozen=True)
class RuleResult:
    artist_id: str
    artist_name: str
    severity: str
    message: str
