"""Abnahme der bebilderten gemeinsamen Astral-Haven-Keyposes."""
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest
from spiel.havenatmosphaere import havenatmosphaere
from spiel.haven_ereignis_bilder import (
    EREIGNIS_ANKER, EREIGNIS_DATEIEN, ereignis_rechteck, ereignis_klick,
    ereignis_zeichnen, ereignis_verfuegbar, _gruppenbilder, _POSE_FENSTER,
)


class _Bildquelle:
    def _originalbild(self, name):
        datei = Path(__file__).resolve().parents[1] / "medien" / "grafiken" / name
        return pygame.image.load(str(datei)).convert_alpha()


class _OhneBilder:
    def _originalbild(self, name):
        return None


class _FehlerhafterAtlas:
    def _originalbild(self, name):
        # Ein fehlerhaftes geschlossenes Bild darf die Figuren nicht ersetzen.
        s = pygame.Surface((256, 256), pygame.SRCALPHA)
        s.fill((255, 255, 255, 255))
        return s


@pytest.fixture
def bildquelle():
    pygame.display.init()
    pygame.display.set_mode((2, 2))
    yield _Bildquelle()
    pygame.display.quit()


@pytest.mark.parametrize("index", range(4))
def test_ereignis_originalpaare_gleicher_anker_und_unterschiedliche_keyposes(bildquelle, index):
    assert len(EREIGNIS_DATEIEN) == 2
    assert ereignis_verfuegbar(bildquelle, index)
    bilder = _gruppenbilder(bildquelle, index)
    assert len(bilder) == 2
    for s in bilder:
        assert 70 <= s.get_width() <= 105
        assert 50 <= s.get_height() <= 65
        assert s.get_masks()[3]
        rahmen = s.get_bounding_rect(min_alpha=96)
        assert rahmen.w >= 50 and rahmen.h >= 32
        assert s.get_rect().contains(rahmen)
        assert rahmen.bottom >= s.get_height() - 3
        assert ereignis_rechteck(index).contains(s.get_rect(midbottom=EREIGNIS_ANKER[index]))
    # Der echte zeichnerische Posenwechsel ist nicht nur ein Partikeleffekt.
    assert pygame.image.tobytes(bilder[0], "RGBA") != pygame.image.tobytes(bilder[1], "RGBA")
    assert _gruppenbilder(bildquelle, index) is bilder


@pytest.mark.parametrize("index", range(4))
def test_ereignis_animation_und_reduzierte_bewegung(bildquelle, index):
    def frame(zeit, reduziert=False, tageszeit="tag"):
        s = pygame.Surface((1280, 720), pygame.SRCALPHA)
        assert ereignis_zeichnen(bildquelle, s, havenatmosphaere(zeit, reduziert, tageszeit), index, zeit)
        assert ereignis_rechteck(index).contains(s.get_bounding_rect())
        return pygame.image.tobytes(s, "RGBA")
    _, start, ende = _POSE_FENSTER[index]
    assert frame(0.) != frame((start + ende) / 2)
    assert frame(0., True) == frame(550., True)
    assert frame(0., True, "nacht") != frame(0., True, "tag")
    assert frame(1.2) == frame(1.2)


def test_fehlender_und_defekter_atlas_hat_sicheren_rueckfall():
    s = pygame.Surface((1280, 720), pygame.SRCALPHA)
    original = pygame.image.tobytes(s, "RGBA")
    for d in (_OhneBilder(), _FehlerhafterAtlas()):
        for index in (-1, 0, 1, 2, 3, 4, None):
            assert not ereignis_verfuegbar(d, index)
            assert not ereignis_zeichnen(d, s, havenatmosphaere(3.), index, 3.)
    assert pygame.image.tobytes(s, "RGBA") == original


@pytest.mark.parametrize("index", range(4))
def test_ereignisklick_nur_tatsaechliche_figur_nicht_transparenter_rand(bildquelle, index):
    bilder = _gruppenbilder(bildquelle, index)
    _, start, ende = _POSE_FENSTER[index]
    for pose, zeit in enumerate((0., (start + ende) / 2)):
        bild = bilder[pose]
        rahmen = bild.get_rect(midbottom=EREIGNIS_ANKER[index])
        mask = pygame.mask.from_surface(bild, 96)
        gefunden = [None, None]
        for y in range(bild.get_height()):
            for x in range(bild.get_width()):
                k = mask.get_at((x, y))
                if gefunden[k] is None:
                    gefunden[k] = (rahmen.x + x, rahmen.y + y)
        assert None not in gefunden
        assert not ereignis_klick(bildquelle, index, zeit, gefunden[0], True)
        assert ereignis_klick(bildquelle, index, zeit, gefunden[1], True)
        assert not ereignis_klick(bildquelle, index, zeit, (0, 0), True)
