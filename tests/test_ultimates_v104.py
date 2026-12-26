"""Regressionen für die sieben charaktergebundenen Astralkünste."""
from dataclasses import replace

import pytest

from spiel.kombinationen import finde_treffer
from spiel.level import Level
from spiel.spielzustand import Spielzustand
from spiel.ultimates import ULTIMATE_MAX_LADUNG, ULTIMATE_LIMIT, ULTIMATES, ultimate_felder


def level(**aenderungen):
    basis = Level(1, "kapitel.1", 99, 100000, {}, 0, [],
                  (100000, 110000, 120000), "kirschblueten")
    return replace(basis, **aenderungen)


def zustand(**aenderungen):
    return Spielzustand(level(**aenderungen), zufallswert=91)


def test_trefferbilder_eindeutig_und_deterministisch():
    s = zustand()
    vorher = s.feld.kopie_figuren()
    zufall = s.feld.zufall.getstate()
    muster = [ultimate_felder(s.feld, typ) for typ in range(7)]
    assert len(set(map(frozenset, muster))) == 7
    assert [len(form) for form in muster] == [16, 16, 13, 16, 15, 16, 16]
    assert [m.ident for m in ULTIMATES] == ["aoi", "yuki", "hana", "luna", "ren", "kai", "akio"]
    assert muster[0] == {(z, c) for z in range(min(z for z, _ in muster[0]),
                                                   min(z for z, _ in muster[0]) + 2)
                         for c in range(8)}
    assert muster[1] == {(z, c) for z in (0, 1, 6, 7) for c in (0, 1, 6, 7)}
    assert any(muster[2] == {(z, c) for z in range(8) for c in range(8)
                            if abs(z - r) + abs(c - s_) <= 2}
               for r in range(2, 6) for s_ in range(2, 6))
    assert muster[3] == {(z, c) for z in range(8) for c in range(8) if z == c or z + c == 7}
    assert any(muster[4] == {(r, c) for c in range(8)} | {(z, s_) for z in range(8)}
               for r in range(8) for s_ in range(8))
    kai = {(z, c) for z in range(8) for c in range(8) if s.feld.figuren[z][c].typ == 5}
    assert kai <= muster[5]
    assert any(muster[6] == {(z, c) for z in range(r, r + 4) for c in range(s_, s_ + 4)}
               for r in range(5) for s_ in range(5))
    assert muster == [ultimate_felder(s.feld, typ) for typ in range(7)]
    assert s.feld.figuren == vorher
    assert s.feld.zufall.getstate() == zufall


@pytest.mark.parametrize("typ", range(7))
def test_jede_kunst_hat_echte_treffer_punkte_sammlung_und_aufladungsschutz(typ):
    s = zustand(sammelziele={t: 100 for t in range(7)})
    s.ultimate_ladung[typ] = ULTIMATE_MAX_LADUNG
    assert s.ultimate_bereit(typ)
    ziele = ultimate_felder(s.feld, typ)
    vorher = s.feld.kopie_figuren()
    zuege = s.zuege
    assert s.ultimate_aktivieren(typ)
    schritt = s.animationsschritte[0]
    assert schritt.art == "treffer"
    assert schritt.ultimate_typ == typ
    assert schritt.ultimate_felder == ziele <= schritt.treffer
    assert schritt.punkte >= 10 * len(ziele)
    assert s.punkte >= schritt.punkte
    assert s.zuege == zuege and s.anzahl_zuege == 0
    assert s.kraefte_aktiviert >= 1
    assert s.ultimate_ladung == [0] * 7
    assert s.ultimate_verbraucht == {typ}
    assert s.ultimate_rest == ULTIMATE_LIMIT - 1
    assert all(s.gesammelt[t] >= sum(vorher[z][c].typ == t for z, c in ziele)
               for t in range(7))
    assert s.gesammelt == s.figuren_treffer
    assert all(a.ultimate_typ == -1 for a in s.animationsschritte[1:])
    assert not finde_treffer(s.feld.figuren, s.feld.hindernisse)
    assert s.feld.hat_legalen_zug()
    assert not s.ultimate_bereit(typ) and not s.ultimate_aktivieren(typ)


def test_laden_nur_echte_treffer_normaler_zuege_inkl_kaskaden():
    s = zustand()
    vorher = s.ultimate_ladung.copy()
    # Eine nicht erlaubte, dennoch benachbarte Tauschrichtung.
    legal = {frozenset(z) for z in s.legale_zuege()}
    ungueltig = next(((z, c), (z, c + 1)) for z in range(8) for c in range(7)
                      if frozenset(((z, c), (z, c + 1))) not in legal)
    assert not s.zug(*ungueltig)
    assert s.ultimate_ladung == vorher
    assert s.hammerschlag((0, 0))
    assert s.ultimate_ladung == vorher
    assert s.sternenwirbel()
    assert s.ultimate_ladung == vorher
    # Über viele gültige Züge alle Ladungen bis zur Obergrenze verfolgen.
    fuellstand = [0] * 7
    for _ in range(40):
        treffer_vor = s.figuren_treffer.copy()
        assert s.zug(*s.legale_zuege()[0])
        fuellstand = [min(ULTIMATE_MAX_LADUNG, fuellstand[t] + s.figuren_treffer[t] - treffer_vor[t])
                      for t in range(7)]
        assert s.ultimate_ladung == fuellstand
    assert max(fuellstand) == ULTIMATE_MAX_LADUNG
    # Auch ein verbrauchter Charakter lädt niemals erneut.
    typ = fuellstand.index(ULTIMATE_MAX_LADUNG)
    assert s.ultimate_aktivieren(typ)
    for _ in range(5):
        assert s.zug(*s.legale_zuege()[0])
    assert s.ultimate_ladung[typ] == 0


def test_budget_und_unzulaessige_aktivierungen():
    s = zustand()
    for typ in (-1, 7, True, 0.0, "0", None):
        assert not s.ultimate_bereit(typ)
        assert not s.ultimate_aktivieren(typ)
        assert not ultimate_felder(s.feld, typ)
    assert not s.ultimate_aktivieren(0)
    s.ultimate_ladung = [ULTIMATE_MAX_LADUNG] * 7
    assert s.ultimate_aktivieren(0)
    assert not s.ultimate_aktivieren(0)
    assert s.ultimate_aktivieren(1)
    assert s.ultimate_rest == 0
    vorher = s.ultimate_ladung.copy()
    figuren = s.feld.kopie_figuren()
    schritte = list(s.animationsschritte)
    assert not s.ultimate_aktivieren(2)
    assert s.ultimate_ladung == vorher and s.feld.figuren == figuren
    assert s.animationsschritte == schritte
    assert not any(s.ultimate_bereit(t) for t in range(7))
    assert s.zug(*s.legale_zuege()[0])
    assert s.ultimate_ladung == vorher


@pytest.mark.parametrize("modus", ["endlos", "atelier", "akademie"])
def test_keine_ultimates_in_geschuetzten_modi(modus):
    s = zustand(modus=modus)
    assert s.ultimate_rest == 0
    assert s.zug(*s.legale_zuege()[0])
    assert s.ultimate_ladung == [0] * 7
    s.ultimate_ladung[0] = ULTIMATE_MAX_LADUNG
    assert not s.ultimate_bereit(0)
    assert not s.ultimate_aktivieren(0)


def test_festival_erlaubt_ultimates_aber_nicht_nach_levelende():
    s = zustand(modus="festival")
    s.ultimate_ladung[0] = ULTIMATE_MAX_LADUNG
    assert s.ultimate_bereit(0)
    s.beendet = True
    assert not s.ultimate_aktivieren(0)
    s.beendet = False
    s.zuege = 0
    assert not s.ultimate_aktivieren(0)
    s.zuege = 5
    s.bindung_lp = 0
    assert not s.ultimate_aktivieren(0)
    s.bindung_lp = s.bindung_max
    assert s.ultimate_aktivieren(0)


def test_yuki_prio_beschaedigt_auch_abgelegene_kristalle():
    hindernisse = [{"zeile": 3, "spalte": 3, "schichten": 2},
                   {"zeile": 4, "spalte": 6, "schichten": 1}]
    s = zustand(hindernisziel=2, hindernisse=hindernisse)
    s.ultimate_ladung[1] = ULTIMATE_MAX_LADUNG
    treffer = ultimate_felder(s.feld, 1)
    assert {(2, 3), (4, 3), (3, 2), (3, 4), (4, 5), (4, 7)} <= treffer
    assert not {(3, 3), (4, 6)} & treffer
    assert s.ultimate_aktivieren(1)
    assert s.feld.hindernisse[3][3] < 2
    assert s.feld.hindernisse[4][6] == 0
    assert s.entfernte_hindernisse >= 1


def test_kunst_loest_vorhandene_spezialfigur_auf_realem_feld_aus():
    s = zustand()
    s.ultimate_ladung[3] = ULTIMATE_MAX_LADUNG
    s.feld.figuren[0][0].spezial = "linie_h"
    assert s.ultimate_aktivieren(3)
    schritt = s.animationsschritte[0]
    assert schritt.ultimate_typ == 3
    assert schritt.spezial_aktiv == {(0, 0): "linie_h"}
    assert {(0, c) for c in range(8)} <= schritt.treffer
    assert s.kraefte_aktiviert >= 2


def test_wachterschild_und_sieg_durch_ultimate():
    s = zustand(nummer=4, punkteziel=150, sterne=(150, 180, 190))
    s.hueter_lp = 1
    s.hueter_schild = True
    s.hueter_felder = {(0, 0), (3, 3)}
    s.hueter_angriff_zaehler = 1
    s.ultimate_ladung[6] = ULTIMATE_MAX_LADUNG
    assert s.ultimate_aktivieren(6)
    schritt = s.animationsschritte[0]
    assert schritt.ultimate_typ == 6 and schritt.hueter_schaden == 1
    assert not s.hueter_schild and s.hueter_lp == 0
    assert not s.hueter_felder and s.hueter_angriffe == 0
    assert s.hueter_angriff_zaehler == 1 and s.bindung_lp == s.bindung_max
    assert s.beendet and s.gewonnen
    # Der beschworene Wächterbonus ist genau einmal und korrekt protokolliert.
    assert s.punkte == sum(a.punkte for a in s.animationsschritte)
