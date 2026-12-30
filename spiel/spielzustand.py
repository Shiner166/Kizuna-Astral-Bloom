"""Regeln, Wertung und Kaskaden fuer ein einzelnes Level."""

import logging
import random

from spiel.figur import ANZAHL_FIGURENTYPEN, Figur
from spiel.animationen import Animationsschritt, stand, hindernisse_kopieren, fallbewegungen
from spiel.kombinationen import Position, Treffergruppe, finde_treffer, finde_treffergruppen, spezialfaehigkeit_fuer
from spiel.level import Level
from spiel.spielfeld import Spielfeld
from spiel.spielmodi import TEAMS,teamfelder,HUETER_TYPEN,HUETER_KRAEFTE
from spiel.ultimates import ULTIMATE_MAX_LADUNG, ULTIMATE_LIMIT, ULTIMATE_MODI, ultimate_felder, ultimate_typ_gueltig

MAX_KASKADEN = 100
PUNKTE_PRO_FIGUR = 10
LOGGER = logging.getLogger(__name__)


class Spielzustand:
    """Reiner Levelzustand; Darstellung und Eingaben bleiben ausserhalb."""

    def __init__(self, level: Level, zufallswert: int | None = None, boni: dict | None = None) -> None:
        self.level = level
        self.feld = Spielfeld(
            random.Random(zufallswert), hindernisse=level.hindernisse
        )
        self.boni=dict(boni or {}) if level.modus=="kampagne" else {}
        self.zuege = level.zuege+self.boni.get("zuege",0)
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
        self.figuren_treffer = {typ:0 for typ in range(7)}
        self.kraefte_aktiviert = 0
        # Ladungen gelten ausschließlich für die laufende Partie.
        self.ultimate_ladung = [0] * ANZAHL_FIGURENTYPEN
        self.ultimate_verbraucht: set[int] = set()
        # Der letzte Level jeder Welt ist ein Wächterkampf. Spezialkräfte machen Extraschaden.
        self.hueter_max = max(30,level.punkteziel//24) if level.modus=="kampagne" and level.nummer%4==0 else 0
        self.hueter_lp = self.hueter_max
        self.hueter_typ=HUETER_TYPEN[(level.nummer-1)//4] if self.hueter_max else -1
        self.hueter_kraft=HUETER_KRAEFTE[(level.nummer-1)//4] if self.hueter_max else ""
        self.hueter_schild=False
        # Lebenspunkte und Zug-basierte Angriffe sind unabhängig von der Bildrate.
        self.bindung_max=100+self.boni.get("lp",0)
        self.bindung_lp=self.bindung_max
        self.hueter_felder:set[Position]=set()
        self.hueter_index=(level.nummer-1)//4 if self.hueter_max else -1
        self.hueter_angriff_zaehler=4
        self.hueter_angriffe=0
        self.hueter_blockiert=0
        self.anzahl_zuege=0
        self.teams_aktiviert=0
        self.team_aktuell=""

    @property
    def ultimate_rest(self) -> int:
        """Noch verfügbares Gesamtbudget: höchstens zwei Künste pro Partie."""
        if self.level.modus not in ULTIMATE_MODI:
            return 0
        return max(0, ULTIMATE_LIMIT - len(self.ultimate_verbraucht))

    def ultimate_bereit(self, typ: int) -> bool:
        """Eine Figur kann ihre aufgeladene Kunst genau einmal einsetzen."""
        return (ultimate_typ_gueltig(typ) and self.ultimate_rest > 0
                and not self.beendet and self.zuege > 0 and self.bindung_lp > 0
                and typ not in self.ultimate_verbraucht
                and self.ultimate_ladung[typ] >= ULTIMATE_MAX_LADUNG)

    def astralsegen_moeglich(self, typ: int) -> bool:
        """Nur unbenutzte nicht volle Ultimates in einer laufenden Partie."""
        return (ultimate_typ_gueltig(typ) and self.ultimate_rest > 0
                and not self.beendet and self.zuege > 0 and self.bindung_lp > 0
                and typ not in self.ultimate_verbraucht
                and self.ultimate_ladung[typ] < ULTIMATE_MAX_LADUNG)

    def astralsegen(self, typ: int) -> bool:
        """Füllt eine Ladung, ohne Angriff, Zug oder Ultimate-Budget zu verbrauchen."""
        if not self.astralsegen_moeglich(typ):
            return False
        self.ultimate_ladung[typ] = ULTIMATE_MAX_LADUNG
        return True

    def ultimate_aktivieren(self, typ: int) -> bool:
        """Löst die Astralkunst zugkostenfrei mit regulärer Trefferwertung aus."""
        if not self.ultimate_bereit(typ):
            return False
        felder = ultimate_felder(self.feld, typ)
        if not felder:
            return False
        self.animationsschritte.clear()
        self.ultimate_ladung[typ] = 0
        self.ultimate_verbraucht.add(typ)
        self._startzelle = self._zielzelle = None
        self.team_aktuell = ""
        self._aufloesen(felder, ultimate_typ=typ)
        return True

    @property
    def hueter_phase(self) -> int:
        return 2 if self.hueter_max and 0 < self.hueter_lp * 2 <= self.hueter_max else 1

    @property
    def hueter_angriffsschaden(self) -> int:
        return (14,17,19,21,24)[max(0,self.hueter_index)] + (6 if self.hueter_phase==2 else 0)

    def legale_zuege(self):
        """Es bleibt immer ein Zug möglich; Flüche blockieren nur den Tausch."""
        return [zug for zug in self.feld.legale_zuege() if not (set(zug)&self.hueter_felder)]

    def _boss_feldangriff(self) -> set[Position]:
        """Wächter belegen ein eigenes Muster für genau einen gültigen Zug.
        Ein geschützter legaler Zug verhindert das Blockieren der gesamten Partie.
        Felder bleiben befüllbar und Kristallziele werden nicht verändert.
        """
        zuege=self.feld.legale_zuege()
        if not zuege:return set()
        geschützt=set(zuege[0])
        z,c=3,3
        i=self.hueter_index
        offset=self.hueter_angriffe%3-1
        if i==0: muster=[(2+offset,2),(4,5+offset),(5,1)]
        elif i==1:muster=[(3+offset,x) for x in range(1,7)]
        elif i==2:muster=[(x,3+offset) for x in range(1,7)]
        elif i==3:muster=[(x,x+offset) for x in range(1,7)]
        else:muster=[(z,c),(z-1,c),(z+1,c),(z,c-1),(z,c+1),(z-2,c),(z,c+2)]
        erlaubt=[p for p in muster if p not in geschützt and all(0<=v<8 for v in p) and not self.feld.hindernisse[p[0]][p[1]]]
        limit=(2,3,3,4,4)[i]+(self.hueter_phase==2)
        if not erlaubt:erlaubt=[(z,s) for z in range(8) for s in range(8) if (z,s) not in geschützt and not self.feld.hindernisse[z][s]]
        return set(erlaubt[:limit])

    def _boss_gegenschlag(self, abwehr: bool, drohschaden: int | None = None) -> None:
        """Nur gültige verbrauchte Züge lösen einen angekündigten Angriff aus."""
        if not self.hueter_lp or self.beendet:
            return
        self.hueter_angriff_zaehler -= 1
        if self.hueter_angriff_zaehler > 0:
            return
        self.hueter_angriffe += 1
        schaden=0 if abwehr else min(self.bindung_lp,self.hueter_angriffsschaden if drohschaden is None else drohschaden)
        self.bindung_lp -= schaden
        if abwehr:
            self.hueter_blockiert += 1
            self.punkte += 25+self.level.nummer*5
            self.hueter_schild=False
            self.hueter_felder.clear()
        else:
            self.hueter_schild=True
            self.hueter_felder=self._boss_feldangriff()
        self.animationsschritte.append(Animationsschritt(
            "bossangriff",1.20,stand(self.feld),hindernisse=hindernisse_kopieren(self.feld),
            boss_schaden=schaden,boss_abwehr=abwehr,boss_angriff=self.hueter_index,boss_felder=set(self.hueter_felder),
            punkte=25+self.level.nummer*5 if abwehr else 0))
        self.hueter_angriff_zaehler=4-(self.hueter_phase==2)
        if self.bindung_lp<=0:
            self.beendet=True
            self.gewonnen=self.ziel_erreicht=False

    def ziele_erreicht(self) -> bool:
        """Prueft Punktziel und alle zusaetzlichen Sammelziele."""
        sammelziele_erreicht = all(
            self.gesammelt.get(typ, 0) >= menge
            for typ, menge in self.level.sammelziele.items()
        )
        return (
            self.bindung_lp > 0
            and self.punkte >= self.level.punkteziel
            and self.hueter_lp == 0
            and sammelziele_erreicht
            and self.entfernte_hindernisse >= self.level.hindernisziel
        )

    def _pruefe_abschluss(self) -> None:
        """Nach dem Ziel darf weitergespielt werden, bis drei Sterne oder Zugende erreicht sind."""
        if self.level.modus=="endlos":
            self.ziel_erreicht=True
            self.gewonnen=False
            self.beendet=False
            return
        self.ziel_erreicht = self.ziele_erreicht()
        self.gewonnen = self.ziel_erreicht
        self.beendet = self.zuege <= 0 or (self.ziel_erreicht and self.punkte >= self.level.sterne[2])

    def abschliessen(self) -> bool:
        if self.beendet or (self.level.modus!="endlos" and not self.ziele_erreicht()):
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
        *, ultimate_laden: bool = False, ultimate_typ: int = -1,
    ) -> None:
        """Löst jede Welle auf, erhält neue Spezialfiguren und dokumentiert ihre Effekte."""
        self.automatisch_gemischt = False
        treffer = set(startfelder or ())
        gruppen = list(neue_spezialgruppen or [])
        bereits_aktiviert = dict(bereits_aktiviert or {})
        self.kaskaden = 0
        while treffer and self.kaskaden < MAX_KASKADEN:
            self.kaskaden += 1
            ultimativ = self.kaskaden == 1 and ultimate_typ_gueltig(ultimate_typ)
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
            avatar=self.boni.get("avatar",-1)
            avatar_treffer=sum(1 for _,f in entfernte if f.typ==avatar)
            punkte = len(entfernte)*PUNKTE_PRO_FIGUR*min(self.kaskaden,5)
            punkte+=avatar_treffer*self.boni.get("match",0)
            if avatar_treffer and aktiv:
                punkte+=10*self.boni.get("meister",0)*len(aktiv)
                if self.hueter_lp:self.bindung_lp=min(self.bindung_max,self.bindung_lp+self.boni.get("heilung",0))
            schritt = Animationsschritt("treffer", .34 if aktiv or neu_erzeugt else .24, stand(self.feld), set(zu_entfernen), hindernisse_kopieren(self.feld), self.kaskaden, neu_erzeugt, aktiv, punkte, max(1,len(finde_treffergruppen(self.feld.figuren,self.feld.hindernisse))))
            if ultimativ:
                schritt.ultimate_typ = ultimate_typ
                schritt.ultimate_felder = set(treffer)
                schritt.dauer = .48
            # Nur das im Zug bewusst getauschte Paar, nicht ausgelöste Folgekräfte.
            if self.kaskaden == 1 and len(bereits_aktiviert) == 2:
                schritt.kombipartner = tuple(bereits_aktiviert)
            self.animationsschritte.append(schritt)
            self.kraefte_aktiviert += len(aktiv) + int(ultimativ)
            if self.team_aktuell:
                schritt.team=self.team_aktuell
                schritt.punkte+=100
                punkte+=100
                self.teams_aktiviert+=1
                self.team_aktuell=""
            if self.hueter_lp:
                schwach=sum(1 for _,f in entfernte if f.typ==self.hueter_typ)
                kraftbonus=5*sum(art==self.hueter_kraft for art in aktiv.values())
                phase_vor=self.hueter_phase
                schaden=max(1,len(entfernte)*min(self.kaskaden,3)//2)+6*len(aktiv)+2*len(neu_erzeugt)+schwach*2+kraftbonus
                schaden+=self.boni.get("schaden",0)
                # Auch ein Ultimate durchbricht den Wächterschild als Spezialkraft.
                if ultimativ:schaden+=6
                if avatar_treffer and aktiv:schaden+=self.boni.get("meister",0)*len(aktiv)
                if self.hueter_schild:
                    if schwach or aktiv or ultimativ:self.hueter_schild=False
                    else:schaden=max(1,schaden//2)
                schritt.hueter_schaden=min(schaden,self.hueter_lp)
                self.hueter_lp=max(0,self.hueter_lp-schaden)
                schritt.boss_wandel=phase_vor==1 and self.hueter_phase==2
                if self.hueter_lp==0:
                    self.hueter_schild=False
                    self.hueter_felder.clear()
                    # Ein besiegter Wächter liefert einen klaren Kampfbonus genau einmal.
                    bonus=self.level.punkteziel//4
                    schritt.punkte+=bonus
                    punkte+=bonus
            for (z,s),figur in entfernte:
                self.figuren_treffer[figur.typ] += 1
                # Nur tatsächlich entfernte Figuren eines gültigen Tauschs laden
                # die Künste, auch in Folgekaskaden; Booster und Künste niemals.
                if ultimate_laden and ultimate_typ == -1 and self.ultimate_rest and figur.typ not in self.ultimate_verbraucht:
                    self.ultimate_ladung[figur.typ] = min(ULTIMATE_MAX_LADUNG, self.ultimate_ladung[figur.typ] + 1)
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
        if self.hueter_felder and not self.legale_zuege():self.hueter_felder.clear()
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
        if erste in self.hueter_felder or zweite in self.hueter_felder:return False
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

        self.hueter_felder.clear()
        self.anzahl_zuege+=1
        if self.level.modus!="endlos":self.zuege -= 1
        drohschaden=self.hueter_angriffsschaden if self.hueter_max else 0
        schwach_vor=self.figuren_treffer.get(self.hueter_typ,0)
        kraefte_vor=self.kraefte_aktiviert
        self.team_aktuell=""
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
            team=TEAMS.get(tuple(sorted((figur_a.typ,figur_b.typ))))
            if team:
                self.team_aktuell=team
                startfelder.update(teamfelder(team,erste,zweite))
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
        self._aufloesen(startfelder, neue_spezialgruppen, aktiviert, ultimate_laden=True)
        abwehr=(self.figuren_treffer.get(self.hueter_typ,0)>schwach_vor or self.kraefte_aktiviert>kraefte_vor or any(s.spezial_neu for s in self.animationsschritte))
        self._boss_gegenschlag(abwehr,drohschaden)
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
        gemischt=self.feld.mische()
        if self.hueter_felder and not self.legale_zuege():self.hueter_felder.clear()
        return gemischt
