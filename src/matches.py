"""Validation helpers for locally captured tournament match snapshots."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

from src.data import DataValidationError

MATCH_FIELDS = (
    "tournament_id", "tournament_date", "phase", "round",
    "player_a_name", "player_a_login_id", "player_a_deck_id", "player_a_archetype",
    "player_b_name", "player_b_login_id", "player_b_deck_id", "player_b_archetype",
    "player_a_games_won", "player_b_games_won", "result", "source_url",
    "official_event_url",
)
REQUIRED_FIELDS = (
    "tournament_id", "tournament_date", "phase", "round",
    "player_a_name", "player_a_login_id", "player_b_name", "player_b_login_id",
    "player_a_games_won", "player_b_games_won", "result", "source_url",
)


def _text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def load_match_file(file: Any, filename: str | None = None) -> list[dict[str, Any]]:
    """Read and validate a whole match CSV; canonicalize player order and snapshot hash."""
    name = filename or getattr(file, "name", "")
    if Path(name).suffix.lower() != ".csv":
        raise DataValidationError("Los encuentros deben importarse desde un archivo CSV.")
    try:
        raw = file.getvalue() if hasattr(file, "getvalue") else file.read()
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8-sig")
        reader = csv.DictReader(raw.splitlines())
        if reader.fieldnames is None or not set(REQUIRED_FIELDS).issubset(reader.fieldnames):
            raise DataValidationError("Faltan columnas obligatorias en el CSV de encuentros.")
        records = list(reader)
    except DataValidationError:
        raise
    except (UnicodeDecodeError, csv.Error) as exc:
        raise DataValidationError(f"No se pudo leer el CSV de encuentros: {exc}") from exc
    if not records:
        raise DataValidationError("El CSV de encuentros no contiene filas.")

    normalized: list[dict[str, Any]] = []
    seen: set[tuple[str, str, int, str, str]] = set()
    tournament_meta: dict[str, tuple[str, str, str, str]] = {}
    for line, raw_row in enumerate(records, start=2):
        row = {field: _text(raw_row.get(field)) for field in MATCH_FIELDS}
        missing = [field for field in REQUIRED_FIELDS if not row[field]]
        if missing:
            raise DataValidationError(f"La fila {line} no tiene valores para: {', '.join(missing)}.")
        try:
            if len(row["tournament_date"]) != 10:
                raise ValueError
            from datetime import date
            date.fromisoformat(row["tournament_date"])
            round_number = int(row["round"])
            a_id, b_id = int(row["player_a_login_id"]), int(row["player_b_login_id"])
            a_games, b_games = int(row["player_a_games_won"]), int(row["player_b_games_won"])
            if min(round_number, a_id, b_id) <= 0 or min(a_games, b_games) < 0:
                raise ValueError
        except (TypeError, ValueError):
            raise DataValidationError(f"La fila {line} contiene fecha, ronda, ID o marcador no válido.") from None
        if row["phase"].casefold() != "swiss":
            raise DataValidationError(f"La fila {line}: solo se admiten rondas suizas en este snapshot.")
        result = row["result"]
        if result not in {"player_a_win", "player_b_win", "draw"}:
            raise DataValidationError(f"La fila {line} tiene un resultado de encuentro no admitido.")
        if (
            (result == "player_a_win" and a_games <= b_games)
            or (result == "player_b_win" and b_games <= a_games)
            or (result == "draw" and a_games != b_games)
        ):
            raise DataValidationError(f"La fila {line}: resultado y marcador de juegos se contradicen.")
        if a_id == b_id:
            raise DataValidationError(f"La fila {line} identifica al mismo jugador en ambos lados.")
        tid = row["tournament_id"]
        metadata = (row["tournament_date"], row["source_url"], row["official_event_url"], row["phase"])
        if tid in tournament_meta and tournament_meta[tid] != metadata:
            raise DataValidationError(f"Los metadatos de fuente/fecha no son consistentes en {tid}.")
        tournament_meta[tid] = metadata

        canonical_a_id, canonical_b_id = str(a_id), str(b_id)
        if canonical_a_id < canonical_b_id:
            a, b = "a", "b"
            canonical_result = result
        else:
            a, b = "b", "a"
            canonical_result = (
                "draw" if result == "draw"
                else "player_b_win" if result == "player_a_win"
                else "player_a_win"
            )
        canonical = {
            "tournament_id": tid,
            "tournament_date": row["tournament_date"],
            "phase": "swiss",
            "round": round_number,
            "player_a_login_id": str(int(row[f"player_{a}_login_id"])),
            "player_a_name": row[f"player_{a}_name"],
            "player_a_deck_id": row[f"player_{a}_deck_id"],
            "player_a_archetype": row[f"player_{a}_archetype"],
            "player_b_login_id": str(int(row[f"player_{b}_login_id"])),
            "player_b_name": row[f"player_{b}_name"],
            "player_b_deck_id": row[f"player_{b}_deck_id"],
            "player_b_archetype": row[f"player_{b}_archetype"],
            "player_a_games_won": int(row[f"player_{a}_games_won"]),
            "player_b_games_won": int(row[f"player_{b}_games_won"]),
            "result": canonical_result,
            "source_url": row["source_url"],
            "official_event_url": row["official_event_url"],
        }
        key = (tid, "swiss", round_number, canonical["player_a_login_id"], canonical["player_b_login_id"])
        if key in seen:
            raise DataValidationError(f"El cruce de la fila {line} está duplicado (incluida orientación invertida).")
        seen.add(key)
        normalized.append(canonical)
    normalized.sort(key=lambda r: (r["tournament_id"], r["round"], r["player_a_login_id"], r["player_b_login_id"]))
    return normalized


def match_snapshot_hash(records: list[dict[str, Any]]) -> str:
    payload = json.dumps(records, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
