"""Echte Ergebnisdaten, Sieg-/Niederlagenpfade und nichtblockierende Animation."""
import os
from copy import deepcopy
from itertools import combinations
from pathlib import Path
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")

import pygame
import pytest
from spiel.anwendung import Anwendung
from spiel.ausbau import RESSOURCEN_LIMIT
from spiel.fortschritt import spieler_xp
from spiel.siegesoberflaeche import (
    ergebnis_tasten, sichtbare_sterne, naechstes_level, wiederholen_angeboten,
    STERN_START, STERN_ABSTAND
)
from spiel.spielmodi import zusatzlevel

@pytest.fixture
def app(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a=Anwendung()
    try:
        a.startbild_zeit=0
        a.name_eingabe="Daniel"
        a._profil_bestaetigen()
        a.speicherung.einstieg_abschliessen()
        yield a
    finally:
        pygame.quit()


def _abschluss(a,nummer=3,punkte=None,gewonnen=True,level=None):
    if level is None:
        a.speicherung.daten["freigeschaltet"]=max(a.speicherung.daten["freigeschaltet"],nummer)
        a._starte_level(nummer)
    else:
        a._starte_konfiguration(level)
    if a.screen=="narrativ":a.narrativ.schliessen()
    a.tutorial_sichtbar=a.boss_tutorial_sichtbar=a.kapitel_intro=False
    a._bosskino_zuruecksetzen()
    s=a.spiel
    s.punkte=s.level.sterne[-1]+100 if punkte is None else punkte
    s.gewonnen=gewonnen
    s.beendet=True
    vorher=deepcopy(a.speicherung.daten)
    a._verarbeite_abschluss()
    if a.screen=="narrativ":a.narrativ.schliessen()
    assert a.screen=="ergebnis"
    return vorher


def test_reale_belohnungen_xp_rekord_und_keine_doppelte_gutschrift(app):
    vorher=_abschluss(app,3,1250)
    nachher=deepcopy(app.speicherung.daten)
    fort=app.ergebnis_fortschritt
    assert fort.xp_vor==spieler_xp(vorher)
    assert fort.xp_nach==spieler_xp(nachher)
    assert fort.xp_gewinn>0 and fort.neuer_rekord and fort.bestwert==1250
    assert app.abschluss_belohnung==nachher["muenzen"]-vorher["muenzen"]
    assert app.ressourcen_belohnung=={k:v-vorher["stadt"]["ressourcen"][k] for k,v in nachher["stadt"]["ressourcen"].items()}
    assert nachher["sterne"]["3"]==3 and naechstes_level(app).nummer==4
    for _ in range(3):
        app._verarbeite_abschluss()
        app._rendern()
    assert app.speicherung.daten==nachher
    _abschluss(app,3,800)
    assert not app.ergebnis_fortschritt.neuer_rekord
    assert app.ergebnis_fortschritt.bestwert==1250 and app.ergebnis_fortschritt.xp_gewinn==0


def test_ressourcenlimit_zeigt_nur_echte_gutschrift(app):
    app.speicherung.daten["stadt"]["ressourcen"]["holz"]=RESSOURCEN_LIMIT-1
    _abschluss(app,1)
    assert app.ressourcen_belohnung["holz"]==1


def test_gescheitertes_speichern_keine_falschen_praemien(app,monkeypatch):
    app._starte_level(1)
    if app.screen=="narrativ":app.narrativ.schliessen()
    def fehler(*args,**kwargs):raise OSError("Datenträger voll")
    monkeypatch.setattr(app.speicherung,"level_abgeschlossen",fehler)
    _abschluss(app,1)
    assert not app.ergebnis_fortschritt.gespeichert
    assert not app.ergebnis_fortschritt.neuer_rekord
    assert app.abschluss_belohnung==0 and app.ressourcen_belohnung=={}
    assert naechstes_level(app) is None
    app._rendern()


def test_sterne_folgen_takt_und_reduzierter_bewegung():
    assert sichtbare_sterne(3,0,False)==0
    for i in range(3):
        assert sichtbare_sterne(3,STERN_START+i*STERN_ABSTAND+.01,False)==i+1
    assert sichtbare_sterne(2,20,False)==2
    assert sichtbare_sterne(0,20,False)==0
    assert sichtbare_sterne(3,0,True)==3


def test_verdiente_sterne_und_klangfolge(app,monkeypatch):
    _abschluss(app,3,punkte=app._level(3).sterne[1])
    klang=[]
    monkeypatch.setattr(app.audio,"spiele",klang.append)
    for i in range(33):
        app.delta=.05
        app._update()
    assert app.sterne_gezeigt==2 and klang==["stern1","stern2"]
    assert app.speicherung.daten["sterne"]["3"]==2


@pytest.mark.parametrize("sprache",["de","en"])
@pytest.mark.parametrize("nummer,gewonnen",[(3,True),(4,True),(20,True),(3,False)])
def test_ergebnis_alle_ansichten_rendern_und_tasten_sicher(app,sprache,nummer,gewonnen):
    app._sprache_wechseln(sprache)
    _abschluss(app,nummer,gewonnen=gewonnen,punkte=None if gewonnen else 100)
    vorher=deepcopy(app.speicherung.daten)
    for reduziert in (False,True):
        app.speicherung.daten["einstellungen"]["reduzierte_bewegung"]=reduziert
        vorher["einstellungen"]["reduzierte_bewegung"]=reduziert
        for zeit in (0.,.35,1.15,3.0):
            app.ergebnis_zeit=zeit
            app.sterne_gezeigt=sichtbare_sterne(app._starzahl(app.spiel.level,app.spiel.punkte) if gewonnen else 0,zeit,reduziert)
            app._rendern()
            assert app.zeichenflaeche.get_size()==(1280,720)
        assert app.speicherung.daten==vorher
    flaechen=[r for _,r in ergebnis_tasten(app)]
    assert all(pygame.Rect(0,0,1280,720).contains(r) for r in flaechen)
    assert not any(a.colliderect(b) for a,b in combinations(flaechen,2))
    if gewonnen:assert wiederholen_angeboten(app)
    else:assert not wiederholen_angeboten(app) and app.sterne_gezeigt==0
    app._mausklick(dict(ergebnis_tasten(app))[1].center)
    assert app.screen=="level"


def test_replay_next_and_finale(app):
    _abschluss(app,3)
    app._mausklick(dict(ergebnis_tasten(app))[2].center)
    assert app.level_nummer==3 and app.screen=="spiel"
    _abschluss(app,3)
    app._tastendruck(pygame.K_RETURN)
    assert app.level_nummer==4 and app.screen in ("spiel","narrativ")
    _abschluss(app,20)
    app._mausklick(dict(ergebnis_tasten(app))[0].center)
    assert app.screen=="menue"


@pytest.mark.parametrize("modus",["festival","endlos","atelier"])
def test_zusatzmodi_belohnungsgrenzen_und_rueckkehr(app,modus):
    vorher=_abschluss(app,level=zusatzlevel(modus),gewonnen=modus!="endlos")
    assert app.ergebnis_fortschritt.xp_gewinn==0
    assert app.ressourcen_belohnung=={}
    assert app.speicherung.daten["abgeschlossen"]==vorher["abgeschlossen"]
    if modus=="festival":
        # Seit 10.4 haben Festivals drei zusammenhängende Etappen.
        assert naechstes_level(app).festival_stufe==2 and wiederholen_angeboten(app)
    else:
        assert naechstes_level(app) is None and not wiederholen_angeboten(app)
    app.ergebnis_zeit=3
    app._rendern()
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen=={"festival":"festival_detail","endlos":"modi","atelier":"atelier"}[modus]


def test_siegesillustrationen_vorhanden_und_verschieden(app):
    bilder=[app.darstellung._originalbild(name) for name in ("sieg_normal.jpg","sieg_wald.jpg","sieg_boss.jpg")]
    assert all(b and b.get_width()>=1280 and b.get_height()>=720 for b in bilder)
    assert len({pygame.image.tobytes(b,"RGB") for b in bilder})==3
