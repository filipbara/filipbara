from __future__ import annotations

from collections import defaultdict
from statistics import mean

from .models import ArtistSnapshot, RuleResult


def evaluate_rules(snapshots: list[ArtistSnapshot]) -> list[RuleResult]:
    grouped: dict[str, list[ArtistSnapshot]] = defaultdict(list)
    for snap in snapshots:
        grouped[snap.artist_id].append(snap)

    alerts: list[RuleResult] = []
    for artist_id, points in grouped.items():
        if len(points) < 2:
            continue
        first = points[0]
        latest = points[-1]

        follower_growth = latest.followers - first.followers
        if follower_growth > 100:
            alerts.append(
                RuleResult(
                    artist_id=artist_id,
                    artist_name=latest.artist_name,
                    severity="info",
                    message=f"Followers grew by {follower_growth}.",
                )
            )

        if latest.avg_price_usd < mean([p.avg_price_usd for p in points]) * 0.8:
            alerts.append(
                RuleResult(
                    artist_id=artist_id,
                    artist_name=latest.artist_name,
                    severity="warning",
                    message="Average price dropped by more than 20% from period average.",
                )
            )

        if latest.artworks_for_sale == 0:
            alerts.append(
                RuleResult(
                    artist_id=artist_id,
                    artist_name=latest.artist_name,
                    severity="critical",
                    message="No artworks currently listed for sale.",
                )
            )

    return alerts
