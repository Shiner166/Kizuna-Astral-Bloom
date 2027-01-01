"""Unabhängige Regressionen für lebendige Stadt ohne Einfluss auf Spielregeln."""
from copy import deepcopy
from types import SimpleNamespace
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest
from spiel.anwendung import Anwendung
from spiel.bindungen import begegnung_verfuegbar
from spiel.speicherung import standard_spielstand
from spiel.havenatmosphaere import havenatmosphaere, himmel_zeichnen, wetter_zeichnen
from spiel.havenoberflaeche import (HAVEN_HELDEN_TASTEN, HAVEN_BEGEGNUNG_TASTE,
    _chibi_pose, _chibi, _gebaeudebild, _fensterlicht, _gebaeude_magie, begegnung_typ)
from spiel.ausbau import GEBAEUDE


@pytest.mark.parametrize("zeit,phase,wetter", [(0,"tag","klar"), (30,"tag","wind"),
    (43,"abend","wind"), (65,"nacht","regen"), (100,"morgen","klar"),
    (122,"tag","klar")])
def test_tagesphasen_und_wetter(zeit,phase,wetter):
    atmos=havenatmosphaere(zeit)
    assert atmos.phase==phase and atmos.wetter==wetter
    assert atmos.bewegung
    assert all(0<=c<=255 for c in atmos.ton)
    assert all(0<=x<=1 for x in (atmos.nacht,atmos.daemmerung,atmos.regen,atmos.wind))
    assert atmos==havenatmosphaere(zeit)
    ruhig=havenatmosphaere(zeit,True)
    assert ruhig==havenatmosphaere(0,True) and not ruhig.bewegung
    assert ruhig.ton==(255,255,255) and ruhig.regen==ruhig.wind==ruhig.nacht==0


def test_tageszyklus_und_wetter_ohne_harte_helligkeitsspruenge():
    for grenze in (24,30,33,39.5,46,47,53,54,60,79,87,94,101,107,111,121,128):
        a=havenatmosphaere(grenze-.001)
        b=havenatmosphaere(grenze+.001)
        assert max(abs(x-y) for x,y in zip(a.ton,b.ton))<=1
        assert abs(a.regen-b.regen)<.001 and abs(a.wind-b.wind)<.001
        assert abs(a.nacht-b.nacht)<.001
    assert havenatmosphaere(0).ton==havenatmosphaere(128).ton


def test_begegnung_auswahl_kampagnenkonform_stabil_und_reduziert():
    a=SimpleNamespace(speicherung=SimpleNamespace(daten=standard_spielstand()),
                      zeit=0., reduziert=False)
    daten=a.speicherung.daten
    # Noch nicht in der Hauptgeschichte eingeführte Charaktere nicht einladen.
    assert {begegnung_typ(a)}=={0}
    gesehen=set()
    for i in range(12):
        a.zeit=24*i
        typ=begegnung_typ(a)
        a.zeit+=23.99
        assert begegnung_typ(a)==typ
        assert begegnung_verfuegbar(daten,typ)
        gesehen.add(typ)
    assert gesehen=={0,1,2,3}
    daten["freigeschaltet"]=8
    gesehen=set()
    for i in range(7):
        a.zeit=24*i
        gesehen.add(begegnung_typ(a))
    assert gesehen==set(range(7))
    a.reduziert=True
    daten["avatar"]=5
    assert begegnung_typ(a)==5
    a.zeit=2400
    assert begegnung_typ(a)==5
    # Ist der Avatar fertig, eine tatsächlich verfügbare Szene bevorzugen.
    daten["bindungen"]["5"]={"stufe":3,"antworten":[0,0,0],"weg":"freundschaft","kostuem":False}
    assert begegnung_typ(a)!=5
    assert begegnung_verfuegbar(daten,begegnung_typ(a))


@pytest.fixture
def app(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a=Anwendung()
    try:
        a.startbild_zeit=0.
        a.name_eingabe="Test"
        a._profil_bestaetigen()
        yield a
    finally:
        pygame.quit()


def test_chibi_animation_bleibt_ganz_im_hitbereich(app):
    for klick,typ in HAVEN_HELDEN_TASTEN:
        bild=_chibi(app.darstellung,typ)
        assert bild is not None,typ
        groesse=bild.get_size()
        positionen=set()
        for schritt in range(501):
            x,fuss,drehen=_chibi_pose(typ,klick,groesse,schritt/10,True)
            rechteck=pygame.Rect(x-groesse[0]//2,fuss-groesse[1],*groesse)
            assert klick.contains(rechteck),(typ,schritt,klick,rechteck)
            positionen.add((x,fuss,drehen))
        # Yuki und Kai haben echte ortsfeste Handlungsposen statt Gleiten.
        assert len(positionen)==1 if typ in (1,5) else len(positionen)>3,typ
        assert _chibi_pose(typ,klick,groesse,0,False)==_chibi_pose(typ,klick,groesse,200,False)


def test_nachtlicht_nur_bei_gebauten_gebaeuden(app):
    atmos=havenatmosphaere(65)
    for index,_ in enumerate(GEBAEUDE):
        bild=_gebaeudebild(app.darstellung,index,1)
        projektion=_gebaeudebild(app.darstellung,index,0)
        assert bild is not None and projektion is not None
        assert projektion.get_alpha()==156
        b=pygame.Surface((256,256)); b.fill((1,2,3))
        vorher=pygame.image.tobytes(b,"RGB")
        rechteck=bild.get_rect(center=(128,128))
        _fensterlicht(b,index,0,rechteck,atmos,projektion)
        _gebaeude_magie(b,index,0,rechteck,atmos)
        assert pygame.image.tobytes(b,"RGB")==vorher
        _fensterlicht(b,index,1,rechteck,atmos,bild)
        assert pygame.image.tobytes(b,"RGB")!=vorher


def test_haven_visual_wetter_und_feste_bedienung_ohne_save_mutation(app):
    daten=app.speicherung.daten
    daten["freigeschaltet"]=8
    daten["stadt"]["gebaeude"].update(rathaus=2,schmiede=1,markt=1)
    vorher=deepcopy(daten)
    datei=app.speicherung.pfad.read_bytes()
    frames=set()
    for zeit in (0.,30.,43.,65.,100.,122.):
        app.zeit=zeit
        app._rendern()
        frames.add(pygame.image.tobytes(app.zeichenflaeche,"RGB"))
        typ=begegnung_typ(app)
        app._mausklick(HAVEN_BEGEGNUNG_TASTE.center)
        assert app.screen=="bindung" and app.sammlung_fokus==typ
        app._tastendruck(pygame.K_ESCAPE)
        assert app.screen=="menue"
    assert len(frames)>=5
    assert daten==vorher and app.speicherung.pfad.read_bytes()==datei
    # Himmel und Wetter tatsächlich statisch, ohne sich auf
    # möglicherweise animierte UI-Texte zu stützen.
    b=pygame.Surface((1280,720)); b.fill((170,180,190))
    original=pygame.image.tobytes(b,"RGB")
    for zeit in (30,65,100):
        atmos=havenatmosphaere(zeit,True)
        himmel_zeichnen(b,atmos)
        wetter_zeichnen(b,atmos)
        assert pygame.image.tobytes(b,"RGB")==original
