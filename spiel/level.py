"""Laden und Validieren der datengetriebenen Kampagne."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Level:
    """Vollstaendige, unveraenderliche Konfiguration eines Levels."""

    nummer: int
    kapitel: str
    zuege: int
    punkteziel: int
    sammelziele: dict[int, int]
    hindernisziel: int
    hindernisse: list[dict[str, int]]
    sterne: tuple[int, int, int]
    hintergrund: str
    tutorial: bool = False
    modus: str = "kampagne"
    saison: str = ""
    festival_stufe: int = 0


def _pruefe_nichtnegative_ganzzahl(daten: dict[str, Any], schluessel: str) -> int:
    wert = daten.get(schluessel)
    if not isinstance(wert, int) or wert < 0:
        raise ValueError(f"{schluessel} muss eine nichtnegative Ganzzahl sein.")
    return wert


def lade_kampagne(pfad: Path) -> list[Level]:
    """Liest genau 20 Level und weist fehlerhafte Kampagnendaten zurueck."""
    try:
        inhalt = json.loads(pfad.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as fehler:
        raise ValueError(f"Kampagne kann nicht geladen werden: {pfad}") from fehler
    if not isinstance(inhalt, list) or len(inhalt) != 20:
        raise ValueError("Die Kampagne muss genau 20 Level enthalten.")

    level_liste: list[Level] = []
    bereits_gesehen: set[int] = set()
    for daten in inhalt:
        if not isinstance(daten, dict):
            raise ValueError("Jeder Leveleintrag muss ein Objekt sein.")
        nummer = _pruefe_nichtnegative_ganzzahl(daten, "id")
        zuege = _pruefe_nichtnegative_ganzzahl(daten, "zuege")
        punkteziel = _pruefe_nichtnegative_ganzzahl(daten, "punkteziel")
        if nummer in bereits_gesehen or not 1 <= nummer <= 20:
            raise ValueError(f"Doppelte oder ungueltige Level-ID: {nummer}")
        bereits_gesehen.add(nummer)
        if zuege <= 0 or punkteziel <= 0:
            raise ValueError(f"Level {nummer}: Zuege und Punkteziel muessen positiv sein.")

        sammelziele: dict[int, int] = {}
        for ziel in daten.get("sammelziele", []):
            typ = ziel.get("typ")
            menge = ziel.get("menge")
            if not isinstance(typ, int) or not 0 <= typ <= 6:
                raise ValueError(f"Level {nummer}: ungueltiger Figurentyp.")
            if not isinstance(menge, int) or menge <= 0 or typ in sammelziele:
                raise ValueError(f"Level {nummer}: ungueltiges Sammelziel.")
            sammelziele[typ] = menge

        hindernisse = daten.get("hindernisse", [])
        if not isinstance(hindernisse, list):
            raise ValueError(f"Level {nummer}: Hindernisse muessen eine Liste sein.")
        positionen: set[tuple[int, int]] = set()
        for hindernis in hindernisse:
            zeile = hindernis.get("zeile")
            spalte = hindernis.get("spalte")
            schichten = hindernis.get("schichten")
            if (
                not isinstance(zeile, int)
                or not isinstance(spalte, int)
                or not 0 <= zeile < 8
                or not 0 <= spalte < 8
                or schichten not in (1, 2)
                or (zeile, spalte) in positionen
            ):
                raise ValueError(f"Level {nummer}: ungueltige Hindernisposition.")
            positionen.add((zeile, spalte))

        sterne = daten.get("sterne")
        if (
            not isinstance(sterne, list)
            or len(sterne) != 3
            or any(not isinstance(wert, int) or wert < punkteziel for wert in sterne)
            or sterne != sorted(set(sterne))
        ):
            raise ValueError(f"Level {nummer}: ungueltige Sternschwellen.")
        kapitel = daten.get("kapitel")
        hintergrund = daten.get("hintergrund")
        if not isinstance(kapitel, str) or not isinstance(hintergrund, str):
            raise ValueError(f"Level {nummer}: Kapitel und Hintergrund sind erforderlich.")

        level_liste.append(
            Level(
                nummer=nummer,
                kapitel=kapitel,
                zuege=zuege,
                punkteziel=punkteziel,
                sammelziele=sammelziele,
                hindernisziel=_pruefe_nichtnegative_ganzzahl(daten, "hindernisziel"),
                hindernisse=hindernisse,
                sterne=tuple(sterne),
                hintergrund=hintergrund,
                tutorial=bool(daten.get("tutorial", False)),
            )
        )
    return sorted(level_liste, key=lambda level: level.nummer)
