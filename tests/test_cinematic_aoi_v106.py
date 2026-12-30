"""Filmische Aoi-Ultimate: Zeit, Voice-Sync, Überspringen und Spielfluss."""
import os
from copy import deepcopy
from dataclasses import replace

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest
from spiel.anwendung import Anwendung
from spiel.aoikinematik import AOI_KINO_VOLL, AOI_KINO_KURZ, KINOSKIP_TASTE
from spiel.spielzustand import Spielzustand
from spiel.ultimates import ULTIMATE_MAX_LADUNG, ultimate_felder
from spiel.ultimateoberflaeche import UltimateTraining, ultimate_cutin_dauer, ULTIMATE_CUTIN_DAUER


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a=Anwendung()
    try:
        a.startbild_zeit=0.
        a.name_eingabe="Kino Test"
        a._profil_bestaetigen()
        assert a.screen=="menue"
        a.speicherung.daten["freigeschaltet"]=20
        a.speicherung.daten["einstellungen"]["reduzierte_bewegung"]=False
        yield a
    finally:
        pygame.quit()


def _kampf(a, nr=2):
    l=replace(a.level_liste[nr-1],punkteziel=100000,sterne=(100000,110000,120000))
    a._starte_konfiguration(l)
    if a.screen=="narrativ":a.narrativ.schliessen()
    a.tutorial_sichtbar=a.boss_tutorial_sichtbar=a.kapitel_intro=False
    a._bosskino_zuruecksetzen()
    a.uebergangszeit=a.status_zeit=0.
    a.spiel=Spielzustand(l,zufallswert=2)
    a.spiel.ultimate_ladung[0]=ULTIMATE_MAX_LADUNG
    return a.spiel


def _aufnahme(a, mp):
    stimmen,klaenge=[],[]
    mp.setattr(a.audio,"stimme",lambda name,*args,**kw:stimmen.append(name))
    mp.setattr(a.audio,"spiele",lambda name,*args,**kw:klaenge.append(name))
    return stimmen,klaenge


@pytest.mark.parametrize("nr",[2,4],ids=["normal","boss"])
def test_aois_fullscreen_ohne_vorzeitige_treffer(app,monkeypatch,nr):
    s=_kampf(app,nr)
    stimmen,klaenge=_aufnahme(app,monkeypatch)
    erwartete_felder=ultimate_felder(s.feld,0)
    zuege=s.zuege
    assert app._ultimate_aktivieren(0)
    assert app.cutin_zeit==AOI_KINO_VOLL and app.cutin_dauer==AOI_KINO_VOLL
    assert not app.bildschirmeffekte.aktiv and not stimmen
    assert s.zuege==zuege and s.ultimate_verbraucht=={0}
    assert set(app.animationsschritte[0].ultimate_felder)==erwartete_felder
    bilder=[]
    # Vier unabhängige Phasen; sichtbare Kamera verändert sich, aber
    # der echte Effekt-/Animationsschritt darf noch nicht fortschreiten.
    for dt in (.3,.5,1.2,1.3):
        app._verarbeite_animationen(dt)
        assert app.cutin_zeit>0 and app.animationszeit==0
        assert not app.bildschirmeffekte.aktiv
        assert "ultimate_0" not in klaenge
        app._rendern()
        bilder.append(pygame.image.tobytes(app.zeichenflaeche,"RGB"))
    assert len(set(bilder))==4 and stimmen==["ultimate_0"]
    app._verarbeite_animationen(app.cutin_zeit+.01)
    assert app.cutin_zeit==0 and app.cutin_ultimate_typ==-1
    assert app.bildschirmeffekte.ereignis.ultimate_typ==0
    assert stimmen.count("ultimate_0")==klaenge.count("ultimate_0")==1
    assert set(app.bildschirmeffekte.ereignis.ultimate_felder)==erwartete_felder
    assert s.ultimate_rest==1
    app._rendern()
    assert pygame.image.tobytes(app.zeichenflaeche,"RGB") not in bilder


@pytest.mark.parametrize("modus,dauer",[("kurz",AOI_KINO_KURZ),("sofort",0.)])
def test_kurz_und_sofort_modus(app,monkeypatch,modus,dauer):
    _kampf(app)
    stimmen,klaenge=_aufnahme(app,monkeypatch)
    app.speicherung.daten["einstellungen"]["cinematic_ultimate"]=modus
    assert ultimate_cutin_dauer(app,0)==dauer
    # Auch ein überalterter Stilparameter kann den alten Film nicht wählen.
    assert ultimate_cutin_dauer(app,4)==dauer
    assert ultimate_cutin_dauer(app,4,stil="2d")==dauer
    assert app._ultimate_aktivieren(0)
    assert app.cutin_zeit==dauer
    if dauer:
        assert not app.bildschirmeffekte.aktiv
        app._verarbeite_animationen(.40)
        assert stimmen==["ultimate_0"] and not klaenge and not app.bildschirmeffekte.aktiv
        app._rendern()
        app._verarbeite_animationen(app.cutin_zeit+.01)
    assert app.bildschirmeffekte.aktiv
    assert stimmen.count("ultimate_0")==klaenge.count("ultimate_0")==1


@pytest.mark.parametrize("eingabe,vorlauf",[("taste",.16),("klick",2.)])
def test_ueberspringen_vor_oder_nach_ruf_ohne_doppelstimme(app,monkeypatch,eingabe,vorlauf):
    s=_kampf(app)
    stimmen,klaenge=_aufnahme(app,monkeypatch)
    app._ultimate_aktivieren(0)
    app._verarbeite_animationen(vorlauf)
    # Eingabe löst nur den wartenden Treffer aus, keine zusätzliche Ultimate.
    if eingabe=="taste":app._tastendruck(pygame.K_SPACE)
    else:app._mausklick(KINOSKIP_TASTE.center)
    assert app.cutin_zeit==0 and app.bildschirmeffekte.aktiv
    assert s.ultimate_verbraucht=={0} and s.ultimate_rest==1
    assert stimmen==["ultimate_0"] and klaenge.count("ultimate_0")==1


def test_reduzierte_bewegung_und_training(app,monkeypatch):
    _kampf(app)
    stimmen,klaenge=_aufnahme(app,monkeypatch)
    spielstand=deepcopy(app.speicherung.daten)
    u=UltimateTraining(app)
    u.starten()
    assert u.cutin_zeit==AOI_KINO_VOLL and not u.fertig
    u.update(1.7)
    assert stimmen==["ultimate_0"] and not klaenge and not u.effekte.aktiv
    u.zeichnen()
    u.klick(KINOSKIP_TASTE.center)
    assert u.fertig and u.effekte.aktiv and u.cutin_zeit==0
    assert stimmen==klaenge==["ultimate_0"]
    assert app.speicherung.daten==spielstand
    u.neu(0)
    app.speicherung.daten["einstellungen"]["reduzierte_bewegung"]=True
    assert ultimate_cutin_dauer(app,0)==0.
    u.starten()
    assert u.fertig and not u.effekte.aktiv and not u.cutin_zeit
    assert stimmen==klaenge==["ultimate_0","ultimate_0"]


def test_aois_kino_pause_und_fortsetzen(app,monkeypatch):
    _kampf(app)
    stimmen,klaenge=_aufnahme(app,monkeypatch)
    app._ultimate_aktivieren(0)
    app._verarbeite_animationen(.8)
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen=="pause"
    vorher=app.cutin_zeit
    app.delta=.6
    app._update()
    assert vorher==app.cutin_zeit and not stimmen and not klaenge
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen=="spiel"
    app._verarbeite_animationen(app.cutin_zeit+.01)
    assert app.bildschirmeffekte.aktiv and stimmen==["ultimate_0"]
