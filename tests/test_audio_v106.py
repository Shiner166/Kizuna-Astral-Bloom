"""Auswählbare Ultimate-Stimmen: Proben und bestehende Sprachwarteschlange."""
import hashlib
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

import spiel.audio as audiomodul
from spiel.audio import Audio
from spiel.ressourcen import pfad_zu_ressource


@pytest.fixture()
def audio(tmp_path_factory):
    # Historische Testfälle bleiben als explizite Rückfallprüfung erhalten:
    # keine finale Besetzung vorhanden -> alte Auswahl funktioniert.
    echt = audiomodul.pfad_zu_ressource
    leeres = tmp_path_factory.mktemp("ohne_finale_stimmen")
    def ohne_final(*teile):
        return leeres.joinpath(*teile) if "final" in teile else echt(*teile)
    pygame.init()
    try:
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(audiomodul, "pfad_zu_ressource", ohne_final)
            instanz = Audio()
        assert instanz.aktiv
        yield instanz
    finally:
        pygame.quit()


def test_vier_varianten_eigene_medien_und_standard(audio):
    fingerabdruecke = set()
    for typ in ("0", "2"):
        assert audio.ultimate_varianten[typ] == "standard"
        original = audio.stimmen[f"ultimate_{typ}"]
        assert audio._ultimate_stimme(typ) is original
        fingerabdruecke.add(hashlib.sha256(original.get_raw()).digest())
        for variante in ("a", "b"):
            pfad = pfad_zu_ressource("medien", "stimmen", "varianten",
                                     f"ultimate_{typ}_{variante}.ogg")
            assert pfad.is_file()
            ton = audio.ultimate_varianten_stimmen[typ, variante]
            assert .5 <= ton.get_length() <= 3.
            fingerabdruecke.add(hashlib.sha256(ton.get_raw()).digest())
    assert len(fingerabdruecke) == 6


def test_ultimate_varianten_warteschlange_und_fallback(audio, monkeypatch):
    audio.setze_ultimate_varianten({"0": "a", "2": "b"})
    audio.stimmen_kontext("spiel", pausiert=True)
    audio.stimme("ultimate_0")
    audio.stimme("ultimate_2")
    audio.setze_ultimate_varianten({"0": "b", "2": "a"})
    audio.stimme("ultimate_0")
    audio.stimme("ultimate_2")
    assert list(audio._stimmen_warteschlange) == [
        audio.ultimate_varianten_stimmen["0", "a"],
        audio.ultimate_varianten_stimmen["2", "b"],
        audio.ultimate_varianten_stimmen["0", "b"],
        audio.ultimate_varianten_stimmen["2", "a"],
    ]
    monkeypatch.delitem(audio.ultimate_varianten_stimmen, ("2", "a"))
    audio.stimme("ultimate_2")
    assert audio._stimmen_warteschlange[-1] is audio.stimmen["ultimate_2"]
    audio.stimme("ultimate_4")
    assert audio._stimmen_warteschlange[-1] is audio.stimmen.get(
        "ultimate_4", audio.stimmen["spezial"])
    audio.stimmen_kontext("spiel")
    audio.update(.01)
    assert pygame.mixer.Channel(2).get_sound() is audio.ultimate_varianten_stimmen["0", "a"]
    audio.setze_ultimate_varianten({"0": "ungültig", "2": ["a"]})
    assert audio.ultimate_varianten == {"0": "standard", "2": "standard"}


def test_ultimate_proben_aendern_auswahl_nicht_und_respektieren_stumm(audio, monkeypatch):
    audio.setze_ultimate_varianten({"0": "b", "2": "a"})
    audio.stimmen_kontext("vorschau")
    kanal = pygame.mixer.Channel(2)
    assert audio.ultimate_stimmprobe(0, "a")
    assert kanal.get_sound() is audio.ultimate_varianten_stimmen["0", "a"]
    assert audio.ultimate_stimmprobe("2", "b")
    assert audio._stimmen_vorschau is audio.ultimate_varianten_stimmen["2", "b"]
    assert audio.ultimate_stimmprobe(2, "standard")
    assert audio._stimmen_vorschau is audio.stimmen["ultimate_2"]
    assert audio.ultimate_varianten == {"0": "b", "2": "a"}
    assert not audio.ultimate_stimmprobe(4, "a")
    assert not audio.ultimate_stimmprobe(0, "unbekannt")
    monkeypatch.delitem(audio.ultimate_varianten_stimmen, ("2", "b"))
    assert not audio.ultimate_stimmprobe(2, "b")
    audio.setze_lautstaerken(.4, .5, False, stimmen=False)
    assert not kanal.get_busy()
    assert audio._stimmen_vorschau is None
    assert not audio.ultimate_stimmprobe(0, "a")
    audio.setze_lautstaerken(.4, .5, False)
    assert audio.ultimate_stimmprobe(0, "standard")
    assert kanal.get_sound() is audio.stimmen["ultimate_0"]
    audio.stimmen_kontext("spiel")
    assert not kanal.get_busy() and audio._stimmen_vorschau is None
