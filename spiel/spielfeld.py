"""Spielfeldaufbau, Zuege, Schwerkraft und kontrolliertes Mischen."""

import random
from copy import deepcopy

from spiel.figur import ANZAHL_FIGURENTYPEN, Figur
from spiel.kombinationen import (
    Hindernisfeld,
    Position,
    finde_treffer,
)

SPIELFELD_GROESSE = 8
MAX_ERZEUGUNGSVERSUCHE = 1024


class Spielfeld:
    """Acht-mal-acht-Feld mit injizierbarem Zufallsgenerator."""

    def __init__(
        self,
        zufall: random.Random | None = None,
        hindernisse: list[dict[str, int]] | None = None,
    ) -> None:
        self.zufall = zufall or random.Random()
        self.hindernisse: Hindernisfeld = [
            [0 for _ in range(SPIELFELD_GROESSE)]
            for _ in range(SPIELFELD_GROESSE)
        ]
        for hindernis in hindernisse or []:
            zeile = hindernis["zeile"]
            spalte = hindernis["spalte"]
            schichten = hindernis["schichten"]
            if not (
                0 <= zeile < SPIELFELD_GROESSE
                and 0 <= spalte < SPIELFELD_GROESSE
                and schichten in (1, 2)
            ):
                raise ValueError(f"Ungueltiges Hindernis: {hindernis!r}")
            self.hindernisse[zeile][spalte] = schichten
        self.figuren: list[list[Figur | None]] = []
        self._erzeuge_stabiles_feld()

    def _leeres_feld(self) -> list[list[Figur | None]]:
        return [
            [None for _ in range(SPIELFELD_GROESSE)]
            for z in range(SPIELFELD_GROESSE)
        ]

    def _kann_figur_einfuegen(
        self, figuren: list[list[Figur | None]], zeile: int, spalte: int, typ: int
    ) -> bool:
        if spalte >= 2:
            links_eins = figuren[zeile][spalte - 1]
            links_zwei = figuren[zeile][spalte - 2]
            if (
                links_eins is not None
                and links_zwei is not None
                and not self.hindernisse[zeile][spalte - 1]
                and not self.hindernisse[zeile][spalte - 2]
                and links_eins.typ == links_zwei.typ == typ
            ):
                return False
        if zeile >= 2:
            oben_eins = figuren[zeile - 1][spalte]
            oben_zwei = figuren[zeile - 2][spalte]
            if (
                oben_eins is not None
                and oben_zwei is not None
                and not self.hindernisse[zeile - 1][spalte]
                and not self.hindernisse[zeile - 2][spalte]
                and oben_eins.typ == oben_zwei.typ == typ
            ):
                return False
        if zeile >= 1 and spalte >= 1:
            vorher = ((zeile-1,spalte-1),(zeile-1,spalte),(zeile,spalte-1))
            if all(figuren[z][s] is not None and figuren[z][s].typ == typ and not self.hindernisse[z][s] for z,s in vorher):
                return False
        return True

    def _fuell_zufaellig(
        self, figuren: list[list[Figur | None]]
    ) -> bool:
        for zeile in range(SPIELFELD_GROESSE):
            for spalte in range(SPIELFELD_GROESSE):
                if (
                    self.hindernisse[zeile][spalte]
                    or figuren[zeile][spalte] is not None
                ):
                    continue
                kandidaten = list(range(ANZAHL_FIGURENTYPEN))
                self.zufall.shuffle(kandidaten)
                typ = next(
                    (
                        kandidat
                        for kandidat in kandidaten
                        if self._kann_figur_einfuegen(
                            figuren, zeile, spalte, kandidat
                        )
                    ),
                    None,
                )
                if typ is None:
                    return False
                figuren[zeile][spalte] = Figur(typ)
        return True

    def _erzeuge_stabiles_feld(self) -> None:
        for _ in range(MAX_ERZEUGUNGSVERSUCHE):
            figuren = self._leeres_feld()
            if self._fuell_zufaellig(figuren) and not finde_treffer(
                figuren, self.hindernisse
            ):
                self.figuren = figuren
                if self.hat_legalen_zug():
                    return

        figuren = self._leeres_feld()
        for zeile in range(SPIELFELD_GROESSE):
            for spalte in range(SPIELFELD_GROESSE):
                if not self.hindernisse[zeile][spalte]:
                    typ = (spalte + zeile * 2 + zeile // 2) % ANZAHL_FIGURENTYPEN
                    figuren[zeile][spalte] = Figur(typ)
        if finde_treffer(figuren, self.hindernisse) or not self._hat_legalen_zug_in(figuren):
            raise RuntimeError("Kein geprueftes stabiles Startfeld erzeugbar.")
        self.figuren = figuren

    @staticmethod
    def benachbart(erste: Position, zweite: Position) -> bool:
        return abs(erste[0] - zweite[0]) + abs(erste[1] - zweite[1]) == 1

    def kopie_figuren(self) -> list[list[Figur | None]]:
        """Erzeugt eine tiefe Kopie fuer Simulationen und Tests."""
        return deepcopy(self.figuren)

    def tausche(self, erste: Position, zweite: Position) -> bool:
        """Fuehrt nur legale orthogonale Zuege aus; ungueltige werden zurueckgesetzt."""
        if (
            not self.benachbart(erste, zweite)
            or any(
                not 0 <= wert < SPIELFELD_GROESSE
                for position in (erste, zweite)
                for wert in position
            )
        ):
            return False
        z1, s1 = erste
        z2, s2 = zweite
        if self.hindernisse[z1][s1] or self.hindernisse[z2][s2]:
            return False
        self.figuren[z1][s1], self.figuren[z2][s2] = (
            self.figuren[z2][s2],
            self.figuren[z1][s1],
        )
        if finde_treffer(self.figuren, self.hindernisse):
            return True
        self.figuren[z1][s1], self.figuren[z2][s2] = (
            self.figuren[z2][s2],
            self.figuren[z1][s1],
        )
        return False

    def _treffer_an(self, figuren, zeile: int, spalte: int) -> bool:
        """Prüft nur die zwei vom Tausch betroffenen Reihen, statt das ganze Feld."""
        figur = figuren[zeile][spalte]
        if figur is None:
            return False
        for achse in ((0,1),(1,0)):
            anzahl = 1
            for richtung in (-1,1):
                y, x = zeile + achse[0]*richtung, spalte + achse[1]*richtung
                while 0 <= y < 8 and 0 <= x < 8:
                    andere = figuren[y][x]
                    if self.hindernisse[y][x] or andere is None or andere.typ != figur.typ:
                        break
                    anzahl += 1
                    y += achse[0]*richtung
                    x += achse[1]*richtung
            if anzahl >= 3:
                return True
        for z in (zeile-1,zeile):
            for s in (spalte-1,spalte):
                if 0 <= z < 7 and 0 <= s < 7 and all(
                    figuren[y][x] is not None and figuren[y][x].typ == figur.typ and not self.hindernisse[y][x]
                    for y,x in ((z,s),(z+1,s),(z,s+1),(z+1,s+1))
                ):
                    return True
        return False

    def _hat_legalen_zug_in(self, figuren: list[list[Figur | None]]) -> bool:
        for zeile in range(SPIELFELD_GROESSE):
            for spalte in range(SPIELFELD_GROESSE):
                if self.hindernisse[zeile][spalte]:
                    continue
                for naechste in ((zeile + 1, spalte), (zeile, spalte + 1)):
                    z2, s2 = naechste
                    if z2 >= SPIELFELD_GROESSE or s2 >= SPIELFELD_GROESSE:
                        continue
                    if self.hindernisse[z2][s2]:
                        continue
                    figur = figuren[zeile][spalte]
                    andere = figuren[z2][s2]
                    if figur is None or andere is None:
                        continue
                    if figur.spezial or andere.spezial:
                        return True
                    figuren[zeile][spalte], figuren[z2][s2] = andere, figur
                    hat_treffer = self._treffer_an(figuren, zeile, spalte) or self._treffer_an(figuren, z2, s2)
                    figuren[zeile][spalte], figuren[z2][s2] = figur, andere
                    if hat_treffer:
                        return True
        return False

    def hat_legalen_zug(self) -> bool:
        return self._hat_legalen_zug_in(self.figuren)

    def legale_zuege(self) -> list[tuple[Position, Position]]:
        zuege: list[tuple[Position, Position]] = []
        for zeile in range(SPIELFELD_GROESSE):
            for spalte in range(SPIELFELD_GROESSE):
                for naechste in ((zeile + 1, spalte), (zeile, spalte + 1)):
                    z2, s2 = naechste
                    if (
                        z2 < SPIELFELD_GROESSE
                        and s2 < SPIELFELD_GROESSE
                        and not self.hindernisse[zeile][spalte]
                        and not self.hindernisse[z2][s2]
                    ):
                        figur = self.figuren[zeile][spalte]
                        andere = self.figuren[z2][s2]
                        if figur is None or andere is None:
                            continue
                        if figur.spezial or andere.spezial:
                            zuege.append(((zeile, spalte), (z2, s2)))
                            continue
                        self.figuren[zeile][spalte], self.figuren[z2][s2] = (
                            andere,
                            figur,
                        )
                        if self._treffer_an(self.figuren, zeile, spalte) or self._treffer_an(self.figuren, z2, s2):
                            zuege.append(((zeile, spalte), (z2, s2)))
                        self.figuren[zeile][spalte], self.figuren[z2][s2] = (
                            figur,
                            andere,
                        )
        return zuege

    def schwerkraft_und_auffuellen(self) -> None:
        """Verdichtet jede freie Spaltenstrecke getrennt durch Hindernisse."""
        for spalte in range(SPIELFELD_GROESSE):
            unteres_ende = SPIELFELD_GROESSE - 1
            while unteres_ende >= 0:
                if self.hindernisse[unteres_ende][spalte]:
                    unteres_ende -= 1
                    continue
                oberes_ende = unteres_ende
                while (
                    oberes_ende >= 0
                    and not self.hindernisse[oberes_ende][spalte]
                ):
                    oberes_ende -= 1
                start = oberes_ende + 1
                figuren = [
                    self.figuren[zeile][spalte]
                    for zeile in range(start, unteres_ende + 1)
                    if self.figuren[zeile][spalte] is not None
                ]
                while len(figuren) < unteres_ende - start + 1:
                    figuren.insert(0, Figur(self.zufall.randrange(ANZAHL_FIGURENTYPEN)))
                for index, zeile in enumerate(range(start, unteres_ende + 1)):
                    self.figuren[zeile][spalte] = figuren[index]
                unteres_ende = oberes_ende - 1

    def mische(self) -> bool:
        """Mischt bewegliche Figuren, ohne Hindernisse oder Spezialfiguren zu verlieren."""
        spezialfiguren = {
            (zeile, spalte): figur
            for zeile, reihe in enumerate(self.figuren)
            for spalte, figur in enumerate(reihe)
            if figur is not None and figur.spezial is not None
        }
        for _ in range(MAX_ERZEUGUNGSVERSUCHE):
            figuren = self._leeres_feld()
            for position, figur in spezialfiguren.items():
                figuren[position[0]][position[1]] = deepcopy(figur)
            if self._fuell_zufaellig(figuren) and not finde_treffer(
                figuren, self.hindernisse
            ) and self._hat_legalen_zug_in(figuren):
                self.figuren = figuren
                return True
        return False

    def stabilisiere_sicher(self) -> None:
        """Erzeugt nach einem seltenen Kaskadenlimit ein geprueftes Ersatzfeld."""
        self._erzeuge_stabiles_feld()
