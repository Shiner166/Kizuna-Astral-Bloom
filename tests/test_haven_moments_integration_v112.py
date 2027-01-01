"""Echte Hauptmenü-Ereignisse, Profilwechsel und Sprachbedienung."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest
from spiel.anwendung import Anwendung, EINSTELLUNG_ZEILEN
from spiel.haven_ereignisse import AKTIV_DAUER, RUHE_DAUER, EREIGNISSE, EREIGNIS_TASTE
from spiel.havenoberflaeche import aktive_ereignis_teilnehmer, HAVEN_HELDEN_TASTEN


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Anwendung()
    try:
        a._startbild_aktualisieren(2.0)
        a.name_eingabe = "Haven Test"
        a._profil_bestaetigen()
        a.speicherung.entwickler_aktion("level")
        a.speicherung.entwickler_aktion("ausbau")
        yield a
    finally:
        pygame.quit()


def test_vier_reale_ereignisse_dialog_und_profilwechsel(app):
    vorher = app.speicherung.pfad.read_bytes()
    app.delta = RUHE_DAUER + .25
    app._update()
    for i, eintrag in enumerate(EREIGNISSE):
        assert app.haven_ereignisse.aktiv == i
        assert aktive_ereignis_teilnehmer(app) == eintrag.teilnehmer
        app._rendern()
        # Normale Hauptmenü-Klicks und Tastatur öffnen den echten Dialog.
        app._mausklick(EREIGNIS_TASTE.center)
        assert app.haven_ereignisse.modal
        app._rendern()
        app._tastendruck(pygame.K_i)
        assert not app.haven_interaktion.modal
        app._tastendruck(pygame.K_RIGHT)
        assert app.haven_ereignisse.dialog_zeile == 1
        app._tastendruck(pygame.K_ESCAPE)
        assert not app.haven_ereignisse.modal
        assert app.screen == "menue"
        app.delta = RUHE_DAUER + AKTIV_DAUER
        app._update()
    assert app.speicherung.pfad.read_bytes() == vorher
    app.name_eingabe = "Andere Person"
    app._profil_bestaetigen()
    assert app.haven_ereignisse.aktiv is None
    assert not app.haven_ereignisse.modal
    assert app.speicherung.daten["freigeschaltet"] == 1
    assert app.speicherung.daten["muenzen"] == 0
    app.name_eingabe = "Haven Test"
    app._profil_bestaetigen()
    assert app.speicherung.daten["freigeschaltet"] == 20
    assert app.haven_ereignisse.aktiv is None


def test_sprachtaste_schaltet_weiterhin_audio_und_nicht_charaktere_ab(app):
    app.screen = "einstellungen"
    vorher = app.speicherung.daten["einstellungen"]["stimmen"]
    app._mausklick(EINSTELLUNG_ZEILEN[6].center)
    assert app.audio.stimmen_aktiv is not vorher
    app.delta = .1
    app._update()
    assert app.screen == "einstellungen"
    app._mausklick(EINSTELLUNG_ZEILEN[6].center)
    assert app.audio.stimmen_aktiv == vorher
    app.screen = "menue"
    app._mausklick(HAVEN_HELDEN_TASTEN[0][0].center)
    assert app.haven_interaktion.modal
