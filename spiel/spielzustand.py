"""Regeln, Wertung und Kaskaden fuer ein einzelnes Level."""

import logging
import random

from spiel.figur import Figur
from spiel.animationen import Animationsschritt, stand, hindernisse_kopieren, fallbewegungen
from spiel.kombinationen import Position, Treffergruppe, finde_treffer, finde_treffergruppen, spezialfaehigkeit_fuer
from spiel.level import Level
from spiel.spielfeld import Spielfeld

MAX_KASKADEN = 100
PUNKTE_PRO_FIGUR = 10
LOGGER = logging.getLogger(__name__)


class Spielzustand:
    """Reiner Levelzustand; Darstellung und Eingaben bleiben ausserhalb."""

    def __init__(self, level: Level, zufallswert: int | None = None) -> None:
        self.level = level
        self.feld = Spielfeld(
            random.Random(zufallswert), hindernisse=level.hindernisse
        )
        self.zuege = level.zuege
        self.punkte = 0
        self.gesammelt = {typ: 0 for typ in level.sammelziele}
        self.entfernte_hindernisse = 0
        self.kaskaden = 0
        self.beendet = False
        self.gewonnen = False
        self.automatisch_gemischt = False
        self.letzte_treffer: set[Position] = set()
        self.animationsschritte: list[Animationsschritt] = []
        self.ziel_erreicht = False

    def ziele_erreicht(self) -> bool:
        """Prueft Punktziel und alle zusaetzlichen Sammelziele."""
        sammelziele_erreicht = all(
            self.gesammelt.get(typ, 0) >= menge
            for typ, menge in self.level.sammelziele.items()
        )
        return (
            self.punkte >= self.level.punkteziel
            and sammelziele_erreicht
            and self.entfernte_hindernisse >= self.level.hindernisziel
        )

    def _pruefe_abschluss(self) -> None:
        """Nach dem Ziel darf weitergespielt werden, bis drei Sterne oder Zugende erreicht sind."""
        self.ziel_erreicht = self.ziele_erreicht()
        self.gewonnen = self.ziel_erreicht
        self.beendet = self.zuege <= 0 or (self.ziel_erreicht and self.punkte >= self.level.sterne[2])

    def abschliessen(self) -> bool:
        if self.beendet or not self.ziele_erreicht():
            return False
        self.ziel_erreicht = self.gewonnen = self.beendet = True
        return True

    def _spezialeffekt(self, position: Position) -> set[Position]:
        zeile, spalte = position
        figur = self.feld.figuren[zeile][spalte]
        if figur is None:
            return set()
        if figur.spezial == "linie_h":
            return {(zeile, x) for x in range(8)}
        if figur.spezial == "linie_v":
            return {(x, spalte) for x in range(8)}
        if figur.spezial == "explosion":
            return {
                (y, x)
                for y in range(max(0, zeile - 1), min(8, zeile + 2))
                for x in range(max(0, spalte - 1), min(8, spalte + 2))
            }
        if figur.spezial == "diagonal":
            return {(z,s) for z in range(8) for s in range(8) if abs(z-zeile)==abs(s-spalte)}
        if figur.spezial == "kreuz":
            return {(zeile,s) for s in range(8)} | {(z,spalte) for z in range(8)}
        if figur.spezial == "nova":
            return {(z,s) for z in range(max(0,zeile-2),min(8,zeile+3)) for s in range(max(0,spalte-2),min(8,spalte+3))}
        if figur.spezial == "aura":
            return {
                (y, x)
                for y in range(8)
                for x in range(8)
                if self.feld.figuren[y][x] is not None
                and self.feld.figuren[y][x].typ == figur.typ
            }
        return set()

    def _kombinationswirkung(
        self, erste: Position, zweite: Position, figur_a: Figur, figur_b: Figur
    ) -> set[Position]:
        """Spezialtauschregeln aus dem Kampagnendesign."""
        alle: set[Position] = set()
        if figur_a.spezial == "aura" and figur_b.spezial == "aura":
            return {
                (zeile, spalte)
                for zeile in range(8)
                for spalte in range(8)
                if self.feld.figuren[zeile][spalte] is not None
            }
        if figur_a.spezial == "aura" or figur_b.spezial == "aura":
            aura, andere = (
                (figur_a, figur_b)
                if figur_a.spezial == "aura"
                else (figur_b, figur_a)
            )
            typ = andere.typ
            for zeile in range(8):
                for spalte in range(8):
                    figur = self.feld.figuren[zeile][spalte]
                    if figur is not None and figur.typ == typ:
                        alle.add((zeile, spalte))
                        # Alle passenden Figuren lösen zusätzlich den Partnereffekt aus.
                        vorher = figur.spezial
                        try:
                            figur.spezial = andere.spezial
                            alle.update(self._spezialeffekt((zeile, spalte)))
                        finally:
                            figur.spezial = vorher
            alle.update((erste, zweite))
            return alle

        spezial_a = figur_a.spezial
        spezial_b = figur_b.spezial
        linien = {"linie_h", "linie_v"}
        if spezial_a in linien and spezial_b in linien:
            return {
                (erste[0], spalte) for spalte in range(8)
            } | {(zeile, erste[1]) for zeile in range(8)}
        if "explosion" in (spezial_a, spezial_b) and (
            "linie_h" in (spezial_a, spezial_b)
            or "linie_v" in (spezial_a, spezial_b)
        ):
            treffer: set[Position] = set()
            for zeile, spalte in (erste, zweite):
                treffer.update((r, x) for r in range(max(0,zeile-1),min(8,zeile+2)) for x in range(8))
                treffer.update((y, c) for c in range(max(0,spalte-1),min(8,spalte+2)) for y in range(8))
                treffer.update(
                    (zeile + delta, spalte + versatz)
                    for delta in (-1, 0, 1)
                    for versatz in (-1, 0, 1)
                    if 0 <= zeile + delta < 8 and 0 <= spalte + versatz < 8
                )
            return treffer
        if spezial_a == "explosion" and spezial_b == "explosion":
            treffer: set[Position] = set()
            for zeile, spalte in (erste, zweite):
                treffer.update(
                    (y, x)
                    for y in range(max(0, zeile - 2), min(8, zeile + 3))
                    for x in range(max(0, spalte - 2), min(8, spalte + 3))
                )
            return treffer
        return self._spezialeffekt(erste) | self._spezialeffekt(zweite)

    def _aufloesen(
        self, startfelder: set[Position] | None = None,
        neue_spezialgruppen: list[tuple[Treffergruppe, str]] | None = None,
        bereits_aktiviert: dict[Position, str] | None = None,
    ) -> None:
        """Löst jede Welle auf, erhält neue Spezialfiguren und dokumentiert ihre Effekte."""
        self.automatisch_gemischt = False
        treffer = set(startfelder or ())
        gruppen = list(neue_spezialgruppen or [])
        bereits_aktiviert = dict(bereits_aktiviert or {})
        self.kaskaden = 0
        while treffer and self.kaskaden < MAX_KASKADEN:
            self.kaskaden += 1
            neu_erzeugt: dict[Position,str] = {}
            # Nur normale Figuren umwandeln; bestehende Spezialfähigkeiten niemals überschreiben.
            for gruppe,spezial in gruppen:
                kandidaten = [pos for pos in sorted(gruppe.felder) if
                    self.feld.figuren[pos[0]][pos[1]] is not None and
                    self.feld.figuren[pos[0]][pos[1]].spezial is None]
                if not kandidaten:
                    continue
                bevorzugt = next((pos for pos in (getattr(self,"_zielzelle",None),getattr(self,"_startzelle",None)) if pos in kandidaten),kandidaten[0])
                z,s = bevorzugt
                self.feld.figuren[z][s].spezial = spezial
                neu_erzeugt[bevorzugt] = spezial
            aktiv = dict(bereits_aktiviert)
            zu_entfernen = set(treffer)
            while True:
                neue_effekte: set[Position] = set()
                for position in sorted(zu_entfernen - set(aktiv) - set(neu_erzeugt)):
                    z,s = position
                    figur = self.feld.figuren[z][s]
                    if figur is not None and figur.spezial:
                        aktiv[position] = figur.spezial
                        neue_effekte.update(self._spezialeffekt(position))
                if not neue_effekte - zu_entfernen:
                    break
                zu_entfernen.update(neue_effekte)
            zu_entfernen.difference_update(neu_erzeugt)
            entfernte = [(pos,self.feld.figuren[pos[0]][pos[1]]) for pos in sorted(zu_entfernen) if self.feld.figuren[pos[0]][pos[1]] is not None]
            punkte = len(entfernte)*PUNKTE_PRO_FIGUR*min(self.kaskaden,5)
            schritt = Animationsschritt("treffer", .34 if aktiv or neu_erzeugt else .24, stand(self.feld), set(zu_entfernen), hindernisse_kopieren(self.feld), self.kaskaden, neu_erzeugt, aktiv, punkte, max(1,len(finde_treffergruppen(self.feld.figuren,self.feld.hindernisse))))
            self.animationsschritte.append(schritt)
            for (z,s),figur in entfernte:
                self.feld.figuren[z][s] = None
                if figur.typ in self.gesammelt:
                    self.gesammelt[figur.typ] += 1
            getroffen = set(zu_entfernen)
            for z,s in tuple(zu_entfernen):
                getroffen.update((y,x) for y,x in ((z-1,s),(z+1,s),(z,s-1),(z,s+1)) if 0<=y<8 and 0<=x<8)
            for z,s in getroffen:
                if self.feld.hindernisse[z][s] > 0:
                    self.feld.hindernisse[z][s] -= 1
                    if self.feld.hindernisse[z][s] == 0:
                        self.entfernte_hindernisse += 1
            self.punkte += punkte
            self.letzte_treffer = {pos for pos,_ in entfernte}
            urspruenge = {id(figur):(z,s) for z,reihe in enumerate(self.feld.figuren) for s,figur in enumerate(reihe) if figur is not None}
            self.feld.schwerkraft_und_auffuellen()
            self.animationsschritte.append(Animationsschritt("fall",.30,fallbewegungen(self.feld,urspruenge),hindernisse=hindernisse_kopieren(self.feld),kaskade=self.kaskaden))
            treffergruppen = finde_treffergruppen(self.feld.figuren,self.feld.hindernisse)
            treffer = set().union(*(gruppe.felder for gruppe in treffergruppen))
            gruppen = [(g,s) for g in treffergruppen if (s:=spezialfaehigkeit_fuer(g))]
            bereits_aktiviert = {}
            # Nach dem direkten Zug haben die nächsten Wellen keine bevorzugte Tauschzelle.
            self._zielzelle = self._startzelle = None
        if treffer:
            LOGGER.error("Kaskadenlimit erreicht; Spielfeld wird sicher stabilisiert.")
            self.feld.stabilisiere_sicher()
        if not self.feld.hat_legalen_zug():
            self.automatisch_gemischt = self.feld.mische()
            if self.automatisch_gemischt:
                self.animationsschritte.append(Animationsschritt("mischen",.32,stand(self.feld),hindernisse=hindernisse_kopieren(self.feld)))
            else:
                LOGGER.error("Kein stabiles Mischfeld erzeugbar.")
        self._pruefe_abschluss()

    def zug(self, erste: Position, zweite: Position) -> bool:
        """Fuehrt einen legalen Tausch inklusive Punkte und Kaskaden aus."""
        self.animationsschritte.clear()
        if self.beendet or self.zuege <= 0 or not self.feld.benachbart(erste, zweite):
            return False
        z1, s1 = erste
        z2, s2 = zweite
        if (
            not all(0 <= wert < 8 for wert in (*erste, *zweite))
            or self.feld.hindernisse[z1][s1]
            or self.feld.hindernisse[z2][s2]
        ):
            return False
        figur_a = self.feld.figuren[z1][s1]
        figur_b = self.feld.figuren[z2][s2]
        if figur_a is None or figur_b is None:
            return False
        self.animationsschritte.append(Animationsschritt("tausch", 0.17, stand(self.feld, {erste: zweite, zweite: erste}), hindernisse=hindernisse_kopieren(self.feld)))
        self.feld.figuren[z1][s1], self.feld.figuren[z2][s2] = figur_b, figur_a
        treffergruppen = finde_treffergruppen(
            self.feld.figuren, self.feld.hindernisse
        )
        spezialtausch = bool(figur_a.spezial or figur_b.spezial)
        if not treffergruppen and not spezialtausch:
            self.animationsschritte.append(Animationsschritt("tausch", 0.17, stand(self.feld, {erste: zweite, zweite: erste}), hindernisse=hindernisse_kopieren(self.feld)))
            self.feld.figuren[z1][s1], self.feld.figuren[z2][s2] = figur_a, figur_b
            return False

        self.zuege -= 1
        self._startzelle = erste
        self._zielzelle = zweite
        neue_spezialgruppen = [
            (gruppe, spezial)
            for gruppe in treffergruppen
            if (spezial := spezialfaehigkeit_fuer(gruppe)) is not None
        ]
        aktiviert = {}
        if figur_a.spezial and figur_b.spezial:
            aktiviert = {erste: figur_b.spezial, zweite: figur_a.spezial}
            startfelder = self._kombinationswirkung(
                erste, zweite, figur_b, figur_a
            )
            neue_spezialgruppen = []
        elif figur_a.spezial or figur_b.spezial:
            spezial_position = zweite if figur_a.spezial else erste
            normale_figur = figur_b if figur_a.spezial else figur_a
            aktiviert[spezial_position] = (figur_a.spezial or figur_b.spezial)
            if (
                (figur_a.spezial == "aura" or figur_b.spezial == "aura")
                and normale_figur.spezial is None
            ):
                startfelder = {
                    (zeile, spalte)
                    for zeile in range(8)
                    for spalte in range(8)
                    if self.feld.figuren[zeile][spalte] is not None
                    and self.feld.figuren[zeile][spalte].typ == normale_figur.typ
                }
                startfelder.add(spezial_position)
            else:
                startfelder = self._spezialeffekt(spezial_position)
            if treffergruppen:
                startfelder.update(
                    set().union(*(gruppe.felder for gruppe in treffergruppen))
                )
        else:
            startfelder = set().union(
                *(gruppe.felder for gruppe in treffergruppen)
            )
        self._aufloesen(startfelder, neue_spezialgruppen, aktiviert)
        return True

    def hammerschlag(self, position: Position) -> bool:
        """Entfernt eine Figur ohne Zugkosten und wertet Folgekaskaden normal."""
        if self.beendet or not all(0 <= wert < 8 for wert in position):
            return False
        zeile, spalte = position
        if (
            self.feld.hindernisse[zeile][spalte]
            or self.feld.figuren[zeile][spalte] is None
        ):
            return False
        self.animationsschritte.clear()
        self._aufloesen({position})
        return True

    def zeitkristall(self) -> bool:
        """Gibt bis zu 99 Zuege, jedoch nicht nach einem Levelende."""
        if self.beendet or self.zuege >= 99:
            return False
        self.zuege = min(99, self.zuege + 5)
        return True

    def sternenwirbel(self) -> bool:
        """Mischt nur ein stabiles, laufendes Feld ohne Wertung neu."""
        if self.beendet or finde_treffer(
            self.feld.figuren, self.feld.hindernisse
        ):
            return False
        return self.feld.mische()
