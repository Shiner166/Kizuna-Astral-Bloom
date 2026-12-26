"""Deterministische Astral-Akademie mit echten Spielregeln.

Die Lektionen sind kleine unabhängige Übungsstände, keine neuen
Match-3-Regeln. Auch die filmischen Szenen und Kaskaden entstehen durch
Spielzustand.zug() bzw. die regulären Power-up-Methoden.
"""

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from typing import TypeAlias

from spiel.animationen import Animationsschritt, hindernisse_kopieren, stand
from spiel.figur import Figur
from spiel.kombinationen import Position, finde_treffer
from spiel.level import Level
from spiel.spielmodi import TEAMS, teamfelder
from spiel.spielzustand import Spielzustand


Aktion: TypeAlias = tuple[Position, Position] | tuple[str, Position] | str
Feldbild: TypeAlias = tuple[tuple[tuple[int, str | None] | None, ...], ...]

# Alle Felder sind vordefiniert, stabil und verschiebbar. Der Zufall für
# nachfallende Figuren wird zusätzlich vor jeder Übung identisch gesetzt;
# ein Spieler erhält auch beim Wiederholen exakt denselben Lösungsweg.
_BASISFELD = "41621014/42413633/10466112/14155245/20610016/21625211/32553045/46625544"
_KASKADENFELD = "12361504/61131313/22442320/53013626/45512332/21051235/02240611/22151564"
_TAUSCH = ((3, 3), (3, 4))
_DREIER = ((1, 4), (1, 5))
_ZUFALL_NACHFALL = 123

KRAEFTE = ("linie_h", "linie_v", "explosion", "diagonal", "aura", "kreuz", "nova")
KRAFTNAMEN = {
    "linie_h": ("Wellenstrahl", "Wave beam"),
    "linie_v": ("Himmelsstrahl", "Sky beam"),
    "explosion": ("Blütenexplosion", "Petal burst"),
    "diagonal": ("Sternendiagonale", "Star diagonal"),
    "aura": ("Seelen-Aura", "Soul aura"),
    "kreuz": ("Astralkreuz", "Astral cross"),
    "nova": ("Supernova", "Supernova"),
}
_FIGURENNAMEN = ("Aoi", "Yuki", "Hana", "Luna", "Ren", "Kai", "Akio")
_TEAMNAMEN = {
    "flut": ("Aurora-Flut", "Aurora Tide"),
    "hain": ("Blütenhain", "Blossom Grove"),
    "nacht": ("Mondfinsternis", "Lunar Eclipse"),
    "feuer": ("Sonnensturm", "Solar Storm"),
}


def _position(aktion) -> bool:
    return isinstance(aktion, tuple) and len(aktion) == 2 and all(
        type(wert) is int and 0 <= wert < 8 for wert in aktion
    )


def _feldbild(zustand: Spielzustand) -> Feldbild:
    return tuple(
        tuple((f.typ, f.spezial) if f is not None else None for f in reihe)
        for reihe in zustand.feld.figuren
    )


def _mit_typen(feld: str, stellen: dict[Position, int]) -> str:
    """Erstellt aus dem stabilen Grundmotiv einen festen Übungs-Schnappschuss."""
    reihen = [list(r) for r in feld.split("/")]
    for (z, s), typ in stellen.items():
        reihen[z][s] = str(typ)
    return "/".join("".join(r) for r in reihen)


def _kraftbereich(art: str, position: Position, typen: dict[Position, int],
                 aura_typ: int | None = None) -> set[Position]:
    """Die im Unterricht erläuterten sichtbaren Kraftbereiche als Prüfmaske.

    Diese Masken dienen nur der Bewertung. Sie erzeugen weder Treffer noch
    Punkte; beides bleibt ausschließlich Aufgabe des eigentlichen Motors.
    """
    z, s = position
    if art == "linie_h":
        return {(z, x) for x in range(8)}
    if art == "linie_v":
        return {(y, s) for y in range(8)}
    if art == "kreuz":
        return {(z, x) for x in range(8)} | {(y, s) for y in range(8)}
    if art == "diagonal":
        return {(y, x) for y in range(8) for x in range(8) if abs(y-z) == abs(x-s)}
    if art in ("explosion", "nova"):
        radius = 1 if art == "explosion" else 2
        return {(y, x) for y in range(8) for x in range(8)
                if max(abs(y-z), abs(x-s)) <= radius}
    if art == "aura":
        gesucht = typen[position] if aura_typ is None else aura_typ
        return {pos for pos, typ in typen.items() if typ == gesucht} | {position}
    return set()


def _paarbereich(aktion: tuple[Position, Position],
                  aktiv: dict[Position, str], typen: dict[Position, int]) -> set[Position]:
    """Erwarteter Mindestbereich eines getauschten Paars gemäß Lerntext."""
    a, b = aktion
    art_a, art_b = aktiv[a], aktiv[b]
    if art_a == art_b == "aura":
        return set(typen)
    if "aura" in (art_a, art_b):
        partner = b if art_a == "aura" else a
        return {a, b} | set().union(*(
            _kraftbereich(aktiv[partner], pos, typen)
            for pos, typ in typen.items() if typ == typen[partner]
        ))
    linien = {"linie_h", "linie_v"}
    if {art_a, art_b} <= linien:
        return _kraftbereich("kreuz", a, typen)
    if "explosion" in (art_a, art_b) and ({art_a, art_b} & linien):
        return {(z, s) for z in range(8) for s in range(8)
                if any(abs(z-y) <= 1 or abs(s-x) <= 1 for y, x in aktion)}
    if art_a == art_b == "explosion":
        return _kraftbereich("nova", a, typen) | _kraftbereich("nova", b, typen)
    return _kraftbereich(art_a, a, typen) | _kraftbereich(art_b, b, typen)


def _sichtbar_getroffen(schritt: Animationsschritt, erwartet: set[Position]) -> bool:
    """Neue Spezialfiguren dürfen vom erwarteten Trefferbereich erhalten bleiben."""
    return erwartet - set(schritt.spezial_neu) <= schritt.treffer


@dataclass(frozen=True)
class _Vorher:
    """Tatsächliche Daten unmittelbar vor dem Lernzug."""

    feld: Feldbild
    zuege: int
    punkte: int
    lp: int
    bindung: int
    schild: bool
    flueche: frozenset[Position]
    angriffe: int
    abwehr: int
    schwache_treffer: int
    teams: int
    kristalle: int

    @classmethod
    def von(cls, zustand: Spielzustand):
        return cls(
            _feldbild(zustand), zustand.zuege, zustand.punkte,
            zustand.hueter_lp, zustand.bindung_lp, zustand.hueter_schild,
            frozenset(zustand.hueter_felder), zustand.hueter_angriffe,
            zustand.hueter_blockiert,
            zustand.figuren_treffer.get(zustand.hueter_typ, 0),
            zustand.teams_aktiviert, zustand.entfernte_hindernisse,
        )


@dataclass(frozen=True)
class AkademieLektion:
    """Eine beschreibbare Übung mit einer echten Demonstrationsfolge.

    Die sieben Erzeugungslektionen besitzen einen zweiten Schritt auf
    demselben Brett: Die selbst erzeugte Spezialfigur wird aktiviert.
    Ein anderer Zug darf ebenfalls erfolgreich sein, sofern das verlangte
    Ereignis wirklich eintritt. Nach einem Fehlversuch liefert neu() einen
    unabhängigen Neustart und der nächste Versuch bleibt reproduzierbar.

    aktion: zwei Brettpositionen; ("hammer", position); "zeitkristall";
    oder "sternenwirbel". Das globale Shop-Inventar ist nicht beteiligt.
    """

    id: str
    gruppe: str
    titel_de: str
    titel_en: str
    aufgabe_de: str
    aufgabe_en: str
    aktion: Aktion
    pruefung: str
    feld: str = _BASISFELD
    kraefte: tuple[str, ...] = ()
    spezialfiguren: tuple[tuple[Position, str], ...] = ()
    boss: bool = False
    startwerte: tuple[tuple[str, int | bool], ...] = ()
    vorbereiten: tuple[Position, Position] | None = None
    hinder: tuple[Position, ...] = ()
    team: str = ""

    @property
    def kraft(self) -> str | None:
        """Die primäre Kraft für ein optionales Icon in der Oberfläche."""
        return self.kraefte[0] if self.kraefte else None

    @property
    def anzahl_schritte(self) -> int:
        return 2 if self.pruefung in ("erzeugen", "erzeugen_kaskade") else 1

    def aktueller_schritt(self, zustand: Spielzustand) -> int:
        """Die Anzahl bereits erfüllter Teilziele (0 bis anzahl_schritte)."""
        if getattr(zustand, "_akademie_id", None) != self.id:
            return 0
        if self.anzahl_schritte == 2:
            return zustand._akademie_schritt
        return int(self.erfolg(zustand))

    def schritt_erfolg(self, zustand: Spielzustand) -> bool:
        """Die zuletzt versuchte Aktion hat ihr Teilziel wirklich erfüllt."""
        if getattr(zustand, "_akademie_id", None) != self.id:
            return False
        if self.anzahl_schritte == 2:
            return zustand._akademie_teilziel
        return self.erfolg(zustand)

    def _aktivierungszug(self, zustand: Spielzustand, figur: Figur):
        """Findet einen normalen Nachbarn der *konkreten* erzeugten Figur.

        Die Position ist nach echten Fallanimationen nicht fest vorgegeben.
        Für die Demonstration wählen wir einen möglichst deutlichen Effekt,
        bei gleichem Trefferbereich den lexikografisch ersten Nachbarn.
        """
        position = next(((z, s) for z, reihe in enumerate(zustand.feld.figuren)
                         for s, f in enumerate(reihe) if f is figur), None)
        if position is None or figur.spezial != self.kraft:
            return None
        z, s = position
        kandidaten = []
        legale_zuege = zustand.legale_zuege()
        for nachbar in sorted(((z-1, s), (z, s-1), (z, s+1), (z+1, s))):
            if not _position(nachbar):
                continue
            y, x = nachbar
            partner = zustand.feld.figuren[y][x]
            if partner is None or partner.spezial or not (
                (position, nachbar) in legale_zuege or (nachbar, position) in legale_zuege
            ):
                continue
            typen = {(r, c): f.typ for r, reihe in enumerate(zustand.feld.figuren)
                     for c, f in enumerate(reihe) if f is not None}
            typen[position], typen[nachbar] = typen[nachbar], typen[position]
            erwartet = _kraftbereich(self.kraft, nachbar, typen, partner.typ if self.kraft == "aura" else None)
            # Eine Aura soll möglichst eine andere Figurengruppe vorführen.
            anders = self.kraft == "aura" and partner.typ != figur.typ
            kandidaten.append((not anders, -len(erwartet), nachbar))
        return (position, min(kandidaten)[2]) if kandidaten else None

    def lektion_aktion(self, zustand: Spielzustand) -> Aktion | None:
        """Aktuelle Demonstrations-/Hinweisaktion auf dem bestehenden Brett."""
        if getattr(zustand, "_akademie_id", None) != self.id:
            return None
        if self.anzahl_schritte == 1:
            return None if self.erfolg(zustand) else self.aktion
        if zustand._akademie_fehlversuch or zustand._akademie_schritt == 2:
            return None
        if zustand._akademie_schritt == 0:
            return self.aktion
        # Die Brettaktion ist so lange statisch, wie kein gültiger Zug
        # angenommen wird. Keine vollständige Zugsuche pro UI-Frame.
        aktion = zustand._akademie_aktivierungszug
        if aktion is not None:
            (z, s), (y, x) = aktion
            figur = zustand.feld.figuren[z][s]
            partner = zustand.feld.figuren[y][x]
            if (figur is zustand._akademie_spezialfigur and figur.spezial == self.kraft
                    and partner is not None and partner.spezial is None):
                return aktion
        zustand._akademie_aktivierungszug = self._aktivierungszug(
            zustand, zustand._akademie_spezialfigur,
        )
        return zustand._akademie_aktivierungszug

    def lektion_aufgabe(self, zustand: Spielzustand, sprache: str) -> str:
        """Lokalisierter Auftrag für den aktuell sichtbaren Übungsschritt."""
        de = sprache == "de"
        if self.anzahl_schritte == 2 and self.aktueller_schritt(zustand) >= 1:
            kraftname = KRAFTNAMEN[self.kraft][0 if de else 1]
            wirkung = _AKTIVIERUNG[self.kraft][0 if de else 1]
            if de:
                return f"Du hast {kraftname} erzeugt! Tausche genau diese Spezialfigur mit einem normalen Nachbarn. {wirkung}"
            return f"You created {kraftname}! Swap that very special portrait with a normal neighbor. {wirkung}"
        return self.aufgabe_de if de else self.aufgabe_en

    def neu(self) -> Spielzustand:
        """Neuer Übungsstand; keine gemeinsam mutierten Figuren/Zufallsdaten."""
        hindernisse = [
            {"zeile": z, "spalte": s, "schichten": 1}
            for z, s in self.hinder
        ]
        if self.boss:
            # Der echte Wächter wird nur für Kampagnenlevel konstruiert.
            # Die Academy-Sitzung selbst muss außerhalb der Engine die
            # Kampagnenbelohnungen vollständig unterbinden.
            level = Level(
                4, "kapitel.1", 30, 2400, {}, 0, [],
                (2400, 2600, 2800), "kirschblueten", False, "kampagne",
            )
        else:
            level = Level(
                0, "akademie.titel", 30, 100000, {}, len(hindernisse),
                hindernisse, (100000, 110000, 120000),
                "kirschblueten", False, "akademie",
            )
        zustand = Spielzustand(level, zufallswert=0)
        spezial = dict(self.spezialfiguren)
        zustand.feld.figuren = [
            [
                None if (z, s) in self.hinder else Figur(int(typ), spezial.get((z, s)))
                for s, typ in enumerate(reihe)
            ]
            for z, reihe in enumerate(self.feld.split("/"))
        ]
        zustand.feld.zufall.seed(_ZUFALL_NACHFALL)
        for name, wert in self.startwerte:
            setattr(zustand, name, wert)
        if self.vorbereiten:
            # So stammt beispielsweise der vorbereitete Fluch aus einem
            # echten Boss-Gegenschlag, nicht aus einer Modellattrappe.
            if not zustand.zug(*self.vorbereiten):
                raise ValueError(f"Ungültiger Vorbereitungszug: {self.id}")
            zustand.animationsschritte.clear()
        if finde_treffer(zustand.feld.figuren, zustand.feld.hindernisse):
            raise ValueError(f"Instabiles Akademie-Startfeld: {self.id}")
        if not zustand.legale_zuege():
            raise ValueError(f"Kein legaler Akademie-Startzug: {self.id}")
        zustand._akademie_id = self.id
        zustand._akademie_auswertung = None
        zustand._akademie_schritt = 0
        zustand._akademie_teilziel = False
        zustand._akademie_fehlversuch = False
        zustand._akademie_spezialfigur = None
        zustand._akademie_aktivierungszug = None
        return zustand

    def ausfuehren(self, zustand: Spielzustand, aktion: Aktion) -> bool:
        """Verwendet ausschließlich die regulären Engine-Aktionen.

        Der Rückgabewert beschreibt, ob die Aktion *zulässig* war. Ob sie
        das Unterrichtsziel erreicht hat, entscheidet getrennt erfolg().
        """
        if getattr(zustand, "_akademie_id", None) != self.id:
            return False
        mehrstufig = self.anzahl_schritte == 2
        if mehrstufig and (zustand._akademie_fehlversuch or zustand._akademie_schritt >= 2):
            return False
        zustand._akademie_auswertung = None
        zustand._akademie_teilziel = False
        zustand.animationsschritte.clear()
        vorher = _Vorher.von(zustand)
        # Bei einer Aktivierung muss die ausgewählte Figur dasselbe
        # Modellobjekt sein, das im ersten Zug erzeugt und erhalten wurde.
        ziel = zustand._akademie_spezialfigur
        ziel_im_tausch = False
        alte_kraefte = tuple(
            f for reihe in zustand.feld.figuren for f in reihe
            if f is not None and f.spezial == self.kraft
        ) if mehrstufig and zustand._akademie_schritt == 0 else ()
        if (mehrstufig and zustand._akademie_schritt == 1
                and isinstance(aktion, tuple) and len(aktion) == 2
                and _position(aktion[0]) and _position(aktion[1])):
            (z1, s1), (z2, s2) = aktion
            a, b = zustand.feld.figuren[z1][s1], zustand.feld.figuren[z2][s2]
            ziel_im_tausch = bool(ziel is not None and a is not None and b is not None
                                  and ((a is ziel and b.spezial is None)
                                       or (b is ziel and a.spezial is None)))
        if aktion == "zeitkristall":
            gueltig = zustand.zeitkristall()
        elif aktion == "sternenwirbel":
            gueltig = zustand.sternenwirbel()
            if gueltig:
                # Dieselbe Schnappschuss-Animation wie beim normalen Spiel;
                # das Feld selbst wurde ausschließlich vom Motor gemischt.
                zustand.animationsschritte.append(Animationsschritt(
                    "mischen", .32, stand(zustand.feld),
                    hindernisse=hindernisse_kopieren(zustand.feld),
                ))
        elif isinstance(aktion, tuple) and len(aktion) == 2:
            if aktion[0] == "hammer" and _position(aktion[1]):
                gueltig = zustand.hammerschlag(aktion[1])
            elif _position(aktion[0]) and _position(aktion[1]):
                gueltig = zustand.zug(*aktion)
            else:
                return False
        else:
            return False
        if gueltig:
            zustand._akademie_auswertung = (aktion, vorher)
            if mehrstufig:
                if zustand._akademie_schritt == 0 and self._aktion_erfuellt(zustand):
                    # Vorher gab es in diesen Szenen keine Spezialfigur.
                    # Prüfe zusätzlich, dass eine neue Kraft tatsächlich
                    # die gesamte Kaskade überlebt hat: kein Einsetzen von
                    # Ersatzfiguren und kein Rücksetzen des Bretts.
                    for reihe in zustand.feld.figuren:
                        for figur in reihe:
                            if (figur is None or figur.spezial != self.kraft
                                    or any(figur is alt for alt in alte_kraefte)):
                                continue
                            zug = self._aktivierungszug(zustand, figur)
                            if zug is not None:
                                zustand._akademie_spezialfigur = figur
                                zustand._akademie_aktivierungszug = zug
                                zustand._akademie_schritt = 1
                                zustand._akademie_teilziel = True
                                break
                        if zustand._akademie_teilziel:
                            break
                elif (zustand._akademie_schritt == 1 and ziel_im_tausch
                      and self._aktion_erfuellt(zustand, "aktivieren")):
                    zustand._akademie_schritt = 2
                    zustand._akademie_teilziel = True
                if not zustand._akademie_teilziel:
                    # Der zweite Schritt ist bewusst der *nächste* gültige
                    # Zug mit der erzeugten Figur. Eine andere erfolgreiche
                    # Brettaktion ist ein Fehlversuch und erfordert Neustart.
                    zustand._akademie_fehlversuch = True
        return bool(gueltig)

    def erfolg(self, zustand: Spielzustand) -> bool:
        """Erst alle Teilziele zusammen ergeben eine bestandene Lektion."""
        if getattr(zustand, "_akademie_id", None) != self.id:
            return False
        if self.anzahl_schritte == 2:
            return zustand._akademie_schritt == 2 and not zustand._akademie_fehlversuch
        return self._aktion_erfuellt(zustand)

    def _aktion_erfuellt(self, zustand: Spielzustand, pruefung: str | None = None) -> bool:
        """Prüft die tatsächlich erzeugten Trefferereignisse und Zustandsänderungen."""
        if getattr(zustand, "_akademie_id", None) != self.id:
            return False
        ausgewertet = getattr(zustand, "_akademie_auswertung", None)
        if ausgewertet is None:
            return False
        aktion, vorher = ausgewertet
        treffer = [s for s in zustand.animationsschritte if s.art == "treffer"]
        erster = treffer[0] if treffer else None
        angriff = next((s for s in zustand.animationsschritte if s.art == "bossangriff"), None)
        tausch = (
            isinstance(aktion, tuple) and len(aktion) == 2
            and _position(aktion[0]) and _position(aktion[1])
        )
        aktiv_vor = []
        if tausch:
            for z, s in aktion:
                f = vorher.feld[z][s]
                if f and f[1]:
                    aktiv_vor.append(f[1])
        aktiv_nach = Counter(erster.spezial_aktiv.values()) if erster else Counter()
        p = pruefung or self.pruefung

        if p == "dreier":
            return bool(tausch and erster and len(erster.treffer) == 3
                        and not erster.spezial_neu and not erster.spezial_aktiv)
        if p == "kaskade":
            return bool(tausch and len(treffer) >= 3 and zustand.kaskaden >= 3)
        if p == "kristall":
            return bool(tausch and zustand.entfernte_hindernisse > vorher.kristalle)
        if p == "erzeugen":
            return bool(tausch and erster and self.kraft in erster.spezial_neu.values())
        if p == "erzeugen_kaskade":
            return bool(tausch and any(self.kraft in s.spezial_neu.values() for s in treffer[1:]))
        if p == "aktivieren":
            if not (tausch and erster and aktiv_vor == [self.kraft] and aktiv_nach[self.kraft]):
                return False
            typen = {f.ziel: f.typ for f in erster.figuren}
            # Der Spezialstein sitzt nach dem Tausch auf der Position des
            # normalen Nachbarn. Die Aura verwendet dessen früheren Typ.
            pos = next((p for p in aktion if erster.spezial_aktiv.get(p) == self.kraft), None)
            if pos is None:
                return False
            partner = next(p for p in aktion if p != pos)
            aura_typ = typen[partner] if self.kraft == "aura" else None
            return _sichtbar_getroffen(erster, _kraftbereich(self.kraft, pos, typen, aura_typ))
        if p in ("kette", "aura_indirekt"):
            if not (tausch and aktiv_vor == ["linie_h"] and erster):
                return False
            zweite_kraft = self.kraefte[1]
            indirekt = next((pos for pos, art in erster.spezial_aktiv.items()
                             if pos not in aktion and art == zweite_kraft), None)
            strahl = next((pos for pos in aktion
                           if erster.spezial_aktiv.get(pos) == "linie_h"), None)
            if indirekt is None or strahl is None:
                return False
            typen = {f.ziel: f.typ for f in erster.figuren}
            erwartet = (_kraftbereich("linie_h", strahl, typen)
                        | _kraftbereich(zweite_kraft, indirekt, typen))
            return _sichtbar_getroffen(erster, erwartet)
        if p == "paar":
            if not (tausch and erster and Counter(aktiv_vor) == Counter(self.kraefte)
                    and not erster.team and zustand.teams_aktiviert == vorher.teams
                    and all(pos in erster.spezial_aktiv for pos in aktion)):
                return False
            typen = {f.ziel: f.typ for f in erster.figuren}
            return _sichtbar_getroffen(erster, _paarbereich(aktion, erster.spezial_aktiv, typen))
        if p == "team":
            if not (tausch and len(aktiv_vor) == 2 and erster and erster.team == self.team
                    and zustand.teams_aktiviert == vorher.teams + 1):
                return False
            return _sichtbar_getroffen(erster, teamfelder(self.team, *aktion))
        if p == "hammer":
            return bool(isinstance(aktion, tuple) and aktion[0] == "hammer"
                        and erster and aktion[1] in erster.treffer
                        and zustand.punkte > vorher.punkte and zustand.zuege == vorher.zuege)
        if p == "zeitkristall":
            return bool(aktion == "zeitkristall" and vorher.zuege < 95
                        and zustand.zuege == vorher.zuege + 5
                        and _feldbild(zustand) == vorher.feld and zustand.punkte == vorher.punkte)
        if p == "sternenwirbel":
            return bool(aktion == "sternenwirbel" and _feldbild(zustand) != vorher.feld
                        and zustand.zuege == vorher.zuege and zustand.punkte == vorher.punkte
                        and not finde_treffer(zustand.feld.figuren, zustand.feld.hindernisse)
                        and zustand.legale_zuege())
        if p == "boss_warnung":
            return bool(tausch and angriff is None and zustand.hueter_lp > 0
                        and zustand.hueter_angriff_zaehler == 1
                        and zustand.hueter_angriffe == vorher.angriffe)
        if p == "boss_abwehr_schwaeche":
            return bool(tausch and angriff and angriff.boss_abwehr
                        and zustand.bindung_lp == vorher.bindung
                        and zustand.hueter_blockiert == vorher.abwehr + 1
                        and zustand.figuren_treffer.get(zustand.hueter_typ, 0) > vorher.schwache_treffer
                        and all(not s.spezial_aktiv and not s.spezial_neu for s in treffer))
        if p == "boss_abwehr_magie":
            return bool(tausch and angriff and angriff.boss_abwehr
                        and zustand.bindung_lp == vorher.bindung
                        and zustand.hueter_blockiert == vorher.abwehr + 1
                        and zustand.figuren_treffer.get(zustand.hueter_typ, 0) == vorher.schwache_treffer
                        and any(s.spezial_aktiv for s in treffer))
        if p == "boss_fehlschlag":
            return bool(tausch and angriff and not angriff.boss_abwehr and angriff.boss_felder
                        and zustand.bindung_lp < vorher.bindung and zustand.hueter_schild
                        and zustand.hueter_felder == angriff.boss_felder)
        if p == "boss_fluch":
            return bool(tausch and vorher.flueche and not set(aktion) & vorher.flueche
                        and not zustand.hueter_felder and zustand.zuege == vorher.zuege - 1)
        if p == "boss_schild":
            return bool(tausch and vorher.schild and not zustand.hueter_schild
                        and 0 < zustand.hueter_lp < vorher.lp)
        if p == "boss_phase":
            return bool(tausch and zustand.hueter_phase == 2 and vorher.lp * 2 > zustand.hueter_max
                        and any(s.boss_wandel for s in treffer))
        if p == "boss_sieg":
            return bool(tausch and vorher.lp > 0 and zustand.hueter_lp == 0
                        and zustand.ziel_erreicht and zustand.beendet and zustand.gewonnen
                        and any(s.hueter_schaden > 0 for s in treffer))
        return False


# 7 Erzeugungsformen. Die sechsfachen Reihen und das symmetrische Kreuz
# können nicht mit einem einzigen normalen Tausch in einem stabilen Brett
# vorbereitet werden: beim Sechser läge vorher schon eine Dreierreihe vor,
# beim Kreuz müsste die zu tauschende Figur zugleich einer seiner Arme sein.
# Darum bilden sich diese beiden Kräfte im zweiten echten Schwerkraft-Schritt.
_ERZEUGUNG = {
    "linie_h": (
        "03061305/01131243/52300105/30010233/46235021/66246453/61325362/16052511",
        ((2, 3), (3, 3)),
        "Bilde eine horizontale Reihe aus vier gleichen Porträts.",
        "Form a horizontal row of four matching portraits.", False,
    ),
    "linie_v": (
        "54340366/01502416/34306364/32012453/11405413/40353521/10110630/23653152",
        ((3, 2), (3, 3)),
        "Bilde eine vertikale Reihe aus vier gleichen Porträts.",
        "Form a vertical column of four matching portraits.", False,
    ),
    "explosion": (
        "03061305/01131243/52300105/30310033/46205021/66206453/61325362/16052511",
        ((2, 3), (3, 3)),
        "Bilde eine L- oder T-Form aus gleichen Porträts.",
        "Form an L or T shape of matching portraits.", False,
    ),
    "diagonal": (
        "54340366/01502416/34306364/32110453/11400413/40353521/10110630/23653152",
        ((2, 3), (3, 3)),
        "Vervollständige ein Quadrat aus vier gleichen Porträts.",
        "Complete a square of four matching portraits.", False,
    ),
    "aura": (
        "03061305/01131243/52300105/30010033/46235021/66246453/61325362/16052511",
        ((2, 3), (3, 3)),
        "Bilde eine gerade Reihe aus fünf gleichen Porträts.",
        "Form a straight line of five matching portraits.", False,
    ),
    "kreuz": (
        "31161456/51050261/50220463/24305524/11003654/61210530/52103525/44130466",
        ((6, 2), (5, 2)),
        "Löse die untere Dreierreihe. Fallende Porträts bilden danach ein symmetrisches Kreuz.",
        "Clear the lower row of three. Falling portraits will then form a symmetric cross.", True,
    ),
    "nova": (
        "26452151/02656025/54400600/13315542/15200615/31012540/13421524/30012003",
        ((6, 3), (6, 4)),
        "Löse zwei untere Dreierspalten. Beim Fallen entsteht eine Sechserreihe.",
        "Clear two lower columns of three. Falling portraits will form a row of six.", True,
    ),
}

_AKTIVIERUNG = {
    "linie_h": ("Löst die ganze Zeile auf.", "Clears the entire row."),
    "linie_v": ("Löst die ganze Spalte auf.", "Clears the entire column."),
    "explosion": ("Trifft ein 3×3-Feld um die Spezialfigur.", "Hits a 3×3 area around the special portrait."),
    "diagonal": ("Trifft beide Diagonalen der Spezialfigur.", "Hits both diagonals of the special portrait."),
    "aura": ("Trifft alle Porträts vom Typ der normalen Tauschfigur.", "Hits every portrait of the normal swap partner's type."),
    "kreuz": ("Trifft die Zeile und die Spalte der Spezialfigur.", "Hits the row and column of the special portrait."),
    "nova": ("Trifft ein 5×5-Feld um die Spezialfigur.", "Hits a 5×5 area around the special portrait."),
}


def _paarwirkung(a: str, b: str) -> tuple[str, str]:
    if a == b == "aura":
        return "Zwei Auren leeren das gesamte Feld.", "Two auras clear the entire board."
    if "aura" in (a, b):
        return (
            "Jedes Porträt vom Typ des Aura-Partners löst zusätzlich dessen Kraft aus.",
            "Every portrait of the aura partner's type also triggers that power.",
        )
    linien = {"linie_h", "linie_v"}
    if {a, b} <= linien:
        return "Zwei Strahlen treffen eine ganze Zeile und Spalte.", "Two beams hit one full row and column."
    if "explosion" in (a, b) and ({a, b} & linien):
        return (
            "Der Strahl verbreitert die Explosion zu großen Zeilen- und Spaltenbändern.",
            "The beam expands the blast into wide row and column bands.",
        )
    if a == b == "explosion":
        return "Beide Explosionen wachsen jeweils zu einem 5×5-Feld.", "Both blasts expand to a 5×5 area each."
    return "Beide Kraftbereiche werden vereint.", "Both power areas are combined."


@lru_cache(maxsize=1)
def lektionen() -> tuple[AkademieLektion, ...]:
    """Einmalig unveränderliche Aufgabenkataloge bauen; kein Brett-Suchen im UI."""
    liste = [
        AkademieLektion(
            "dreier", "grundlagen", "Drei verbinden", "Match three",
            "Bilde eine Dreierreihe. Ein ungültiger Tausch ohne Treffer kostet keinen Zug.",
            "Form a row of three. An invalid swap without a match costs no move.",
            _DREIER, "dreier",
        ),
        AkademieLektion(
            "kristallsiegel", "grundlagen", "Kristallsiegel lösen", "Clear a crystal seal",
            "Bilde eine Reihe direkt neben dem Kristallsiegel. Siegel sind keine tauschbaren Porträts.",
            "Form a line directly next to the crystal seal. Seals are not swappable portraits.",
            _DREIER, "kristall", hinder=((0, 6),),
        ),
        AkademieLektion(
            "kaskade", "grundlagen", "Dreifachkaskade", "Triple cascade",
            "Löse eine erste Kombination aus. Beobachte mindestens drei Trefferwellen beim Nachfallen.",
            "Trigger the first match. Watch at least three match waves as portraits fall.",
            ((0, 0), (1, 0)), "kaskade", _KASKADENFELD,
        ),
    ]
    for art in KRAEFTE:
        de, en = KRAFTNAMEN[art]
        feld, aktion, aufgabe_de, aufgabe_en, kaskade = _ERZEUGUNG[art]
        liste.append(AkademieLektion(
            "erzeugen_" + art, "erzeugung",
            de + ": Erzeugen & aktivieren", en + ": Create & activate",
            aufgabe_de, aufgabe_en, aktion,
            "erzeugen_kaskade" if kaskade else "erzeugen",
            feld, (art,),
        ))

    spezialfeld = _mit_typen(_BASISFELD, {(3, 3): 0, (3, 4): 2})
    kettenfeld = _mit_typen(spezialfeld, {(3, 6): 5})
    liste.extend((
        AkademieLektion(
            "kettenreaktion", "aktivierung", "Kettenreaktion", "Chain reaction",
            "Aktiviere den Strahl. Er löst eine entfernte Blütenexplosion aus, ohne sie zu tauschen.",
            "Activate the beam. It triggers a distant Petal burst without swapping it.",
            _TAUSCH, "kette", kettenfeld, ("linie_h", "explosion"),
            (((3, 3), "linie_h"), ((3, 6), "explosion")),
        ),
        AkademieLektion(
            "aura_indirekt", "aktivierung", "Indirekte Seelen-Aura", "Indirect Soul aura",
            "Aktiviere den Strahl, nicht die Aura. Eine indirekt getroffene Aura sucht ihren eigenen Porträttyp.",
            "Activate the beam, not the aura. An indirectly hit aura targets its own portrait type.",
            _TAUSCH, "aura_indirekt", kettenfeld, ("linie_h", "aura"),
            (((3, 3), "linie_h"), ((3, 6), "aura")),
        ),
    ))

    # 7 × 8 / 2 = 28 ungeordnete Kraftpaare, einschließlich identischer
    # Spezialkräfte. Aoi und Hana sind bewusst kein registriertes Team.
    for i, a in enumerate(KRAEFTE):
        for b in KRAEFTE[i:]:
            a_de, a_en = KRAFTNAMEN[a]
            b_de, b_en = KRAFTNAMEN[b]
            wirkung_de, wirkung_en = _paarwirkung(a, b)
            liste.append(AkademieLektion(
                f"paar_{a}_{b}", "kombinationen",
                f"{a_de} + {b_de}", f"{a_en} + {b_en}",
                "Tausche beide Spezialfiguren. " + wirkung_de,
                "Swap the two special portraits. " + wirkung_en,
                _TAUSCH, "paar", spezialfeld, (a, b),
                (((3, 3), a), ((3, 4), b)),
            ))

    for (a, b), team in TEAMS.items():
        de, en = _TEAMNAMEN[team]
        partner = f"{_FIGURENNAMEN[a]} + {_FIGURENNAMEN[b]}"
        feld = _mit_typen(_BASISFELD, {(3, 3): a, (3, 4): b})
        liste.append(AkademieLektion(
            "team_" + team, "teams", de, en,
            f"Tausche {partner}, beide als Astralfiguren. Ihre Teamkraft wirkt zusätzlich.",
            f"Swap {partner}, both astral portraits. Their team power activates as a bonus.",
            _TAUSCH, "team", feld, ("linie_h", "linie_v"),
            (((3, 3), "linie_h"), ((3, 4), "linie_v")), team=team,
        ))

    liste.extend((
        AkademieLektion(
            "powerup_hammer", "powerups", "Astralhammer", "Astral hammer",
            "Nutze einen Übungshammer auf einem Porträt. Entferne es ohne einen Spielzug.",
            "Use a training hammer on a portrait. Remove it without spending a move.",
            ("hammer", (3, 3)), "hammer",
        ),
        AkademieLektion(
            "powerup_zeitkristall", "powerups", "Zeitkristall", "Time crystal",
            "Nutze den Zeitkristall und gewinne exakt fünf zusätzliche Züge.",
            "Use the time crystal to gain precisely five extra moves.",
            "zeitkristall", "zeitkristall",
        ),
        AkademieLektion(
            "powerup_sternenwirbel", "powerups", "Sternenwirbel", "Star vortex",
            "Nutze den Sternenwirbel. Das Feld wird ohne Zugverbrauch neu gemischt.",
            "Use the star vortex. The board is shuffled without spending a move.",
            "sternenwirbel", "sternenwirbel",
        ),
        AkademieLektion(
            "boss_warnung", "boss", "Angriffswarnung lesen", "Read the attack warning",
            "Der Wächter greift in zwei Zügen an. Kombiniere drei Porträts; der Zähler sinkt auf eins.",
            "The guardian attacks in two moves. Match three portraits; its countdown drops to one.",
            _DREIER, "boss_warnung", boss=True, startwerte=(("hueter_angriff_zaehler", 2),),
        ),
        AkademieLektion(
            "boss_abwehr_schwaeche", "boss", "Abwehr mit Schwäche", "Defend with weakness",
            "Der Gegenschlag steht bevor! Kombiniere Hana, die Schwäche dieses Wächters.",
            "The counterattack is imminent! Match Hana, this guardian's weakness.",
            _TAUSCH, "boss_abwehr_schwaeche",
            "53231531/01412501/66206042/30342122/10423356/64126245/51230434/61421622",
            boss=True, startwerte=(("hueter_angriff_zaehler", 1),),
        ),
        AkademieLektion(
            "boss_abwehr_magie", "boss", "Abwehr mit Magie", "Defend with magic",
            "Aktiviere den Strahl am letzten Zug vor dem Gegenschlag, auch ohne Hana-Treffer.",
            "Activate the beam on the final move before the counterattack, even without matching Hana.",
            _TAUSCH, "boss_abwehr_magie",
            "21503426/00202065/55336322/64503033/41065362/11322435/05250042/54425215",
            ("linie_h",), (((3, 3), "linie_h"),),
            boss=True, startwerte=(("hueter_angriff_zaehler", 1),),
        ),
        AkademieLektion(
            "boss_fehlschlag", "boss", "Ein versäumter Schutz", "A missed defense",
            "Übung: Tausche ohne Schwäche oder Spezialkraft. Beobachte Schaden, Schild und neuen Fluch.",
            "Practice: swap without a weakness match or power. Observe damage, shield and new curse.",
            _DREIER, "boss_fehlschlag",
            boss=True, startwerte=(("hueter_angriff_zaehler", 1),),
        ),
        AkademieLektion(
            "boss_fluch", "boss", "Fluch umgehen", "Avoid the curse",
            "Wähle zwei nicht verfluchte Nachbarn für eine Kombination. Der Fluch endet nach dem gültigen Zug.",
            "Choose two uncursed neighbors for a match. The curse ends after the valid move.",
            ((2, 6), (3, 6)), "boss_fluch", boss=True,
            startwerte=(("hueter_angriff_zaehler", 1),), vorbereiten=_DREIER,
        ),
        AkademieLektion(
            "boss_schild", "boss", "Schild brechen", "Break the shield",
            "Der Wächter ist geschützt. Brich seinen Schild mit Magie oder einem Schwächetreffer.",
            "The guardian is shielded. Break its shield with magic or a weakness match.",
            _TAUSCH, "boss_schild", spezialfeld, ("linie_h",), (((3, 3), "linie_h"),),
            boss=True, startwerte=(("hueter_schild", True),),
        ),
        AkademieLektion(
            "boss_phase", "boss", "Zweite Phase", "Second phase",
            "Der Wächter hat knapp über halbe LP. Füge Schaden zu und beobachte seine Verwandlung.",
            "The guardian is just above half HP. Deal damage and watch its transformation.",
            _DREIER, "boss_phase", boss=True, startwerte=(("hueter_lp", 51),),
        ),
        AkademieLektion(
            "boss_sieg", "boss", "Wächter besiegen", "Defeat the guardian",
            "Ein letzter Treffer beendet den Kampf. Erreiche das Punktziel und besiege den Wächter.",
            "One last match finishes the battle. Reach the score target and defeat the guardian.",
            _DREIER, "boss_sieg", boss=True,
            startwerte=(("hueter_lp", 1), ("zuege", 1), ("punkte", 2390)),
        ),
    ))
    return tuple(liste)
