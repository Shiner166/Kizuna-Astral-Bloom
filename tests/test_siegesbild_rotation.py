"""Jeder echte Sieg erhält genau ein passendes Motiv; Bilder sind Kosmetik."""
from copy import deepcopy

import pygame

from test_siege_v103 import app, _abschluss
from spiel.anwendung import Anwendung
from spiel.siegesoberflaeche import (
    BOSS_SIEG_BILDFOLGE, SIEG_BILDFOLGE, SiegesbildRotation,
)
from spiel.spielmodi import zusatzlevel


def test_folge_ist_abwechslungsreich_auch_beim_moduswechsel():
    rotation = SiegesbildRotation()
    normal = [rotation.waehle(False, lambda _: True) for _ in range(10)]
    assert normal[:5] == list(SIEG_BILDFOLGE)
    assert normal[5:] == normal[:5]
    assert len(set(normal)) == 5

    rotation = SiegesbildRotation()
    boss = [rotation.waehle(True, lambda _: True) for _ in range(5)]
    assert boss == list(BOSS_SIEG_BILDFOLGE)
    assert len(set(boss)) == 4 and "sieg_boss.jpg" in boss

    rotation = SiegesbildRotation()
    bilder = []
    for i, ist_boss in enumerate([False, True, True, False, True] * 4):
        datei = rotation.waehle(ist_boss, lambda _: True)
        if not ist_boss:
            assert datei != "sieg_boss.jpg"
        if i:
            assert datei != bilder[-1]
        bilder.append(datei)


def test_rotation_ueberspringt_fehlende_medien_ohne_absturz():
    rotation = SiegesbildRotation()
    vorhanden = {"sieg_normal.jpg", "sieg_wald.jpg"}
    assert rotation.waehle(False, vorhanden.__contains__) == "sieg_normal.jpg"
    assert rotation.waehle(False, vorhanden.__contains__) == "sieg_wald.jpg"
    assert rotation.waehle(False, vorhanden.__contains__) == "sieg_normal.jpg"
    assert rotation.waehle(True, lambda _: False) is None
    assert rotation.waehle(False, {"sieg_normal.jpg"}.__contains__) == "sieg_normal.jpg"


def test_fuenf_wiederholte_siege_unveraendertes_motiv_waehrend_animation(app):
    dateien = []
    for _ in range(5):
        _abschluss(app, 1)
        datei = app.ergebnis_fortschritt.bilddatei
        assert datei
        dateien.append(datei)
        gespeichert = deepcopy(app.speicherung.daten)
        position = app._siegesbild_rotation.naechstes
        # Wechsel der Animation und erneute Abschlussverarbeitung dürfen
        # weder Motiv, Drehfolge noch Belohnung ändern.
        for zeit in (0., .3, 3.):
            app.ergebnis_zeit = zeit
            app._verarbeite_abschluss()
            app._rendern()
            assert app.ergebnis_fortschritt.bilddatei == datei
            assert app._siegesbild_rotation.naechstes == position
        assert app.speicherung.daten == gespeichert
    assert len(set(dateien)) == 5
    position = app._siegesbild_rotation.naechstes
    _abschluss(app, 1, gewonnen=False, punkte=0)
    assert app.ergebnis_fortschritt.bilddatei is None
    assert app._siegesbild_rotation.naechstes == position
    _abschluss(app, level=zusatzlevel("festival"))
    assert app.ergebnis_fortschritt.bilddatei != dateien[-1]


def test_normale_siege_rotieren_auch_nach_echtem_neustart(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    bilder = []
    for _ in range(3):
        a = Anwendung()
        try:
            a.startbild_zeit = 0
            a.name_eingabe = "Daniel"
            a._profil_bestaetigen()
            a.speicherung.einstieg_abschliessen()
            _abschluss(a, 1)
            bilder.append(a.ergebnis_fortschritt.bilddatei)
        finally:
            pygame.quit()
    assert bilder == list(SIEG_BILDFOLGE[:3])


def test_drei_neue_originale_sind_gross_und_verschieden(app):
    namen = ("sieg_aurora.jpg", "sieg_jubel.jpg", "sieg_sternennacht.jpg")
    bilder = [app.darstellung._originalbild(name) for name in namen]
    assert all(b and b.get_width() >= 1280 and b.get_height() >= 720 for b in bilder)
    assert len({pygame.image.tobytes(b, "RGB") for b in bilder}) == 3
