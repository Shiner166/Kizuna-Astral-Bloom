"""Tatsächliche Pygame-Ereignisse für den versteckten lokalen Modus."""
import os
from copy import deepcopy

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
from spiel.anwendung import Anwendung


def _taste(a, taste, mod=0):
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=taste, mod=mod))
    a._ereignisse_verarbeiten()


def _text(a, text):
    pygame.event.post(pygame.event.Event(pygame.TEXTINPUT, text=text))
    a._ereignisse_verarbeiten()


def test_versteckter_aufruf_abweisen_und_zurueck(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Anwendung()
    try:
        # Startbild und Profileingabe sind keine Administrationsoberfläche.
        a._startbild_aktualisieren(2.0)
        pygame.event.clear()
        _taste(a, pygame.K_F12, pygame.KMOD_CTRL)
        assert a.screen == "profil"
        a.name_eingabe = "Testprofil"
        a._profil_bestaetigen()
        assert a.screen == "menue"
        vor = deepcopy(a.speicherung.daten)
        _taste(a, pygame.K_F12)
        assert a.screen == "menue"
        _taste(a, pygame.K_F12, pygame.KMOD_CTRL)
        assert a.screen == "entwickler"
        _text(a, "falsch")
        _taste(a, pygame.K_RETURN)
        assert a.screen == "entwickler" and not a.entwickler.freigabe
        assert a.speicherung.daten == vor
        _taste(a, pygame.K_ESCAPE)
        assert a.screen == "menue"
        # Neue Passwortabfrage, weder vorheriges Passwort noch Rangliste verändern.
        _taste(a, pygame.K_F12, pygame.KMOD_CTRL)
        _text(a, "hallo")
        _taste(a, pygame.K_RETURN)
        assert a.screen == "entwickler" and a.entwickler.freigabe
        a._rendern()
        _taste(a, pygame.K_ESCAPE)
        assert a.screen == "menue"
        assert a.speicherung.daten == vor
    finally:
        pygame.quit()
