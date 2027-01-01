"""Echte Rundgang-Eingaben, Renderer und unveränderte Spielstandsregeln."""
from copy import deepcopy
from itertools import combinations
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame
import pytest

from spiel.anwendung import Anwendung
from spiel.havenoberflaeche import MENUE_TASTEN
from spiel.haven_rundgang import (
    ORTE, RUNDGANG_TASTEN, RUNDGANG_ZURUECK, RUNDGANG_DETAIL,
    RUNDGANG_LINKS, RUNDGANG_RECHTS, _kamerarechteck,
)


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Anwendung()
    a.name_eingabe = "Rundgang"
    a._profil_bestaetigen()
    try:
        yield a
    finally:
        pygame.quit()


def test_rundgang_offen_ort_detail_fahrt_und_sofortige_rueckkehr(app):
    vorher = deepcopy(app.speicherung.daten)
    app._mausklick(MENUE_TASTEN[14].center)
    r = app.haven_rundgang
    buehne = pygame.Rect(0,0,1280,720)
    assert app.screen == "rundgang" and r.ort == 0 and r.in_fahrt
    assert r.ausschnitt() == buehne
    app.delta = .05
    for _ in range(8):
        app._update()
    mitte = r.ausschnitt()
    assert 730 < mitte.w < 1280
    app._mausklick(RUNDGANG_TASTEN[1].center)
    assert r.ort == 1 and r.ausschnitt() == mitte  # kein Sprung bei Neu-Ziel
    for _ in range(21):
        app._update()
    assert not r.in_fahrt and r.ausschnitt() == _kamerarechteck(ORTE[1].kamera)
    app._mausklick(RUNDGANG_DETAIL.center)
    assert r.detail and r.in_fahrt
    app._tastendruck(pygame.K_RETURN)
    assert r.detail and not r.in_fahrt
    assert r.ausschnitt() == _kamerarechteck(ORTE[1].detailkamera)
    app._tastendruck(pygame.K_RIGHT)
    assert r.ort == 2 and not r.detail
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "menue" and not r.in_fahrt
    assert app.speicherung.daten == vorher


def test_rundgang_tastatur_mit_reduzierter_bewegung_und_speicherung(app):
    app._speichere_einstellung("reduzierte_bewegung",True)
    vorher = deepcopy(app.speicherung.daten)
    roh = app.speicherung.pfad.read_bytes()
    app._tastendruck(pygame.K_g)
    r = app.haven_rundgang
    assert app.screen == "rundgang" and not r.in_fahrt
    app._tastendruck(pygame.K_3)
    assert r.ort == 2 and r.ausschnitt() == _kamerarechteck(ORTE[2].kamera)
    app._tastendruck(pygame.K_SPACE)
    assert r.detail and not r.in_fahrt
    app._tastendruck(pygame.K_RIGHT)
    assert r.ort == 0 and not r.detail
    app._mausklick(RUNDGANG_LINKS.center)
    assert r.ort == 2
    app._mausklick(RUNDGANG_RECHTS.center)
    assert r.ort == 0
    app._mausklick(RUNDGANG_ZURUECK.center)
    assert app.screen == "menue"
    assert app.speicherung.daten == vorher
    assert app.speicherung.pfad.read_bytes() == roh


@pytest.mark.parametrize("sprache",["en","de"])
def test_rundgang_alle_orte_tag_nacht_und_detail_gerendert(app,sprache,monkeypatch):
    app.sprache.setze(sprache)
    app._menue_aktion(14)
    r = app.haven_rundgang
    vorher = deepcopy(app.speicherung.daten)
    texte = set()
    echte_textfunktion = app.darstellung.text_umgebrochen

    def text_geprueft(b, inhalt, position, max_breite, groesse=20, farbe=(255,255,255)):
        rects = echte_textfunktion(b,inhalt,position,max_breite,groesse,farbe)
        # Beschreibung vollständig in der unteren Kartenhälfte.
        rahmen = pygame.Rect(48,617,824,81)
        assert all(rahmen.contains(zeile) for zeile in rects), (inhalt,rects)
        assert len(rects) <= 3
        return rects

    monkeypatch.setattr(app.darstellung,"text_umgebrochen",text_geprueft)
    frames = set()
    for zeit in (8.,65.):
        app.zeit = zeit
        for nr in range(3):
            r.ort_waehlen(nr)
            r.fahrt_zeit = r.fahrt_dauer
            if r.detail:
                r.detail_wechseln()
                r.fahrt_zeit = r.fahrt_dauer
            texte.add(r.szenentext(app.haven_interaktion.atmos()))
            app._rendern()
            frames.add(pygame.image.tobytes(app.zeichenflaeche,"RGB"))
            r.detail_wechseln()
            r.fahrt_zeit = r.fahrt_dauer
            texte.add(r.szenentext(app.haven_interaktion.atmos()))
            app._rendern()
            frames.add(pygame.image.tobytes(app.zeichenflaeche,"RGB"))
            r.detail_wechseln()
    assert len(texte) == 9
    assert len(frames) == 12
    assert app.speicherung.daten == vorher


def test_rundgang_keine_ueberlappenden_tasten_kein_durchklick(app):
    b = pygame.Rect(0,0,1280,720)
    tasten = RUNDGANG_TASTEN+(RUNDGANG_ZURUECK,RUNDGANG_LINKS,RUNDGANG_RECHTS,RUNDGANG_DETAIL)
    assert all(b.contains(t) for t in tasten)
    assert not any(a.colliderect(c) for a,c in combinations(tasten,2))
    app._menue_aktion(14)
    app._mausklick(MENUE_TASTEN[0].center)
    # Echte Spielstart-Position ist in diesem Bildschirm keine Aktion.
    assert app.screen == "rundgang"
    assert app.spiel is None
    r = app.haven_rundgang
    for i in range(3):
        for kamera in (ORTE[i].kamera, ORTE[i].detailkamera):
            assert b.contains(_kamerarechteck(kamera))
    assert r.in_fahrt


def test_rundgang_ambiente_und_wechsel_abschliessen(app):
    app.zeit = 1.
    app._menue_aktion(14)
    app.delta = .05
    for _ in range(20):
        app._update()
    assert app.havenklang.staerken[0] > .2
    app.haven_rundgang.ort_waehlen(2)
    app.haven_rundgang.detail_wechseln()
    app._profil_oeffnen()
    app.name_eingabe = "Andere"
    app._profil_bestaetigen()
    assert app.screen == "menue"
    assert app.haven_rundgang.ort == 0 and not app.haven_rundgang.detail
    assert not app.haven_rundgang.in_fahrt
    app._menue_aktion(14)
    app._tastendruck(pygame.K_ESCAPE)
    app._menue_aktion(9)
    app._update()
    assert app.screen == "stadt" and app.havenklang.staerken == [0.,0.,0.]
