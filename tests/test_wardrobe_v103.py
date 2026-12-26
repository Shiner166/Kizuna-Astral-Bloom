"""Auswahl von Standard-, Fest- und Bindungskleidung (v10.3)."""
from copy import deepcopy
from itertools import combinations
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from spiel.anwendung import Anwendung
from spiel.bindungen import (aktives_kostuem, KOSTUEM_VARIANTEN,
                             kostuem_verfuegbar)
from spiel.heldenoberflaeche import (HELDEN_KOSTUEM, GARDEROBE_KARTEN,
                                   GARDEROBE_ZURUECK, GARDEROBE_SPRACHE,
                                   SAMMLUNG_AVATAR, SAMMEL_TASTEN)
from spiel.bindungsoberflaeche import BINDUNG_HELDEN, BINDUNG_KOSTUEM, BINDUNG_ZURUECK
from spiel.speicherung import Speicherung


def _freischalten(speicher, typ):
    speicher.daten["freigeschaltet"] = 20
    speicher.daten["figuren_xp"][str(typ)] = 100
    assert speicher.bindung_abschliessen(typ,0,0)
    assert speicher.bindung_abschliessen(typ,1,1)


def test_exakte_kostuemwahl_ohne_migrationsbedarf(tmp_path, monkeypatch):
    s = Speicherung(tmp_path / "stand.json")
    vorher = deepcopy(s.daten)
    assert not s.kostuem_waehlen(2, "fest")
    assert not s.kostuem_waehlen(2, "bindung")
    assert not s.kostuem_waehlen(2, "ungueltig")
    assert not s.kostuem_waehlen(-1, "standard")
    assert s.daten == vorher
    # Alle sieben Charaktere behalten ihre Freischaltung nach jedem Wechsel.
    for typ in range(7):
        _freischalten(s, typ)
        for variante in ("fest", "bindung", "standard", "bindung", "fest"):
            assert s.kostuem_waehlen(typ, variante)
            assert aktives_kostuem(s.daten, typ) == variante
            assert (typ in s.daten["kostueme"]) == (variante == "fest")
            assert s.daten["bindungen"][str(typ)]["kostuem"] == (variante == "bindung")
            assert all(kostuem_verfuegbar(s.daten,typ,v) for v in KOSTUEM_VARIANTEN)
            assert aktives_kostuem(Speicherung(s.pfad).daten,typ) == variante
    vorher = deepcopy(s.daten)
    def fehlgeschlagen(_):
        raise OSError("Speicherfehler")
    monkeypatch.setattr(s,"_schreibe",fehlgeschlagen)
    assert s.kostuem_waehlen(6,"fest")  # unveränderte Auswahl muss nicht schreiben
    with pytest.raises(OSError):
        s.kostuem_waehlen(6,"bindung")
    assert s.daten == vorher


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a = Anwendung()
    try:
        a._startbild_aktualisieren(2.0)
        a.name_eingabe="Daniel"
        a._profil_bestaetigen()
        a.screen="sammlung"
        yield a
    finally:
        pygame.quit()


def _klick(a, rect):
    a._mausklick(rect.center)


def test_garderobe_mit_maus_und_tastatur(app, monkeypatch):
    typ = 2
    _klick(app, SAMMEL_TASTEN[typ])
    _klick(app, HELDEN_KOSTUEM)
    assert app.screen == "garderobe"
    vorher = deepcopy(app.speicherung.daten)
    _klick(app, GARDEROBE_KARTEN[2])
    assert app.garderobe_status == "gesperrt" and app.speicherung.daten == vorher
    _freischalten(app.speicherung, typ)
    _klick(app, GARDEROBE_KARTEN[2])
    assert app.garderobe_status == "angelegt"
    assert aktives_kostuem(app.speicherung.daten,typ) == "bindung"
    # Ein Klick kann die angelegte Kleidung niemals versehentlich ablegen.
    _klick(app, GARDEROBE_KARTEN[2])
    assert aktives_kostuem(app.speicherung.daten,typ) == "bindung"
    _klick(app,GARDEROBE_ZURUECK)
    assert app.screen == "sammlung"
    _klick(app,SAMMLUNG_AVATAR)
    assert app.speicherung.daten["avatar"] == typ
    app._rendern()
    assert app.darstellung.portraet_datei(typ) == "bindung_2.jpg"
    assert app.darstellung.portraet_datei(typ,standardkleidung=True) == "figur_2.jpg"
    # Das bisherige Bindungsportal nutzt denselben aktiven Porträttyp.
    namensliste=[]
    original = app.darstellung.bild
    def bildeinsatz(ziel,name,rect):
        namensliste.append(name)
        return original(ziel,name,rect)
    monkeypatch.setattr(app.darstellung,"bild",bildeinsatz)
    app._bindung_oeffnen(typ)
    app._rendern()
    assert "bindung_2.jpg" in namensliste  # untere Charakterleiste
    _klick(app,BINDUNG_KOSTUEM)
    assert aktives_kostuem(app.speicherung.daten,typ) == "standard"
    _klick(app,BINDUNG_ZURUECK)
    app._tastendruck(pygame.K_k)
    assert app.screen == "garderobe" and app.garderobe_fokus == 0
    app._tastendruck(pygame.K_RIGHT)
    app._tastendruck(pygame.K_RETURN)
    assert aktives_kostuem(app.speicherung.daten,typ) == "fest"
    app._tastendruck(pygame.K_3)
    assert aktives_kostuem(app.speicherung.daten,typ) == "bindung"
    app._tastendruck(pygame.K_1)
    assert aktives_kostuem(app.speicherung.daten,typ) == "standard"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "sammlung"


def test_alle_auswahlbilder_und_sprachen(app):
    flaeche = pygame.Rect(0,0,1280,720)
    tasten = (*GARDEROBE_KARTEN, GARDEROBE_ZURUECK, GARDEROBE_SPRACHE)
    assert all(flaeche.contains(r) for r in tasten)
    assert not any(a.colliderect(b) for a,b in combinations(tasten,2))
    for typ in range(7):
        app.sammlung_fokus = typ
        _freischalten(app.speicherung,typ)
        app._tastendruck(pygame.K_k)
        for sprache in ("en","de"):
            app._sprache_wechseln(sprache)
            for index in (1,2,0):
                app._mausklick(GARDEROBE_KARTEN[index].center)
                vorher = deepcopy(app.speicherung.daten)
                app._rendern()
                assert app.speicherung.daten == vorher
                assert app.zeichenflaeche.get_size() == (1280,720)
                assert app.darstellung.portraet_datei(typ) == (f"figur_{typ}.jpg",f"kostuem_{typ}.jpg",f"bindung_{typ}.jpg")[index]
                assert app.darstellung.portraet_datei(typ,standardkleidung=True) == f"figur_{typ}.jpg"
        app._tastendruck(pygame.K_ESCAPE)
