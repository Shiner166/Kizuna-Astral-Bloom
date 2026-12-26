"""Reine, zeitbasierte Animationsdaten für Tausch, Treffer und Schwerkraft."""
from dataclasses import dataclass, field

Position = tuple[int, int]

@dataclass(frozen=True)
class BewegteFigur:
    typ: int
    spezial: str | None
    start: Position
    ziel: Position

@dataclass
class Animationsschritt:
    art: str
    dauer: float
    figuren: list[BewegteFigur]
    treffer: set[Position] = field(default_factory=set)
    hindernisse: list[list[int]] = field(default_factory=list)
    kaskade: int = 0
    spezial_neu: dict[Position, str] = field(default_factory=dict)
    spezial_aktiv: dict[Position, str] = field(default_factory=dict)
    punkte: int = 0
    kombinationen: int = 0
    team: str = ""
    hueter_schaden: int = 0
    boss_schaden: int = 0
    boss_abwehr: bool = False
    boss_angriff: int = 0
    boss_felder: set[Position] = field(default_factory=set)
    boss_wandel: bool = False
    # Die zwei bewusst getauschten Spezialpositionen, vor weiteren Kettenreaktionen.
    kombipartner: tuple[Position, ...] = ()
    # Ultimative Kraft ist Teil des echten ersten Treffers, keine Zusatzsimulation.
    ultimate_typ: int = -1
    ultimate_felder: set[Position] = field(default_factory=set)

def stand(feld, ziele=None):
    """Erstellt unveränderliche Darstellungsdaten, ohne das Feld zu verändern."""
    ziele = ziele or {}
    return [
        BewegteFigur(figur.typ, figur.spezial, (z, s), ziele.get((z,s), (z,s)))
        for z, zeile in enumerate(feld.figuren) for s, figur in enumerate(zeile)
        if figur is not None
    ]

def hindernisse_kopieren(feld):
    return [reihe.copy() for reihe in feld.hindernisse]

def fallbewegungen(feld, urspruenge):
    """Verwendet Objektidentitäten statt gleicher Bildtypen als Bewegungsreferenz."""
    bewegungen = []
    for z, reihe in enumerate(feld.figuren):
        for s, figur in enumerate(reihe):
            if figur is None:
                continue
            start = urspruenge.get(id(figur))
            if start is None:
                oberer_rand = z
                while oberer_rand > 0 and not feld.hindernisse[oberer_rand - 1][s]:
                    oberer_rand -= 1
                # Alle neuen Figuren eines freien Abschnitts starten in Abstand zueinander.
                neue_anzahl = 0
                for r in range(oberer_rand, 8):
                    if feld.hindernisse[r][s]:
                        break
                    aktuelle = feld.figuren[r][s]
                    if aktuelle is not None and id(aktuelle) not in urspruenge:
                        neue_anzahl += 1
                start = (z - neue_anzahl, s)
            bewegungen.append(BewegteFigur(figur.typ, figur.spezial, start, (z,s)))
    return bewegungen
