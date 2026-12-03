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


def calculate_win_rate_over_time(matches: pd.DataFrame, decks: pd.DataFrame) -> pd.DataFrame:
    """Return one row per selected tournament date and effective archetype."""
    index_columns = ["tournament_date", "archetype_display"]
    count_columns = ["Victorias", "Derrotas"]
    if decks.empty:
        return pd.DataFrame(columns=[*index_columns, *count_columns, "Win Rate"])

    daily_counts = []
    for tournament_date, daily_decks in decks.groupby("tournament_date", sort=True):
        daily_matches = matches[matches["tournament_id"].isin(daily_decks["tournament_id"])]
        counts, _ = calculate_win_rate_by_archetype(daily_matches, daily_decks)
        daily_counts.append(counts.assign(tournament_date=tournament_date))

    # Explicit missing points break chart lines on selected dates without results.
    date_archetypes = pd.MultiIndex.from_product(
        [sorted(decks["tournament_date"].unique()), sorted(decks["archetype_display"].unique())],
        names=index_columns,
    )
    evolution = (
        pd.concat(daily_counts, ignore_index=True)
        .set_index(index_columns)[count_columns]
        .reindex(date_archetypes, fill_value=0)
        .astype(int)
        .reset_index()
    )
    decisive = evolution["Victorias"] + evolution["Derrotas"]
    evolution["Win Rate"] = evolution["Victorias"].div(decisive.where(decisive > 0)) * 100
    return evolution
