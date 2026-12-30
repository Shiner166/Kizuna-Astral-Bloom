"""Festmusik, erkennbare Ultimate-Klänge und sichere Sprachwarteschlange."""
import hashlib
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from spiel.audio import Audio, STARTWELT, ULTIMATE_RUFE, WELTMUSIK
from spiel.ressourcen import pfad_zu_ressource


@pytest.fixture(scope="module")
def audio():
    pygame.init()
    try:
        instanz = Audio()
        assert instanz.aktiv
        yield instanz
    finally:
        pygame.quit()


def test_festmusik_unabhaengige_schleifen(audio):
    """Alle vier Titelschleifen sind vorhanden, verschieden und streambar."""
    fingerabdruecke = set()
    for fest in ("sakura", "sommer", "herbst", "winter"):
        schluessel = f"festival_{fest}"
        datei, titel = WELTMUSIK[schluessel]
        pfad = pfad_zu_ressource("medien", "musik", datei)
        assert pfad.is_file()
        ton = pygame.mixer.Sound(str(pfad))
        assert 55. <= ton.get_length() <= 65.
        fingerabdruecke.add(hashlib.sha256(ton.get_raw()).digest())
        audio.setze_welt(schluessel)
        for _ in range(10):
            audio.update(.25)
        assert audio.musik_aktuell == schluessel
        assert audio.musiktitel == titel
        assert audio.musik_faktor == 1.
        assert audio.musik_verfuegbar and pygame.mixer.music.get_busy()
    assert len(fingerabdruecke) == 4
    audio.setze_welt(STARTWELT)
    for _ in range(10):
        audio.update(.25)
    assert audio.musik_aktuell == STARTWELT


def test_sechs_ultimates_eigene_stimmen_und_sieben_klangsignaturen(audio):
    """Sechs japanische Einzelrufe sowie sieben unverwechselbare Effekte."""
    stimmen = []
    effekte = []
    for name in ULTIMATE_RUFE:
        assert name in audio.toene
        assert .5 <= audio.toene[name].get_length() <= 1.5
        effekte.append(hashlib.sha256(audio.toene[name].get_raw()).digest())
        pfad = pfad_zu_ressource("medien", "stimmen", "standard", name + ".ogg")
        if name == "ultimate_4":
            # Rens alte englische Datei bleibt entfernt. Die optionale
            # bestätigte HeyGen-Besetzung liegt getrennt von Standard.
            assert not pfad.exists()
            if (4, "ultimate") in audio.figurenstimmen:
                assert audio.stimmen[name] is audio.figurenstimmen[4, "ultimate"]
            else:
                assert name not in audio.standardstimmen
            continue
        assert pfad.is_file() and name in audio.stimmen
        ton = pygame.mixer.Sound(str(pfad))
        assert .5 <= ton.get_length() <= 3.
        stimmen.append(hashlib.sha256(ton.get_raw()).digest())
    assert len(set(stimmen)) == 6 and len(set(effekte)) == 7
    assert hashlib.sha256(audio.stimmen["spezial"].get_raw()).digest() not in stimmen
    audio.spiele("ultimate_0")
    kanal = pygame.mixer.Channel(4)
    assert kanal.get_busy() and kanal.get_sound() is audio.toene["ultimate_0"]
    audio.spiele("treffer")
    assert kanal.get_busy() and kanal.get_sound() is audio.toene["ultimate_0"]
    kanal.stop()


def test_ultimate_rufe_warteschlange_fallback_und_stumm(audio, monkeypatch):
    """Individuelle Rufe überholen sich nicht; fehlende Medien sind harmlos."""
    audio.stimmen_zuruecksetzen()
    audio.stimmen_kontext("spiel", pausiert=True)
    audio.stimme("ultimate_0")
    audio.stimme("ultimate_1")
    monkeypatch.delitem(audio.stimmen, "ultimate_2")
    audio.stimme("ultimate_2")
    monkeypatch.delitem(audio.stimmen, "ultimate_4", raising=False)
    audio.stimme("ultimate_4")  # Ren mit fehlendem individuellen Ruf.
    assert list(audio._stimmen_warteschlange) == [
        audio.stimmen["ultimate_0"],
        audio.stimmen["ultimate_1"],
        audio.stimmen["spezial"],
        audio.stimmen["spezial"],
    ]
    assert not pygame.mixer.Channel(2).get_busy()
    audio.stimmen_kontext("spiel")
    audio.update(.01)
    assert pygame.mixer.Channel(2).get_sound() is audio.stimmen["ultimate_0"]
    audio.setze_lautstaerken(.38, .55, True)
    assert not audio._stimmen_warteschlange
    assert not pygame.mixer.Channel(2).get_busy()
    assert pygame.mixer.Channel(4).get_volume() == 0.
    audio.setze_lautstaerken(.38, .55, False)
