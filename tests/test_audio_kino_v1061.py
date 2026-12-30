"""Kinowasser: Medien, Zeitlängen, Mixertrennung und stummer Rückfall."""
from array import array
import hashlib
import math
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

import spiel.audio as audiomodul
from spiel.audio import Audio, KINO_AOI_DATEIEN, KINO_AOI_KANAL
from spiel.aoikinematik import AOI_KINO_VOLL, AOI_KINO_KURZ


@pytest.fixture(scope="module")
def audio():
    pygame.init()
    try:
        instanz = Audio()
        assert instanz.aktiv
        yield instanz
    finally:
        pygame.quit()


@pytest.fixture(autouse=True)
def kanalkontrolle(audio):
    audio.kino_aoi_stop()
    audio.setze_lautstaerken(.38, .55, False)
    yield
    audio.kino_aoi_stop()
    pygame.mixer.Channel(4).stop()


def test_kinomedien_dekodierbar_passgenau_und_begrenzt(audio):
    assert set(audio.kino_aoi_toene) == set(KINO_AOI_DATEIEN) == {
        AOI_KINO_VOLL, AOI_KINO_KURZ}
    fingerabdruecke = set()
    for dauer, ton in audio.kino_aoi_toene.items():
        assert abs(ton.get_length() - dauer) <= .04
        roh = ton.get_raw()
        pcm = array("h", roh)
        spitze = max(map(abs, pcm)) / 32768.
        rms = math.sqrt(sum(wert*wert for wert in pcm) / len(pcm)) / 32768.
        # Genügend Headroom für die übrigen Kanäle; kein leerer Stummton.
        assert .1 <= spitze <= .8 and .025 <= rms <= .15
        # Kurze Ein-/Ausblenden vermeiden harte Audio-Kanten.
        assert max(map(abs, pcm[:128])) < .01 * 32768
        assert max(map(abs, pcm[-128:])) < .01 * 32768
        fingerabdruecke.add(hashlib.sha256(roh).digest())
    assert len(fingerabdruecke) == 2


@pytest.mark.parametrize("dauer", [AOI_KINO_VOLL, AOI_KINO_KURZ])
def test_eigener_kanal_pause_fortsetzung_und_stop(audio, dauer):
    kino = pygame.mixer.Channel(KINO_AOI_KANAL)
    treffer = pygame.mixer.Channel(4)
    audio.kino_aoi_sync(pausiert=True)  # Kein Ton ohne Start.
    assert not kino.get_busy() and not audio._kino_aoi_pausiert
    audio.kino_aoi_start(dauer)
    assert kino.get_busy() and kino.get_sound() is audio.kino_aoi_toene[dauer]
    assert not treffer.get_busy()
    audio.kino_aoi_sync(pausiert=True)
    assert audio._kino_aoi_pausiert
    audio.kino_aoi_sync(pausiert=True)
    audio.kino_aoi_sync(pausiert=False)
    assert kino.get_busy() and not audio._kino_aoi_pausiert
    audio.spiele("ultimate_0")
    assert treffer.get_busy() and kino.get_busy()
    audio.kino_aoi_stop()
    audio.kino_aoi_stop()
    assert not kino.get_busy() and treffer.get_busy()
    assert not audio._kino_aoi_aktiv and not audio._kino_aoi_pausiert
    audio.kino_aoi_sync(pausiert=True)
    assert not kino.get_busy()


def test_kinoton_respektiert_effektregler_stumm_und_sofort(audio):
    kino = pygame.mixer.Channel(KINO_AOI_KANAL)
    audio.kino_aoi_start(0.)
    assert not kino.get_busy()
    audio.kino_aoi_start(AOI_KINO_VOLL)
    audio.setze_lautstaerken(.4, .3, False, stimmen=False)
    assert kino.get_busy()
    assert kino.get_volume() == pytest.approx(.3 * .95, abs=.01)
    audio.setze_lautstaerken(.4, 0., False)
    assert not kino.get_busy()
    audio.kino_aoi_start(AOI_KINO_VOLL)
    assert not kino.get_busy()
    audio.setze_lautstaerken(.4, .7, False)
    audio.kino_aoi_sync()
    assert not kino.get_busy()
    audio.kino_aoi_start(AOI_KINO_KURZ)
    assert kino.get_busy()
    audio.setze_lautstaerken(.4, .7, True)
    assert not kino.get_busy()
    audio.kino_aoi_start(AOI_KINO_KURZ)
    assert not kino.get_busy()
    audio.setze_lautstaerken(.4, .7, False)
    audio.kino_aoi_sync()
    assert not kino.get_busy()


def test_kinoton_ohne_medien_oder_mit_defekter_datei(audio, monkeypatch, tmp_path):
    echt = audiomodul.pfad_zu_ressource
    (tmp_path / KINO_AOI_DATEIEN[AOI_KINO_VOLL]).write_bytes(b"Kein Audio")

    def ohne_medien(*teile):
        return tmp_path / teile[-1] if "effekte" in teile else echt(*teile)

    monkeypatch.setattr(audiomodul, "pfad_zu_ressource", ohne_medien)
    ohne = Audio()
    assert ohne.aktiv and not ohne.kino_aoi_toene
    ohne.kino_aoi_start(AOI_KINO_VOLL)
    ohne.kino_aoi_sync(pausiert=True)
    ohne.kino_aoi_stop()
    assert not pygame.mixer.Channel(KINO_AOI_KANAL).get_busy()
    ohne.spiele("ultimate_0")
    assert pygame.mixer.Channel(4).get_busy()
