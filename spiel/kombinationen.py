"""Erkennung zusammenhaengender Treffergruppen ohne Abhaengigkeit von Pygame."""

from dataclasses import dataclass, field

from spiel.figur import Figur

Position = tuple[int, int]
Figurenfeld = list[list[Figur | None]]
Hindernisfeld = list[list[int]]


@dataclass
class Treffergruppe:
    """Vereinigung sich ueberschneidender horizontaler und vertikaler Reihen."""

    felder: set[Position] = field(default_factory=set)
    laeufe: list[tuple[str, set[Position]]] = field(default_factory=list)


def _finde_lauefe(
    figuren: Figurenfeld, hindernisse: Hindernisfeld | None = None
) -> list[tuple[str, set[Position]]]:
    """Liefert alle maximalen Reihen gleicher Typen ab drei Figuren."""
    hoehe = len(figuren)
    breite = len(figuren[0]) if hoehe else 0
    laeufe: list[tuple[str, set[Position]]] = []

    for zeile in range(hoehe):
        start = 0
        while start < breite:
            figur = figuren[zeile][start]
            if figur is None or (
                hindernisse is not None and hindernisse[zeile][start] > 0
            ):
                start += 1
                continue
            ende = start + 1
            while ende < breite:
                naechste = figuren[zeile][ende]
                if (
                    naechste is None
                    or naechste.typ != figur.typ
                    or (hindernisse is not None and hindernisse[zeile][ende] > 0)
                ):
                    break
                ende += 1
            if ende - start >= 3:
                laeufe.append(
                    ("h", {(zeile, spalte) for spalte in range(start, ende)})
                )
            start = ende

    for spalte in range(breite):
        start = 0
        while start < hoehe:
            figur = figuren[start][spalte]
            if figur is None or (
                hindernisse is not None and hindernisse[start][spalte] > 0
            ):
                start += 1
                continue
            ende = start + 1
            while ende < hoehe:
                naechste = figuren[ende][spalte]
                if (
                    naechste is None
                    or naechste.typ != figur.typ
                    or (hindernisse is not None and hindernisse[ende][spalte] > 0)
                ):
                    break
                ende += 1
            if ende - start >= 3:
                laeufe.append(
                    ("v", {(zeile, spalte) for zeile in range(start, ende)})
                )
            start = ende
    # Vier gleiche Porträts im Quadrat bilden eine eigene Spezialkombination.
    for zeile in range(hoehe - 1):
        for spalte in range(breite - 1):
            felder = {(zeile, spalte), (zeile+1, spalte), (zeile, spalte+1), (zeile+1, spalte+1)}
            figur = figuren[zeile][spalte]
            if figur is not None and all(
                figuren[z][s] is not None and figuren[z][s].typ == figur.typ
                and (hindernisse is None or not hindernisse[z][s]) for z,s in felder
            ):
                laeufe.append(("q", felder))
    return laeufe


def finde_treffergruppen(
    figuren: Figurenfeld, hindernisse: Hindernisfeld | None = None
) -> list[Treffergruppe]:
    """Gruppiert Reihen, die sich mindestens in einer Zelle ueberschneiden."""
    gruppen: list[Treffergruppe] = []
    for ausrichtung, felder in _finde_lauefe(figuren, hindernisse):
        passend = [
            gruppe for gruppe in gruppen if gruppe.felder.intersection(felder)
        ]
        if not passend:
            gruppen.append(Treffergruppe(set(felder), [(ausrichtung, felder)]))
            continue
        hauptgruppe = passend[0]
        hauptgruppe.felder.update(felder)
        hauptgruppe.laeufe.append((ausrichtung, felder))
        for weitere in passend[1:]:
            hauptgruppe.felder.update(weitere.felder)
            hauptgruppe.laeufe.extend(weitere.laeufe)
            gruppen.remove(weitere)
    return gruppen


def finde_treffer(
    figuren: Figurenfeld, hindernisse: Hindernisfeld | None = None
) -> set[Position]:
    """Liefert alle Trefferzellen dedupliziert."""
    return set().union(
        *(gruppe.felder for gruppe in finde_treffergruppen(figuren, hindernisse))
    )


def spezialfaehigkeit_fuer(gruppe: Treffergruppe) -> str | None:
    """Bestimmt die priorisierte Spezialfigur einer zusammenhaengenden Gruppe."""
    gerade = [(richtung, felder) for richtung, felder in gruppe.laeufe if richtung in ("h","v")]
    if any(len(felder) >= 6 for _, felder in gerade):
        return "nova"
    if any(len(felder) >= 5 for _, felder in gerade):
        return "aura"
    horizontale = [f for r,f in gerade if r=="h"]
    vertikale = [f for r,f in gerade if r=="v"]
    for h in horizontale:
        for v in vertikale:
            for z,s in h & v:
                if {(z,s-1),(z,s+1)} <= h and {(z-1,s),(z+1,s)} <= v:
                    return "kreuz"
    if horizontale and vertikale:
        return "explosion"
    if any(richtung == "q" for richtung,_ in gruppe.laeufe):
        return "diagonal"
    laengster_lauf = max(gerade, key=lambda eintrag: len(eintrag[1]), default=None)
    if laengster_lauf and len(laengster_lauf[1]) >= 4:
        return "linie_h" if laengster_lauf[0] == "h" else "linie_v"
    return None
