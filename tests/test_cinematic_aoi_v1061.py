"""Integration des Aoi-Kinotons mit Kampftaktung und Übung."""
import pygame
import pytest

from test_cinematic_aoi_v106 import app, _kampf
from spiel.aoikinematik import AOI_KINO_VOLL, AOI_KINO_KURZ
from spiel.ultimates import ULTIMATE_MAX_LADUNG


def _protokoll(a, monkeypatch):
    ereignisse = []
    monkeypatch.setattr(a.audio, "kino_aoi_start",
                        lambda dauer: ereignisse.append(("start", dauer)))
    monkeypatch.setattr(a.audio, "kino_aoi_sync",
                        lambda pausiert=False: ereignisse.append(("pause", pausiert)))
    monkeypatch.setattr(a.audio, "kino_aoi_stop",
                        lambda: ereignisse.append(("stop",)))
    monkeypatch.setattr(a.audio, "stimme", lambda name, *args, **kw: ereignisse.append(("ruf", name)))
    monkeypatch.setattr(a.audio, "spiele", lambda name, *args, **kw: ereignisse.append(("treffer", name)))
    return ereignisse


@pytest.mark.parametrize("modus,dauer", [("voll", AOI_KINO_VOLL), ("kurz", AOI_KINO_KURZ)])
def test_kinoton_start_pause_treffer(app, monkeypatch, modus, dauer):
    _kampf(app)
    app.speicherung.daten["einstellungen"]["cinematic_ultimate"] = modus
    e = _protokoll(app, monkeypatch)
    assert app._ultimate_aktivieren(0)
    assert ("start", dauer) in e
    assert ("treffer", "ultimate_0") not in e
    app._verarbeite_animationen(dauer * .2)
    vorher = app.cutin_zeit
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "pause"
    app.delta = .15
    app._update()
    assert app.cutin_zeit == vorher and ("pause", True) in e
    app._tastendruck(pygame.K_ESCAPE)
    app._update()
    assert ("pause", False) in e and app.cutin_zeit < vorher
    app._tastendruck(pygame.K_SPACE)
    assert app.cutin_zeit == 0 and app.bildschirmeffekte.aktiv
    treffer = e.index(("treffer", "ultimate_0"))
    assert e[treffer-1] == ("stop",)
    assert e.count(("start", dauer)) == e.count(("treffer", "ultimate_0")) == e.count(("ruf", "ultimate_0")) == 1


@pytest.mark.parametrize("typ,modus,reduziert", [(0, "sofort", False), (0, "voll", True), (4, "voll", False)])
def test_kein_aoiton_fuer_sofort_oder_andere_figur(app, monkeypatch, typ, modus, reduziert):
    s = _kampf(app)
    s.ultimate_ladung[typ] = ULTIMATE_MAX_LADUNG
    app.speicherung.daten["einstellungen"].update(cinematic_ultimate=modus, reduzierte_bewegung=reduziert)
    e = _protokoll(app, monkeypatch)
    assert app._ultimate_aktivieren(typ)
    assert not any(v[0] == "start" for v in e)
    app._verarbeite_animationen(2)
    assert not any(v[0] == "start" for v in e)


def test_labor_abbruch_und_wiederholung(app, monkeypatch):
    app._ultimate_training_oeffnen()
    u = app.ultimate_training
    e = _protokoll(app, monkeypatch)
    u.starten()
    assert e[-1] == ("start", AOI_KINO_VOLL)
    app.delta = .1
    app._update()
    assert ("pause", False) in e
    vorher = u.cutin_zeit
    app.abbruch_bestaetigen = True
    app._update()
    assert u.cutin_zeit == vorher and ("pause", True) in e
    app.abbruch_bestaetigen = False
    u.taste(pygame.K_ESCAPE)
    assert app.screen == "akademie" and e[-1] == ("stop",)
    app._ultimate_training_oeffnen()
    u = app.ultimate_training
    u.starten()
    assert e.count(("start", AOI_KINO_VOLL)) == 2
    app.speicherung.daten["einstellungen"]["reduzierte_bewegung"] = True
    app._update()
    assert u.fertig and not u.cutin_zeit
    assert e.count(("treffer", "ultimate_0")) == 1
