"""Datenmodell fuer die sieben spielbaren Figuren."""

from dataclasses import dataclass


ANZAHL_FIGURENTYPEN = 7
SPEZIALFAEHIGKEITEN = {"linie_h", "linie_v", "aura", "explosion", "diagonal", "kreuz", "nova"}


@dataclass
class Figur:
    """Eine Figur mit stabiler Typ-ID und optionaler Spezialfaehigkeit."""

    typ: int
    spezial: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.typ, int) or not 0 <= self.typ < ANZAHL_FIGURENTYPEN:
            raise ValueError(f"Ungueltige Figuren-ID: {self.typ!r}")
        if self.spezial is not None and self.spezial not in SPEZIALFAEHIGKEITEN:
            raise ValueError(f"Ungueltige Spezialfaehigkeit: {self.spezial!r}")
