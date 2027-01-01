"""Gezielte Regressionen für den sichtbaren Tagesablauf aller Gefährten."""
from pathlib import Path
import hashlib

import pygame
import pytest

from spiel.havenatmosphaere import havenatmosphaere
from spiel.haven_tagesablauf import (
    AKTIVITAETEN,
    TAGESATLANTEN,
    tagesablauf_bild,
    tagesablauf_text,
    tagesablauf_zeichnen,
    _atlaspose,
    _beleuchtet,
)


class Medien:
    """Lädt echte Spieldateien, ohne Fenster oder Spielstand zu öffnen."""
    def __init__(self, fehlen=False, nur_alte=False):
        self.fehlen = fehlen
        self.nur_alte = nur_alte
        self.bilder = {}

    def _originalbild(self, name):
        if self.fehlen or (self.nur_alte and name in TAGESATLANTEN.values()):
            return None
        if name not in self.bilder:
            datei = Path(__file__).resolve().parents[1] / "medien" / "grafiken" / name
            try:
                self.bilder[name] = pygame.image.load(datei)
            except (OSError, pygame.error):
                self.bilder[name] = None
        return self.bilder[name]


@pytest.mark.parametrize("typ", range(7))
def test_tagesphasen_sind_sichtbar_verschieden_und_zweisprachig(typ):
    d = Medien()
    farben = (54, 80, 111)
    bilddaten = []
    texte = []
    for phase in ("morgen", "abend", "nacht"):
        atmos = havenatmosphaere(5.3, False, phase)
        assert _atlaspose(d, typ, phase) is not None, f"Originalbild für {typ}, {phase} fehlt"
        bild = tagesablauf_bild(d, typ, atmos)
        assert bild is not None
        assert bild.get_size() == (58, 60)
        assert bild.get_bounding_rect(min_alpha=96).w > 16
        assert bild.get_bounding_rect(min_alpha=96).h > 20
        assert 0 < bild.get_bounding_rect(min_alpha=96).y < 40
        vor = hashlib.sha256(pygame.image.tobytes(bild, "RGBA")).digest()
        b = pygame.Surface((220, 220))
        b.fill(farben)
        assert tagesablauf_zeichnen(d, b, typ, 110, 150, atmos) is True
        assert vor == hashlib.sha256(pygame.image.tobytes(bild, "RGBA")).digest()
        bilddaten.append(pygame.image.tobytes(b, "RGB"))
        texte.append((tagesablauf_text(typ, "de", phase),
                      tagesablauf_text(typ, "en", phase)))
    assert len(set(bilddaten)) == 3
    assert len(set(t[0] for t in texte)) == 3
    assert len(set(t[1] for t in texte)) == 3
    assert all(de and en and de != en for de, en in texte)
    # Der bisherige Tag hat Vorrang und wird durch den Aufrufer gezeichnet.
    assert tagesablauf_bild(d, typ, havenatmosphaere(4., False, "tag")) is None
    assert tagesablauf_text(typ, "de", "tag") not in {t[0] for t in texte}


@pytest.mark.parametrize("phase", ("morgen", "abend", "nacht"))
def test_reduzierte_bewegung_ist_statisch_aber_behaelt_neue_pose(phase):
    d = Medien()
    b1 = pygame.Surface((220, 220))
    b2 = pygame.Surface((220, 220))
    b1.fill((26, 51, 74))
    b2.fill((26, 51, 74))
    for typ in range(7):
        x, y = 40+65*(typ%3), 64+65*(typ//3)
        assert tagesablauf_zeichnen(d, b1, typ, x, y, havenatmosphaere(6., True, phase))
        assert tagesablauf_zeichnen(d, b2, typ, x, y, havenatmosphaere(603., True, phase))
    assert pygame.image.tobytes(b1, "RGB") == pygame.image.tobytes(b2, "RGB")


def test_feste_fusslinie_und_nicht_statische_normalanimation():
    d = Medien()
    b1 = pygame.Surface((160, 160))
    b2 = pygame.Surface((160, 160))
    b1.fill((27, 44, 75))
    b2.fill((27, 44, 75))
    a1 = havenatmosphaere(1., False, "morgen")
    a2 = havenatmosphaere(2., False, "morgen")
    tagesablauf_zeichnen(d,b1,0,80,100,a1)
    tagesablauf_zeichnen(d,b2,0,80,100,a2)
    assert pygame.image.tobytes(b1,"RGB") != pygame.image.tobytes(b2,"RGB")
    bild = tagesablauf_bild(d,0,a1)
    assert pygame.image.tobytes(_beleuchtet(bild,(255,255,255),-1).subsurface((0,35,58,25)), "RGBA") == pygame.image.tobytes(_beleuchtet(bild,(255,255,255),1).subsurface((0,35,58,25)), "RGBA")


def test_fehlende_medien_fallen_auf_originalsprites_zurueck():
    a = havenatmosphaere(5.,False,"nacht")
    for typ in range(7):
        assert tagesablauf_bild(Medien(nur_alte=True),typ,a) is not None
    assert tagesablauf_bild(Medien(fehlen=True),0,a) is None
    assert tagesablauf_bild(Medien(),7,a) is None
    assert tagesablauf_text(7,"de","nacht") == ""
