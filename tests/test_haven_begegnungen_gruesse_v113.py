"""Vertrauensstufen, seltene Einladungen und echte Dialogdarstellung."""
from copy import deepcopy
from types import SimpleNamespace
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from spiel.bindungen import ROMANTIK_TYPEN
from spiel.darstellung import Darstellung, BREITE, HOEHE
from spiel.haven_gruesse import begruessung, begruessung_stufe
from spiel.haven_begegnungen import (
    HavenBegegnungen, MOMENTE, ERSTE_WARTEZEIT, ANGEBOTSDAUER,
    PERSOENLICH_TASTE, PERSOENLICH_FENSTER, PERSOENLICH_SCHLIESSEN,
    PERSOENLICH_ANTWORTEN, PERSOENLICH_FERTIG, RUHE_MIN,
)
from spiel.haven_ereignisse import EREIGNIS_TASTE
from spiel.havenoberflaeche import (
    MENUE_TASTEN, HAVEN_PROFIL_TASTE, HAVEN_SPRACHE_TASTE,
    HAVEN_GEBAEUDE_TASTEN, HAVEN_HELDEN_TASTEN, HAVEN_BEGEGNUNG_TASTE,
)
from spiel.haven_interaktion import DIALOG_TASTE, ZEIT_TASTE
from spiel.speicherung import standard_spielstand


def _bindung(daten, typ, stufe, romantik=False):
    antworten = [0] * stufe
    if romantik and stufe == 3:
        antworten[2] = 1
    daten["bindungen"][str(typ)].update(stufe=stufe, antworten=antworten,
        weg="romantik" if romantik else "freundschaft")


@pytest.fixture
def app():
    a = SimpleNamespace(speicherung=SimpleNamespace(daten=standard_spielstand()),
                        sprache=SimpleNamespace(sprache="en"), screen="menue",
                        zeit=0., reduziert=False, abbruch_bestaetigen=False,
                        _haven_fahrt=None, haven_interaktion=SimpleNamespace(modal=False),
                        haven_ereignisse=SimpleNamespace(modal=False),
                        haven_entwicklung=SimpleNamespace(modal=False),
                        _haven_tageszeit="tag", maus=(0, 0), kauf_auswahl=None)
    namen = ("Aoi", "Yuki", "Hana", "Luna", "Ren", "Kai", "Akio")
    a._hover = lambda r: r.collidepoint(a.maus)
    a.uebersetzung = lambda k: namen[int(k.rsplit(".", 1)[1])]
    a.rufe = []
    a._charakter_ruf = lambda typ, anlass: a.rufe.append((typ, anlass))
    return a


def test_vier_bindungsstufen_je_figur_und_sprache_ohne_neue_zustandswerte(app):
    daten = app.speicherung.daten
    for sprache in ("de", "en"):
        alle = set()
        for typ in range(7):
            for stufe in range(4):
                _bindung(daten, typ, stufe)
                vor = deepcopy(daten)
                assert begruessung_stufe(daten, typ) == stufe
                varianten = [begruessung(daten, typ, sprache, "tag", i) for i in range(2)]
                assert varianten[0] != varianten[1]
                assert all(x and x not in alle for x in varianten)
                assert begruessung(daten, typ, sprache, "abend", 0) == varianten[1]
                alle.update(varianten)
                assert daten == vor
        assert len(alle) == 56


def test_nur_echte_letzte_romantische_wahl_zaehlt(app):
    daten = app.speicherung.daten
    for typ in range(7):
        _bindung(daten, typ, 3, False)
        vorher = begruessung(daten, typ, "en")
        daten["bindungen"][str(typ)]["weg"] = "romantik"
        assert begruessung(daten, typ, "en") == vorher
        _bindung(daten, typ, 3, True)
        nachher = begruessung(daten, typ, "en")
        assert (nachher != vorher) == (typ in ROMANTIK_TYPEN)
        _bindung(daten, typ, 1, True)
        assert begruessung_stufe(daten, typ) == 1
        daten["bindungen"][str(typ)]["stufe"] = 3
        assert begruessung_stufe(daten, typ) == 1
    assert begruessung({}, 99, "en")
    assert begruessung_stufe({}, 0) == 0


def test_alle_neuen_texte_passen_in_bisherige_grussflaechen(app):
    pygame.init()
    d = Darstellung()
    f = pygame.Surface((BREITE, HOEHE))
    for sprache in ("de", "en"):
        for typ in range(7):
            for stufe in range(4):
                for romantik in (False, True):
                    _bindung(app.speicherung.daten, typ, stufe, romantik)
                    for i in range(2):
                        gruss = begruessung(app.speicherung.daten, typ, sprache, "tag", i)
                        for breite, groesse in ((394, 15), (478, 19), (488, 18)):
                            zeilen = d.text_umgebrochen(f, gruss, (0, 0), breite, groesse)
                            assert len(zeilen) <= 3, (typ, stufe, sprache, gruss, breite)
                            assert all(r.w <= breite for r in zeilen)


def test_tageszeiten_einfuehrung_und_bindung_schrumpfen_die_auswahl(app):
    daten = app.speicherung.daten
    ui = HavenBegegnungen(app)
    assert ui.verfuegbar("tag") == (2,)
    assert ui.verfuegbar("morgen") == (0, 2)
    assert ui.verfuegbar("nacht") == ()
    daten["freigeschaltet"] = 20
    for typ in range(7):
        _bindung(daten, typ, 3)
    assert set().union(*(ui.verfuegbar(p) for p in ("morgen", "tag", "abend", "nacht"))) == set(range(7))
    assert 0 not in ui.verfuegbar("nacht")
    assert 1 in ui.verfuegbar("nacht")
    assert len({m.typ for m in MOMENTE}) == 7


def test_zeitliche_abstaende_modal_und_beide_antworten_sind_rein_lokal(app):
    ui = HavenBegegnungen(app)
    daten0 = deepcopy(app.speicherung.daten)
    assert not ui.taste(pygame.K_u)
    ui.update(ERSTE_WARTEZEIT - .01)
    assert ui.aktiv is None
    app.haven_entwicklung.modal = True
    ui.update(1000.)
    assert ui.aktiv is None
    app.haven_entwicklung.modal = False
    ui.update(.01 + .001)
    assert ui.aktiv == 2  # anfangs nur Hana tagsüber
    assert app.rufe == []
    app.haven_ereignisse.modal = True
    assert not ui.klick(PERSOENLICH_TASTE.center)
    app.haven_ereignisse.modal = False
    assert ui.klick(PERSOENLICH_TASTE.center) and ui.modal
    assert app.rufe == [(2, "gruss")]
    ui.update(1000.)
    assert ui.aktiv == 2 and ui.antwort is None
    assert ui.klick((1, 1)) and ui.antwort is None  # Klicks fallen nicht nach unten durch.
    assert ui.taste(pygame.K_RETURN) and ui.antwort is None  # keine versehentliche Auswahl.
    assert ui.klick(PERSOENLICH_ANTWORTEN[1].center) and ui.antwort == 1
    assert ui.klick(PERSOENLICH_FERTIG.center) and not ui.modal
    assert ui.aktiv is None
    ui.update(RUHE_MIN - 1.)
    assert ui.aktiv is None
    ui.update(100.)
    assert ui.aktiv == 2
    assert ui.taste(pygame.K_u) and ui.taste(pygame.K_1) and ui.antwort == 0
    assert ui.taste(pygame.K_RETURN) and not ui.modal
    assert app.speicherung.daten == daten0
    ui.update(100.)
    assert ui.aktiv == 2
    ui.update(ANGEBOTSDAUER)
    assert ui.aktiv is None  # ungesehen verpasst: keine Strafe
    assert app.speicherung.daten == daten0
    ui.reset()
    assert not ui.modal and ui.aktiv is None and ui.antwort is None


def test_einladung_ueberlebt_fremde_bildschirme_und_reduzierte_bewegung(app):
    ui = HavenBegegnungen(app)
    app.reduziert = True
    app.screen = "stadt"
    ui.update(1000.)
    assert ui.aktiv is None
    app.screen = "menue"
    ui.update(ERSTE_WARTEZEIT)
    assert ui.aktiv == 2
    app.screen = "sammlung"
    ui.update(1000.)
    assert ui.aktiv == 2 and not ui.taste(pygame.K_u)
    app.screen = "menue"
    assert ui.taste(pygame.K_u) and ui.modal
    assert ui.taste(pygame.K_ESCAPE) and not ui.modal
    ui.reset()
    assert ui.aktiv is None


def test_einladung_und_dialogtasten_ueberlappen_nicht():
    zone = [*MENUE_TASTEN, HAVEN_PROFIL_TASTE, HAVEN_SPRACHE_TASTE,
            *HAVEN_GEBAEUDE_TASTEN, *(r for r, _ in HAVEN_HELDEN_TASTEN),
            HAVEN_BEGEGNUNG_TASTE, DIALOG_TASTE, ZEIT_TASTE, EREIGNIS_TASTE]
    assert not PERSOENLICH_TASTE.collidelistall(zone)
    aktionen = (*PERSOENLICH_ANTWORTEN, PERSOENLICH_FERTIG, PERSOENLICH_SCHLIESSEN)
    assert all(PERSOENLICH_FENSTER.contains(r) for r in aktionen)
    assert all(not a.colliderect(b) for i, a in enumerate(aktionen) for b in aktionen[i+1:])


def test_alle_momente_zeichnen_beide_sprachen_und_antworten(app, monkeypatch):
    pygame.init()
    pygame.display.set_mode((1, 1))
    app.zeichenflaeche = pygame.Surface((BREITE, HOEHE))
    app.darstellung = Darstellung()
    ui = HavenBegegnungen(app)
    original = app.darstellung.text_umgebrochen
    def gepruefter_text(b, inhalt, position, breite, groesse, farbe):
        rechtecke = original(b, inhalt, position, breite, groesse, farbe)
        assert all(PERSOENLICH_FENSTER.contains(r) for r in rechtecke)
        # Kontext, Frage und Antwort sind voneinander getrennte Zeilenfelder.
        unten = {234: 295, 295: 384, 260: 315, 344: 471}[position[1]]
        assert all(r.bottom <= unten and r.w <= breite for r in rechtecke), (inhalt, rechtecke)
        return rechtecke
    monkeypatch.setattr(app.darstellung, "text_umgebrochen", gepruefter_text)
    for sprache in ("de", "en"):
        app.sprache.sprache = sprache
        for i in range(7):
            ui._aktiv = i
            ui._offen = False
            ui.zeichnen()
            assert ui._oeffnen()
            for antwort in (None, 0, 1):
                ui._antwort = antwort
                ui.zeichnen()
            ui.reset()
