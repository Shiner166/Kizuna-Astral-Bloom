"""Sieben charaktergebundene Astralkünste und ihre deterministischen Trefferbilder.

Die Vorschau verändert weder Figuren noch Zufallsgenerator. Die eigentliche
Auflösung von Treffern, Kristallen und Kaskaden bleibt im normalen Spielmodell.
"""
from dataclasses import dataclass

from spiel.figur import ANZAHL_FIGURENTYPEN
from spiel.kombinationen import Position
from spiel.spielfeld import SPIELFELD_GROESSE, Spielfeld

ULTIMATE_MAX_LADUNG = 12
ULTIMATE_LIMIT = 2
ULTIMATE_MODI = frozenset({"kampagne", "festival"})


@dataclass(frozen=True)
class Ultimate:
    ident: str
    name: tuple[str, str]  # Deutsch, Englisch
    beschreibung: tuple[str, str]
    farbe: tuple[int, int, int]


ULTIMATES = (
    Ultimate("aoi", ("Gezeitenkrone", "Tidal Crown"),
             ("Trifft zwei benachbarte Reihen.", "Hits two adjacent rows."), (73, 185, 255)),
    Ultimate("yuki", ("Kristallwalzer", "Crystal Waltz"),
             ("Trifft bis zu 16 Figuren bei Kristallen, sonst in den Ecken.",
              "Hits up to 16 figures near crystals, otherwise in the corners."), (185, 218, 255)),
    Ultimate("hana", ("Blütenheiligtum", "Blossom Sanctuary"),
             ("Trifft eine Raute aus bis zu 13 Figuren.", "Hits a diamond of up to 13 figures."), (255, 137, 183)),
    Ultimate("luna", ("Mondfinsternis", "Lunar Eclipse"),
             ("Trifft beide großen Diagonalen.", "Hits both main diagonals."), (177, 115, 255)),
    Ultimate("ren", ("Dämmerungsklinge", "Duskblade"),
             ("Trifft eine ganze Reihe und Spalte.", "Hits an entire row and column."), (249, 203, 101)),
    Ultimate("kai", ("Smaragdhain", "Emerald Grove"),
             ("Trifft Kai und die nächsten Figuren bis zum Limit von 16.",
              "Hits Kai and the nearest figures, up to 16."), (84, 226, 176)),
    Ultimate("akio", ("Phönixaufstieg", "Phoenix Ascension"),
             ("Trifft ein großes 4×4-Quadrat.", "Hits a large 4×4 square."), (255, 112, 78)),
)


def ultimate_typ_gueltig(typ: object) -> bool:
    """Boolesche Werte und negative Python-Indizes sind keine Figuren-IDs."""
    return type(typ) is int and 0 <= typ < ANZAHL_FIGURENTYPEN


def _nachbarn(position: Position) -> set[Position]:
    z, s = position
    return {(r, c) for r, c in ((z - 1, s), (z + 1, s), (z, s - 1), (z, s + 1))
            if 0 <= r < SPIELFELD_GROESSE and 0 <= c < SPIELFELD_GROESSE}


def _kristallpunkte(feld: Spielfeld, positionen: set[Position]) -> int:
    """Zählt jeden benachbarten Kristall nur einmal, gewichtet nach Schichten."""
    nachbarn = {p for pos in positionen for p in _nachbarn(pos)}
    return sum(feld.hindernisse[z][s] for z, s in nachbarn)


def ultimate_felder(feld: Spielfeld, typ: int) -> set[Position]:
    """Wählt ein für den Charakter typisches, ausschließlich besetztes Trefferbild.

    Bei mehreren passenden Formen gewinnt die mit den meisten Treffermöglichkeiten
    (Figuren, Kristalle, Spezialfiguren); Gleichstände werden stabil entschieden.
    """
    if not ultimate_typ_gueltig(typ):
        return set()
    n = SPIELFELD_GROESSE
    belegt = {(z, s) for z in range(n) for s in range(n)
              if feld.figuren[z][s] is not None and not feld.hindernisse[z][s]}

    def beste(formen: list[set[Position]]) -> set[Position]:
        def wert(form: set[Position]) -> tuple[int, int, int, int]:
            kristalle = _kristallpunkte(feld, form)
            spezial = sum(bool(feld.figuren[z][s].spezial) for z, s in form)
            eigene = sum(feld.figuren[z][s].typ == typ for z, s in form)
            return len(form) + kristalle + spezial, kristalle, len(form), eigene
        return max((form & belegt for form in formen), key=wert, default=set())

    if not belegt:
        return set()

    if typ == 0:  # Aoi – zwei volle Wellen.
        treffer = beste([{(z, s) for z in (r, r + 1) for s in range(n)} for r in range(n - 1)])
    elif typ == 1:  # Yuki – Frost breitet sich zuerst entlang der Kristalle aus.
        def frostwert(pos: Position) -> tuple[int, int, int, Position]:
            z, s = pos
            rz, rs = min(z, n - 1 - z), min(s, n - 1 - s)
            return -_kristallpunkte(feld, {pos}), max(rz, rs), rz + rs, pos
        treffer = set(sorted(belegt, key=frostwert)[:16])
    elif typ == 2:  # Hana – eine geschlossene Blüte in Rautenform.
        treffer = beste([{(z, s) for z in range(n) for s in range(n)
                         if abs(z - r) + abs(s - c) <= 2}
                        for r in range(2, n - 2) for c in range(2, n - 2)])
    elif typ == 3:  # Luna – beide Diagonalen treffen sich in der Finsternis.
        treffer = {(z, s) for z, s in belegt if z == s or z + s == n - 1}
    elif typ == 4:  # Ren – horizontale und vertikale Klinge gleichzeitig.
        treffer = beste([{(r, s) for s in range(n)} | {(z, c) for z in range(n)}
                         for r in range(n) for c in range(n)])
    elif typ == 5:  # Kai – ein Hain wächst aus allen Kai-Figuren.
        wurzeln = {p for p in belegt if feld.figuren[p[0]][p[1]].typ == typ}
        if not wurzeln:
            # Auch wenn gerade kein Kai-Symbol existiert, wirkt die volle Kraft.
            wurzeln = {min(belegt, key=lambda p: (abs(p[0] - 3) + abs(p[1] - 3), p))}

        def hainwert(pos: Position) -> tuple[int, int, Position]:
            abstand = min(abs(pos[0] - z) + abs(pos[1] - s) for z, s in wurzeln)
            return abstand, -_kristallpunkte(feld, {pos}), pos
        treffer = set(sorted(belegt, key=hainwert)[:16])
    else:  # Akio – ein dichter Phönix-Feuersturm.
        treffer = beste([{(r + z, c + s) for z in range(4) for s in range(4)}
                         for r in range(n - 3) for c in range(n - 3)])

    # Selbst ein stark von Kristallen eingeschlossenes Feld bleibt benutzbar.
    return treffer or {min(belegt)}
