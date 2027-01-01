"""Regressionen für die optionalen Stadtereignisse ohne Progression."""
from copy import deepcopy
from types import SimpleNamespace
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest
from spiel.darstellung import Darstellung, BREITE, HOEHE
from spiel.haven_ereignisse import (
    HavenEreignisse, EREIGNISSE, AKTIV_DAUER, RUHE_DAUER,
    EREIGNIS_TASTE, EREIGNIS_FENSTER, EREIGNIS_TEXT,
    EREIGNIS_ZURUECK, EREIGNIS_WEITER, EREIGNIS_SCHLIESSEN,
)
from spiel.speicherung import standard_spielstand
from spiel.havenoberflaeche import (
    MENUE_TASTEN, HAVEN_GEBAEUDE_TASTEN, HAVEN_HELDEN_TASTEN,
    HAVEN_PROFIL_TASTE, HAVEN_SPRACHE_TASTE, HAVEN_BEGEGNUNG_TASTE,
)
from spiel.haven_interaktion import ZEIT_TASTE, DIALOG_TASTE


@pytest.fixture
def app():
    a = SimpleNamespace(speicherung=SimpleNamespace(daten=standard_spielstand()),
                        sprache=SimpleNamespace(sprache="en"), screen="menue",
                        zeit=0., reduziert=False, abbruch_bestaetigen=False,
                        _haven_fahrt=None, haven_interaktion=SimpleNamespace(modal=False),
                        maus=(0, 0), kauf_auswahl=None)
    a._hover = lambda r: r.collidepoint(a.maus)
    namen = ("Aoi", "Yuki", "Hana", "Luna", "Ren", "Kai", "Akio")
    a.uebersetzung = lambda k: namen[int(k.rsplit(".", 1)[1])]
    return a


def test_feste_indizes_und_einfuehrungsgrenzen(app):
    ui = HavenEreignisse(app)
    assert tuple(e.teilnehmer for e in EREIGNISSE) == ((0, 1), (2, 5), (4, 6), (3, 2))
    for level, erwartet in ((1, (0, 3)), (3, (0, 3)), (4, (0, 2, 3)), (5, (0, 1, 2, 3))):
        app.speicherung.daten["freigeschaltet"] = level
        assert ui.verfuegbar() == erwartet
        ui.reset()
        gesehen = []
        for _ in erwartet:
            ui.update(RUHE_DAUER)
            gesehen.append(ui.aktiv)
            assert ui.teilnehmer == EREIGNISSE[ui.aktiv].teilnehmer
            assert ui.zeit == 0.
            ui.update(AKTIV_DAUER)
            assert ui.aktiv is None and ui.teilnehmer == ()
        assert tuple(gesehen) == erwartet


def test_rotation_ist_delta_unabhaengig_und_besuche_bleiben_unterschiedlich(app):
    app.speicherung.daten["freigeschaltet"] = 8
    fein, grob = HavenEreignisse(app), HavenEreignisse(app)
    for _ in range(500):
        fein.update(.25)
    grob.update(125.)
    assert (fein.aktiv, fein.zeit) == (grob.aktiv, grob.zeit)
    app.screen = "stadt"
    vorher = fein.aktiv, fein.zeit
    fein.update(1000.)
    assert (fein.aktiv, fein.zeit) == vorher
    app.screen = "rundgang"
    fein.update(6.)
    assert (fein.aktiv, fein.zeit) != vorher
    app.screen = "menue"
    fein.reset()
    assert fein.aktiv is None and fein.zeit == 0. and not fein.modal
    fein.update(RUHE_DAUER-.01)
    assert fein.aktiv is None
    fein.update(.02)
    assert fein.aktiv == 0 and fein.zeit == pytest.approx(.01)


def test_reduzierte_bewegung_zeigt_statisches_ereignis_mit_dialog(app):
    app.reduziert = True
    ui = HavenEreignisse(app)
    ui.update(RUHE_DAUER-1.)
    assert ui.aktiv is None
    ui.update(1.)
    assert ui.aktiv == 0
    ui.update(1000.)
    assert ui.aktiv == 0 and ui.zeit == 0.
    assert ui.taste(pygame.K_j) and ui.modal
    assert ui.taste(pygame.K_ESCAPE) and not ui.modal
    app.reduziert = False
    ui.update(3.)
    assert ui.zeit == 3.
    app.reduziert = True
    ui.update(1000.)
    assert ui.aktiv == 0 and ui.zeit == 3.


def test_modal_einfrieren_eingaben_und_progress_unveraendert(app):
    vorher = deepcopy(app.speicherung.daten)
    ui = HavenEreignisse(app)
    assert ui.taste(pygame.K_j) and not ui.modal
    assert not ui.klick(EREIGNIS_TASTE.center)
    ui.update(RUHE_DAUER+5.)
    assert ui.klick(EREIGNIS_TASTE.center) and ui.modal
    assert ui.dialog_zeile == 0
    ui.update(500.)
    assert ui.aktiv == 0 and ui.zeit == 5.
    assert ui.klick((1, 1)) and ui.dialog_zeile == 0  # keine Menüaktion
    assert ui.taste(pygame.K_i) and ui.dialog_zeile == 0
    assert ui.klick(EREIGNIS_ZURUECK.center) and ui.dialog_zeile == 0
    assert ui.taste(pygame.K_RIGHT) and ui.dialog_zeile == 1
    assert ui.klick(EREIGNIS_ZURUECK.center) and ui.dialog_zeile == 0
    assert ui.klick(EREIGNIS_WEITER.center) and ui.dialog_zeile == 1
    assert ui.taste(pygame.K_SPACE) and ui.dialog_zeile == 2
    assert ui.taste(pygame.K_RETURN) and ui.dialog_zeile == 3
    assert ui.klick(EREIGNIS_WEITER.center) and not ui.modal
    assert ui.klick(EREIGNIS_TASTE.center) and ui.modal
    assert ui.klick(EREIGNIS_SCHLIESSEN.center) and not ui.modal
    ui.taste(pygame.K_j)
    assert ui.modal
    assert ui.taste(pygame.K_ESCAPE) and not ui.modal
    assert app.speicherung.daten == vorher


def test_andere_modale_fenster_unterdruecken_banner_tasten_und_timer(app):
    ui = HavenEreignisse(app)
    ui.update(RUHE_DAUER+7.)
    for objekt, attr, wert in ((app.haven_interaktion, "modal", True), (app, "abbruch_bestaetigen", True),
                               (app, "_haven_fahrt", object()), (app, "kauf_auswahl", 0)):
        alt = getattr(objekt, attr)
        setattr(objekt, attr, wert)
        assert not ui.klick(EREIGNIS_TASTE.center)
        assert not ui.taste(pygame.K_j)
        ui.update(100.)
        assert not ui.modal and ui.zeit == 7.
        # Zeichnen darf nicht auf die noch nicht vorhandene Renderfläche zugreifen.
        ui.zeichnen()
        setattr(objekt, attr, alt)
    app.screen = "rundgang"
    assert not ui.taste(pygame.K_j)
    assert not ui.klick(EREIGNIS_TASTE.center)
    ui.zeichnen()


def test_banner_ueberlappt_keine_vorhandenen_hitboxen():
    alte_hitboxen = (*MENUE_TASTEN, *HAVEN_GEBAEUDE_TASTEN,
                    *(rechteck for rechteck, _ in HAVEN_HELDEN_TASTEN),
                    HAVEN_PROFIL_TASTE, HAVEN_SPRACHE_TASTE, HAVEN_BEGEGNUNG_TASTE,
                    ZEIT_TASTE, DIALOG_TASTE)
    assert not any(EREIGNIS_TASTE.colliderect(rechteck) for rechteck in alte_hitboxen)
    for r in (EREIGNIS_TEXT, EREIGNIS_ZURUECK, EREIGNIS_WEITER, EREIGNIS_SCHLIESSEN):
        assert EREIGNIS_FENSTER.contains(r)


def test_beide_sprachen_und_alle_dialogzeilen_passen_in_die_fenster(app, monkeypatch):
    pygame.init()
    pygame.display.set_mode((1, 1))
    try:
        app.darstellung = Darstellung()
        app.zeichenflaeche = pygame.Surface((BREITE, HOEHE))
        app.speicherung.daten["freigeschaltet"] = 8
        ui = HavenEreignisse(app)
        originale_umbruch = app.darstellung.text_umgebrochen
        rechtecke = []
        def umbruch(*argumente, **optionen):
            erg = originale_umbruch(*argumente, **optionen)
            rechtecke.extend(erg)
            return erg
        monkeypatch.setattr(app.darstellung, "text_umgebrochen", umbruch)
        for i, eintrag in enumerate(EREIGNISSE):
            assert {z.typ for z in eintrag.zeilen} == set(eintrag.teilnehmer)
            assert 3 <= len(eintrag.zeilen) <= 5
            ui.update(RUHE_DAUER)
            assert ui.aktiv == i
            for sprache in ("en", "de"):
                app.sprache.sprache = sprache
                label = ui.lokal("Stadtereignis", "City event") + ": " + ui.lokal(*eintrag.titel) + "  (J)"
                assert app.darstellung.schrift(14).size(label)[0] <= EREIGNIS_TASTE.width-40
                ui.taste(pygame.K_j)
                for zeile in eintrag.zeilen:
                    assert zeile.text[0] != zeile.text[1]
                    rechtecke.clear()
                    ui.zeichnen()
                    assert rechtecke and all(EREIGNIS_TEXT.contains(r) for r in rechtecke)
                    ui.taste(pygame.K_SPACE)
                assert not ui.modal
            ui.update(AKTIV_DAUER)
    finally:
        pygame.quit()


def test_gruppenhitbox_nur_auf_tatsaechlich_sichtbaren_pixeln(app, monkeypatch):
    from spiel import haven_ereignis_bilder as bilder
    app.darstellung = object()
    ui = HavenEreignisse(app)
    ui.update(RUHE_DAUER+1.5)
    r = bilder.ereignis_rechteck(ui.aktiv)
    gesehen = []
    def maske(d, index, zeit, maus, bewegt):
        gesehen.append((d, index, zeit, maus, bewegt))
        return maus == r.center
    monkeypatch.setattr(bilder, "ereignis_klick", maske)
    assert not ui.klick((1, 1)) and not gesehen
    assert not ui.klick(r.topleft) and len(gesehen) == 1
    assert ui.klick(r.center) and ui.modal and len(gesehen) == 2
    assert gesehen[-1] == (app.darstellung, 0, 1.5, r.center, True)
    ui.taste(pygame.K_ESCAPE)
    app.reduziert = True
    assert ui.klick(r.center) and not gesehen[-1][-1]
