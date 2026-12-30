"""Bestätigte Besetzung: lokale Medien, sichere Auswahl und Rückfall."""

import hashlib
import json
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

import spiel.audio as audiomodul
from spiel.audio import Audio, FIGURENSTIMMEN_DATEIEN
from spiel.ressourcen import pfad_zu_ressource


@pytest.fixture(scope="module")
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


def _private_besetzung(audio):
    if not audio.figurenstimmen:
        pytest.skip("Optionale private HeyGen-Testmedien nicht installiert.")
    assert len(audio.figurenstimmen) == sum(map(len, FIGURENSTIMMEN_DATEIEN.values()))


def test_vierzehn_einzelausschnitte_originale_unveraendert(audio):
    _private_besetzung(audio)
    wurzel = pfad_zu_ressource("medien", "stimmen", "heygen")
    plan = json.loads((wurzel / "schnittplan.json").read_text(encoding="utf-8"))
    fingerabdruecke = set()
    for figur in plan.values():
        quelle = wurzel / "originale" / figur["quelle"]
        assert hashlib.sha256(quelle.read_bytes()).hexdigest() == figur["sha256"]
        for abschnitt in figur["abschnitte"]:
            ton = pygame.mixer.Sound(str(wurzel / abschnitt["datei"]))
            assert .5 <= ton.get_length() <= 3.
            assert abs(ton.get_length() - abschnitt["dauer"]) < .06
            fingerabdruecke.add(hashlib.sha256(ton.get_raw()).digest())
    assert len(fingerabdruecke) == 14
    assert set(FIGURENSTIMMEN_DATEIEN) == {0, 2, 4}


def test_bestaetigte_standardbesetzung_a_b_und_altstimmen(audio):
    _private_besetzung(audio)
    audio.setze_ultimate_varianten({})
    for typ in (0, 2, 4):
        assert audio._ultimate_stimme(str(typ)) is audio.figurenstimmen[typ, "ultimate"]
    # Vorherige Originaldateien und ausdrückliche Varianten bleiben erhalten.
    for typ in (0, 2):
        assert pfad_zu_ressource("medien", "stimmen", "standard",
                                 f"ultimate_{typ}.ogg").is_file()
        audio.setze_ultimate_varianten({str(typ): "a"})
        assert audio._ultimate_stimme(str(typ)) is audio.ultimate_varianten_stimmen[str(typ), "a"]
    audio.setze_ultimate_varianten({})


def test_figurenrufe_fifo_fallback_und_kontext(audio):
    _private_besetzung(audio)
    audio.stimmen_zuruecksetzen()
    audio.stimmen_kontext("spiel", pausiert=True)
    audio.stimme("combo2", typ=2)
    audio.stimme("spezial", typ=0)
    audio.stimme("sieg", typ=4)
    audio.stimme("niederlage", typ=2)
    audio.stimme("combo3", typ=1)
    audio.stimme("combo4", typ=4)  # Noch kein Ren-Komboruf.
    audio.stimme("ultimate_4")
    assert list(audio._stimmen_warteschlange) == [
        audio.figurenstimmen[2, "combo"],
        audio.figurenstimmen[0, "spezial"],
        audio.figurenstimmen[4, "sieg"],
        audio.figurenstimmen[2, "niederlage"],
        audio.stimmen["combo3"], audio.stimmen["combo4"],
        audio.figurenstimmen[4, "ultimate"],
    ]
    assert not audio.figurenstimme(4, "niederlage")
    assert not pygame.mixer.Channel(2).get_busy()
    audio.stimmen_kontext("figur")
    assert not audio._stimmen_warteschlange
    assert audio.figurenstimme(0, "gruss")
    assert pygame.mixer.Channel(2).get_sound() is audio.figurenstimmen[0, "gruss"]
    audio.setze_lautstaerken(.3, .5, False, stimmen=False)
    assert not pygame.mixer.Channel(2).get_busy()
    assert not audio.figurenstimme(2, "auswahl")
    audio.setze_lautstaerken(.38, .55, False, stimmen=True)
    audio.stimmen_kontext("spiel")


def test_keine_private_besetzung_weiter_offline_spielfaehig(monkeypatch, tmp_path):
    echt = audiomodul.pfad_zu_ressource

    def ohne_private_medien(*teile):
        if "heygen" in teile or "final" in teile:
            return tmp_path.joinpath(*teile)
        return echt(*teile)

    monkeypatch.setattr(audiomodul, "pfad_zu_ressource", ohne_private_medien)
    pygame.init()
    try:
        a = Audio()
        assert a.aktiv and not a.figurenstimmen
        a.stimmen_kontext("spiel", pausiert=True)
        a.stimme("combo2", typ=0)
        a.stimme("ultimate_4")
        assert list(a._stimmen_warteschlange) == [a.stimmen["combo2"], a.stimmen["spezial"]]
    finally:
        pygame.quit()
