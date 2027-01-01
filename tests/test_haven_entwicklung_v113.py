"""Visuelle Stadtausbaustufen, echte Kapitelspuren und freiwillige Stadtbesuche."""
from copy import deepcopy
from types import SimpleNamespace
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest
from spiel.darstellung import Darstellung, BREITE, HOEHE
from spiel.havenatmosphaere import havenatmosphaere
from spiel.haven_entwicklung import (
    HavenEntwicklung, BESUCHE, BESUCH_TASTE, BESUCH_FENSTER,
    BESUCH_SCHLIESSEN, BESUCH_WEITER, BESUCH_ZURUECK, BESUCH_ERSTE_RUHE,
    BESUCH_RUHE, BESUCH_DAUER, kapitelspuren, gebaeude_alltag_zeichnen,
    _alltag_original, _kapitel_zeichnen, _besuch_welt, ALLTAG_DATEI,
)
from spiel.speicherung import standard_spielstand
from spiel.havenoberflaeche import (
    MENUE_TASTEN,HAVEN_GEBAEUDE_TASTEN,HAVEN_HELDEN_TASTEN,
    HAVEN_PROFIL_TASTE,HAVEN_SPRACHE_TASTE,HAVEN_BEGEGNUNG_TASTE,
)
from spiel.haven_ereignisse import EREIGNIS_TASTE


@pytest.fixture
def app():
    pygame.init()
    pygame.display.set_mode((2,2))
    a=SimpleNamespace(
        speicherung=SimpleNamespace(daten=standard_spielstand()),
        sprache=SimpleNamespace(sprache="en"),screen="menue",zeit=0.,
        reduziert=False,abbruch_bestaetigen=False,_haven_fahrt=None,
        haven_interaktion=SimpleNamespace(modal=False),
        haven_ereignisse=SimpleNamespace(modal=False),
        haven_begegnungen=SimpleNamespace(modal=False),
        kauf_auswahl=None,maus=(0,0),darstellung=Darstellung(),
        zeichenflaeche=pygame.Surface((BREITE,HOEHE)))
    a._hover=lambda r:r.collidepoint(a.maus)
    try:
        yield a
    finally:
        pygame.quit()


def test_kapitel_nur_besiegte_bosse(app):
    daten=app.speicherung.daten
    daten["freigeschaltet"]=20
    daten["story_gesehen"]=["story.l20.nach"]
    assert kapitelspuren(daten)==()
    daten["abgeschlossen"]=[1,3,8,12,16,20,20]
    assert kapitelspuren(daten)==(8,12,16,20)
    ui=HavenEntwicklung(app)
    assert ui.verfuegbar()==(0,2,3,4)
    daten["abgeschlossen"] += [4]
    assert ui.verfuegbar()==(0,1,2,3,4)


def test_besuchsfolge_und_ruhen(app):
    ui=HavenEntwicklung(app)
    app.speicherung.daten["abgeschlossen"]=[4,8,12]
    ui.update(BESUCH_ERSTE_RUHE-.1)
    assert ui.aktiv is None
    ui.update(.1)
    assert ui.aktiv==0
    gesehen=[]
    for i in range(len(BESUCHE)):
        gesehen.append(ui.aktiv)
        ui.update(BESUCH_DAUER)
        assert ui.aktiv is None
        ui.update(BESUCH_RUHE)
    assert gesehen==[0,1,2,3,4]
    assert ui.aktiv==0
    ui.update(100000.)
    assert ui.aktiv is None or ui.aktiv in range(5)


def test_modal_reduziert_und_save(app):
    ui=HavenEntwicklung(app)
    vorher=deepcopy(app.speicherung.daten)
    app.reduziert=True
    ui.update(BESUCH_ERSTE_RUHE)
    assert ui.aktiv==0
    ui.update(10000.)
    assert ui.aktiv==0 and ui.zeit==0.
    assert ui.klick(BESUCH_TASTE.center) and ui.modal
    assert ui.taste(pygame.K_i) and ui.modal
    assert ui.klick((1,1)) and ui.modal
    assert ui.klick(BESUCH_WEITER.center) and ui._seite==1
    assert ui.klick(BESUCH_ZURUECK.center) and ui._seite==0
    assert ui.taste(pygame.K_RIGHT) and ui._seite==1
    assert ui.taste(pygame.K_RETURN) and not ui.modal
    assert ui.taste(pygame.K_v) and ui.modal
    assert ui.klick(BESUCH_SCHLIESSEN.center) and not ui.modal
    assert app.speicherung.daten==vorher
    ui.reset()
    assert ui.aktiv is None and not ui.modal


def test_timer_und_modal_schutz(app):
    ui=HavenEntwicklung(app)
    ui.update(BESUCH_ERSTE_RUHE+3.)
    for system in (app.haven_interaktion,app.haven_ereignisse,app.haven_begegnungen):
        system.modal=True
        ui.update(100.)
        assert ui.zeit==3.
        assert not ui.klick(BESUCH_TASTE.center)
        assert not ui.taste(pygame.K_v)
        system.modal=False
    app.screen="rundgang"
    assert not ui.klick(BESUCH_TASTE.center)
    ui.update(1.)
    assert ui.zeit==4.
    app.screen="spiel"
    ui.update(100.)
    assert ui.zeit==4.


def test_besuch_banner_vorhandene_hitboxen():
    for r in (*MENUE_TASTEN,*HAVEN_GEBAEUDE_TASTEN,
              *(r for r,_ in HAVEN_HELDEN_TASTEN),HAVEN_PROFIL_TASTE,
              HAVEN_SPRACHE_TASTE,HAVEN_BEGEGNUNG_TASTE,EREIGNIS_TASTE):
        assert not BESUCH_TASTE.colliderect(r), (BESUCH_TASTE,r)


@pytest.mark.parametrize("index",range(6))
def test_berufsgrafiken_und_stufen(app,index):
    d=app.darstellung
    bild=_alltag_original(d,index)
    assert isinstance(bild,pygame.Surface)
    assert bild.get_bounding_rect(min_alpha=96).width>100
    atmos=havenatmosphaere(2.,False,"tag")
    ergebnisse=[]
    for stufe in range(4):
        b=pygame.Surface((200,150),pygame.SRCALPHA)
        gebaeude_alltag_zeichnen(d,b,index,stufe,100,110,atmos)
        ergebnisse.append(pygame.image.tobytes(b,"RGBA"))
    assert not any(ergebnisse[0])
    assert len(set(ergebnisse))==4
    reduzierte=[]
    for t in (2.,32.):
        b=pygame.Surface((200,150),pygame.SRCALPHA)
        gebaeude_alltag_zeichnen(d,b,index,3,100,110,havenatmosphaere(t,True,"nacht"))
        reduzierte.append(pygame.image.tobytes(b,"RGBA"))
    assert reduzierte[0]==reduzierte[1]


def test_fallback_ohne_medien_zeichenbar(app,monkeypatch):
    # Falls die heruntergeladenen Dateien fehlen, bleiben HUD und Statistik
    # nutzbar und die vorhandenen Bewohner übernehmen die Berufskulisse.
    alt=app.darstellung._originalbild
    monkeypatch.setattr(app.darstellung,"_originalbild",
                        lambda datei:None if datei==ALLTAG_DATEI else alt(datei))
    gebaeude_alltag_zeichnen(app.darstellung,app.zeichenflaeche,2,3,600,300,
                            havenatmosphaere(4.))


def test_kapitelspuren_sichtbar_und_alle_besuche_renderbar(app):
    d,b=app.darstellung,app.zeichenflaeche
    atmos=havenatmosphaere(10.,False,"tag")
    b.fill((1,2,3))
    vorher=pygame.image.tobytes(b,"RGB")
    _kapitel_zeichnen(d,b,atmos,{"freigeschaltet":20,"abgeschlossen":[]})
    assert vorher==pygame.image.tobytes(b,"RGB")
    ergebnisse=[]
    for i in range(5):
        b.fill((1,2,3))
        _besuch_welt(d,b,atmos,i,12.)
        ergebnisse.append(pygame.image.tobytes(b,"RGB"))
    assert vorher not in ergebnisse and len(set(ergebnisse))==5
    b.fill((1,2,3))
    _kapitel_zeichnen(d,b,atmos,{"abgeschlossen":[4,8,12,16,20]})
    assert pygame.image.tobytes(b,"RGB")!=vorher


def test_alle_besuchsdialoge_beide_sprachen(app):
    ui=HavenEntwicklung(app)
    app.speicherung.daten["abgeschlossen"]=[4,8,12,16,20]
    app.zeit=12.
    for i in range(len(BESUCHE)):
        ui._aktiv=i
        for sprache in ("en","de"):
            app.sprache.sprache=sprache
            assert ui._oeffnen()
            ui.zeichnen()
            assert ui.modal
            assert ui.taste(pygame.K_RIGHT)
            ui.zeichnen()
            assert ui.taste(pygame.K_ESCAPE)
