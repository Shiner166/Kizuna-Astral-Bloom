"""Echte App-Eingaben, Kamerafahrten, Gespräche, gespeicherte Ansicht und Atmo."""
import os
from copy import deepcopy
from itertools import combinations
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import pygame
import pytest
from spiel.anwendung import Anwendung
from spiel.haven_interaktion import (HavenFahrt, ZEIT_TASTE, ZEIT_ZEILEN, ZEIT_KLANG,
    GESPRACH_FRAGE,GESPRACH_PROFIL,GESPRACH_BINDUNG,GESPRACH_SCHLIESSEN)
from spiel.havenoberflaeche import HAVEN_GEBAEUDE_TASTEN,HAVEN_HELDEN_TASTEN,MENUE_TASTEN
from spiel.havenatmosphaere import havenatmosphaere
from spiel.speicherung import Speicherung
from spiel.havenklang import HavenKlang, _AMBIENTE

@pytest.fixture
def app(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a=Anwendung()
    a.name_eingabe="Astra"
    a._profil_bestaetigen()
    try:
        yield a
    finally:
        pygame.quit()

def test_kamera_abfahrt_ankunft_rueckfahrt_und_eingabesicherung(app):
    vorher=deepcopy(app.speicherung.daten)
    app._mausklick(HAVEN_GEBAEUDE_TASTEN[3].center)
    assert app.screen=="menue" and app._haven_fahrt.index==3
    r=app._haven_fahrt.ausschnitt()
    assert r.size==(1280,720)
    app.delta=.05
    for _ in range(9): app._update()
    assert app._haven_fahrt.ausschnitt().width<1000
    # Eine zweite Mausaktion darf nicht zur falschen Ansicht führen.
    app._mausklick(MENUE_TASTEN[1].center)
    assert app.screen=="menue" and app._haven_fahrt.index==3
    app._rendern()
    for _ in range(11): app._update()
    assert app.screen=="stadt" and app.stadt_fokus==3 and app._haven_fahrt is None
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen=="menue" and app._haven_fahrt.rueckwaerts
    app._tastendruck(pygame.K_RETURN)
    assert app._haven_fahrt is None and app.screen=="menue"
    assert app.speicherung.daten==vorher

def test_kamera_abbrechen_und_reduziert_ohne_warten(app):
    app._mausklick(HAVEN_GEBAEUDE_TASTEN[2].center)
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen=="menue" and app._haven_fahrt is None
    app._speichere_einstellung("reduzierte_bewegung",True)
    app._mausklick(HAVEN_GEBAEUDE_TASTEN[4].center)
    assert app.screen=="stadt" and app.stadt_fokus==4 and app._haven_fahrt is None
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen=="menue" and app._haven_fahrt is None

def test_sieben_gespraeche_bilingual_unterschiedlich_und_progress_unveraendert(app):
    vorher=deepcopy(app.speicherung.daten)
    for zeit in (5.,65.):
        app.zeit=zeit
        for sprache in ("en","de"):
            app.sprache.setze(sprache)
            texte=set()
            for rect,typ in HAVEN_HELDEN_TASTEN:
                app._mausklick(rect.center)
                ui=app.haven_interaktion
                assert app.screen=="menue" and ui.typ==typ
                text=ui.zeile();texte.add(text)
                app._rendern()
                app._mausklick(GESPRACH_FRAGE.center)
                assert ui.zeile()!=text
                app._mausklick(GESPRACH_PROFIL.center)
                assert app.screen=="sammlung" and app.sammlung_fokus==typ
                app._tastendruck(pygame.K_ESCAPE)
            assert len(texte)==7
    assert app.speicherung.daten==vorher

def test_held_gespraech_begegnung_und_tastatur(app):
    app._tastendruck(pygame.K_i)
    assert app.haven_interaktion.typ==app.speicherung.daten["avatar"]
    app._mausklick(GESPRACH_BINDUNG.center)
    assert app.screen=="bindung"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen=="menue"
    app._tastendruck(pygame.K_i)
    app._mausklick(GESPRACH_SCHLIESSEN.center)
    assert not app.haven_interaktion.modal

def test_tageszeit_und_umgebung_profilbezogen(app):
    app._mausklick(ZEIT_TASTE.center)
    assert app.haven_interaktion.zeit_offen
    app._mausklick(ZEIT_ZEILEN[4].center)
    assert app._haven_tageszeit=="nacht"
    app._mausklick(ZEIT_KLANG.center)
    app._rendern()
    assert app.speicherung.daten["einstellungen"]["haven_atmosphaere"] is False
    assert app.haven_interaktion.atmos().phase=="nacht"
    app._tastendruck(pygame.K_ESCAPE)
    neu=Speicherung(app.speicherung.pfad)
    assert neu.daten["einstellungen"]["haven_tageszeit"]=="nacht"
    app._profil_oeffnen(); app.name_eingabe="Nova"; app._profil_bestaetigen()
    assert app._haven_tageszeit=="auto"
    assert app.speicherung.daten["einstellungen"]["haven_atmosphaere"]
    app._profil_oeffnen(); app.name_eingabe="Astra"; app._profil_bestaetigen()
    assert app._haven_tageszeit=="nacht"
    assert not app.speicherung.daten["einstellungen"]["haven_atmosphaere"]

def test_neue_elemente_keine_fremde_hitbox():
    from spiel.havenoberflaeche import (HAVEN_PROFIL_TASTE,HAVEN_SPRACHE_TASTE,HAVEN_BEGEGNUNG_TASTE)
    klicks=(*MENUE_TASTEN,*HAVEN_GEBAEUDE_TASTEN,*(r for r,_ in HAVEN_HELDEN_TASTEN),
            HAVEN_PROFIL_TASTE,HAVEN_SPRACHE_TASTE,HAVEN_BEGEGNUNG_TASTE)
    assert not any(ZEIT_TASTE.colliderect(r) for r in klicks)
    fahrt=HavenFahrt(0,(1095,220))
    for i in range(100):
        fahrt.zeit=i*fahrt.dauer/99
        assert pygame.Rect(0,0,1280,720).contains(fahrt.ausschnitt())

def test_ambiente_mischung_sichere_kanaele_mute_ausserhalb_menue(app):
    # Tatsächliche Ogg-Dateien laden und looping channels steuern.
    app.zeit=2.
    app.delta=.05
    for _ in range(20): app._update()
    assert pygame.mixer.Channel(7).get_busy()
    assert app.havenklang.staerken[0]>.20
    app._speichere_einstellung("haven_tageszeit","nacht")
    for _ in range(30): app._update()
    assert pygame.mixer.Channel(8).get_busy()
    assert app.havenklang.staerken[1]>app.havenklang.staerken[0]
    app.zeit=64.
    for _ in range(20): app._update()
    assert pygame.mixer.Channel(9).get_busy()
    assert app.havenklang.staerken[2]>.20
    app._speichere_einstellung("stummschaltung",True)
    app._update()
    assert not any(pygame.mixer.Channel(k).get_busy() for _,k in _AMBIENTE)
    app._speichere_einstellung("stummschaltung",False)
    app.screen="stadt";app._update()
    assert app.havenklang.staerken==[0.,0.,0.]
    assert not any(pygame.mixer.Channel(k).get_busy() for _,k in _AMBIENTE)

def test_ambiente_fehlende_medien_stuerzen_nicht_ab(app,monkeypatch):
    import spiel.havenklang as modul
    monkeypatch.setattr(modul,"pfad_zu_ressource",lambda *teile:"/kein/ton.ogg")
    k=HavenKlang()
    k.aktualisieren(True,havenatmosphaere(5.),.05,.5)
    assert all(t is None for t,_ in k.toene)
    k.stopp()
