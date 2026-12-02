"""Analytics over persisted tournament and Swiss match data."""

from __future__ import annotations

import pandas as pd


def calculate_win_rate_by_archetype(
    matches: pd.DataFrame, decks: pd.DataFrame
) -> tuple[pd.DataFrame, set[str]]:
    """Aggregate each linked deck's Swiss outcome under its active archetype label.

    A match contributes one observation for each currently linked deck. Thus two
    linked decks in the same archetype contribute two observations, as required
    for a list-focused metric rather than a unique-match metric.
    """
    columns = ["archetype_display", "Victorias", "Derrotas", "Empates", "Resultados decisivos"]
    deck_labels = {
        (str(row.tournament_id), str(row.deck_id)): str(row.archetype_display)
        for row in decks.itertuples(index=False)
    }
    totals: dict[str, dict[str, int]] = {}
    usable_tournaments: set[str] = set()

    for match in matches.itertuples(index=False):
        tournament_id = str(match.tournament_id)
        result = str(match.result)
        if result not in {"player_a_win", "player_b_win", "draw"}:
            continue
        for side in ("a", "b"):
            deck_id = str(getattr(match, f"player_{side}_deck_id") or "")
            archetype = deck_labels.get((tournament_id, deck_id)) if deck_id else None
            if archetype is None:
                continue
            usable_tournaments.add(tournament_id)
            total = totals.setdefault(
                archetype,
                {"Victorias": 0, "Derrotas": 0, "Empates": 0, "Resultados decisivos": 0},
            )
            if result == "draw":
                total["Empates"] += 1
            else:
                total["Resultados decisivos"] += 1
                if result == f"player_{side}_win":
                    total["Victorias"] += 1
                else:
                    total["Derrotas"] += 1

    rows = [
        {"archetype_display": archetype, **metrics}
        for archetype, metrics in sorted(totals.items())
    ]
    return pd.DataFrame(rows, columns=columns), usable_tournaments
