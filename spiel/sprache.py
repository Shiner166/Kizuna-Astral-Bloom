"""Lokalisation ueber UTF-8-JSON mit deutscher Ersatzuebersetzung."""

import json
import logging
from pathlib import Path
from typing import Any

from spiel.ressourcen import pfad_zu_ressource

LOGGER = logging.getLogger(__name__)


class Sprache:
    """Liest alle sichtbaren Spieltexte anhand stabiler Schluessel."""

    def __init__(self, sprache: str = "en", basis: Path | None = None) -> None:
        self.basis = basis or pfad_zu_ressource("daten", "sprachen")
        self.sprache = sprache if sprache in ("de", "en") else "en"
        self.texte: dict[str, dict[str, Any]] = {}
        self._lade_datei("de")
        self._lade_datei("en")

    def _lade_datei(self, sprache: str) -> None:
        pfad = self.basis / f"{sprache}.json"
        try:
            daten = json.loads(pfad.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as fehler:
            raise RuntimeError(f"Sprachdatei kann nicht geladen werden: {pfad}") from fehler
        if not isinstance(daten, dict):
            raise ValueError(f"Sprachdatei muss ein JSON-Objekt enthalten: {pfad}")
        self.texte[sprache] = daten

    def setze(self, sprache: str) -> None:
        if sprache not in self.texte:
            raise ValueError(f"Unbekannte Sprache: {sprache}")
        self.sprache = sprache

    def text(self, schluessel: str, **werte: object) -> str:
        aktuell = self.texte[self.sprache].get(schluessel)
        deutsch = self.texte["de"].get(schluessel)
        if aktuell is None:
            aktuell = deutsch
        if aktuell is None:
            LOGGER.warning("Uebersetzungsschluessel fehlt: %s", schluessel)
            aktuell = schluessel
        if not isinstance(aktuell, str):
            raise TypeError(f"Uebersetzung ist kein Text: {schluessel}")
        try:
            return aktuell.format(**werte)
        except KeyError as fehler:
            raise ValueError(
                f"Platzhalter in Uebersetzung {schluessel} fehlt: {fehler}"
            ) from fehler
