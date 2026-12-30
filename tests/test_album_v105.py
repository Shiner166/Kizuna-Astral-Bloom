"""Album, Sprachanzeige und neue Haven-Navigation (v10.5)."""
import os
from copy import deepcopy
from itertools import combinations

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame
import pytest

from spiel.anwendung import Anwendung
from spiel.erinnerungsalbum import (album_eintraege, album_oeffnen, album_taste,
    KATEGORIE_TASTEN,KARTEN,AKTION,BILD_TASTE,ZURUECK,LINKS,RECHTS,SPRACHE)
from spiel.expeditionen import ANDENKEN
from spiel.ressourcen import pfad_zu_ressource


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a=Anwendung()
    try:
        a._startbild_aktualisieren(2.0)
        a.name_eingabe="Album Test"
        a._profil_bestaetigen()
        album_oeffnen(a)
        yield a
    finally:
        pygame.quit()


def test_album_alle_sammlungen_und_freischaltungen(app):
    assert [len(album_eintraege(app,i)) for i in range(6)] == [22,7,21,28,5,7]
    assert sum(e.frei for e in album_eintraege(app,3)) == 7
    assert not any(e.frei for e in album_eintraege(app,4))
    assert not any(e.frei for e in album_eintraege(app,5))
    assert all(not e.frei for e in album_eintraege(app,0)[:5])
    app.speicherung.level_abgeschlossen(4,10000,3)
    assert album_eintraege(app,0)[0].frei
    assert album_eintraege(app,4)[0].frei
    assert all(not e.frei for e in album_eintraege(app,0)[1:5])
    for e in album_eintraege(app,0)[:5]:
        assert pfad_zu_ressource("medien","grafiken",e.bild).is_file()
    for i in range(6):
        for e in album_eintraege(app,i):
            assert pfad_zu_ressource("medien","grafiken",e.bild).is_file(),e.id
    app.speicherung.daten["expeditionen"]["andenken"]=[ANDENKEN[0].id]
    assert sum(x.frei for x in album_eintraege(app,5)) == 1


def test_album_replay_ohne_neuen_storyfortschritt(app):
    app.speicherung.level_abgeschlossen(4,10000,3)
    vorher=deepcopy(app.speicherung.daten)
    app._mausklick(AKTION.center)
    assert app.screen=="narrativ"
    assert app.narrativ.szene["id"]=="story.l04.nach"
    assert app.narrativ.wiederholung
    app.narrativ.schliessen()
    assert app.screen=="album"
    assert app.speicherung.daten==vorher
    app.album_index=1
    app._mausklick(AKTION.center)
    assert app.screen=="album"
    app._mausklick(BILD_TASTE.center)
    assert not app.album_zoom


def test_album_erinnerung_bindung_ohne_mutation(app):
    app.speicherung.bindung_abschliessen(0,0,1)
    app.album_kategorie=2
    vorher=deepcopy(app.speicherung.daten)
    app._mausklick(AKTION.center)
    assert app.screen=="bindung"
    # Öffnen und Verlassen allein darf den Fortschritt nicht verändern.
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen=="album"
    assert app.speicherung.daten==vorher


def test_album_zwei_sprachen_alle_kategorien_und_navigation(app):
    # Die Bedienelemente sollen sich nicht gegenseitig überdecken.
    rects=(*KATEGORIE_TASTEN,*KARTEN,AKTION,BILD_TASTE,ZURUECK,LINKS,RECHTS,SPRACHE)
    for r in rects:
        assert pygame.Rect(0,0,1280,720).contains(r)
    for r,s in combinations(rects,2):
        assert not r.colliderect(s),(r,s)
    for lang in ("de","en"):
        app._sprache_wechseln(lang)
        for i in range(6):
            app._mausklick(KATEGORIE_TASTEN[i].center)
            assert app.album_kategorie==i
            app._rendern()
            app._mausklick(RECHTS.center)
            assert app.album_index==(6 if len(album_eintraege(app,i))>6 else 0)
            app._rendern()
            app._mausklick(LINKS.center)
            assert app.album_index==0
    app._mausklick(KATEGORIE_TASTEN[3].center)
    app._mausklick(BILD_TASTE.center)
    assert app.album_zoom
    app._rendern()
    app._tastendruck(pygame.K_ESCAPE)
    assert not app.album_zoom
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen=="menue"


def test_ep_labels_und_fest_ohne_disclaimer(app,monkeypatch):
    for lang,gesamt,rang in (("de","Charakter-EP insgesamt","Rangfortschritt"),("en","Total character XP","Rank progress")):
        app._sprache_wechseln(lang)
        assert gesamt in app.uebersetzung("sammlung.band",xp=75)
        assert rang in app.uebersetzung("sammlung.rangfortschritt",stand=5,ziel=90)
        aufrufe=[]
        alt=app.darstellung.text
        def text(ziel,inhalt,*args,**kwargs):
            aufrufe.append(inhalt)
            return alt(ziel,inhalt,*args,**kwargs)
        monkeypatch.setattr(app.darstellung,"text",text)
        app.screen="sammlung"
        app._rendern()
        assert any(gesamt in t for t in aufrufe)
        assert any(rang in t for t in aufrufe)
        app._modus_aktion(1)
        app._rendern()
        assert not any("Internetverbindung erforderlich" in t or "No internet connection is required" in t for t in aufrufe)
        monkeypatch.setattr(app.darstellung,"text",alt)
