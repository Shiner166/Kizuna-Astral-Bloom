"""Akios Phönix: Flug, interpolierte Zeichnungen, Rückfall und Zeitverhalten."""
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
from types import SimpleNamespace
import hashlib
import pygame
import pytest
from spiel import akio_phoenix as flug
from spiel import heldenkino as kino
from spiel.darstellung import Darstellung


@pytest.fixture
def buehne():
    pygame.init()
    pygame.display.set_mode((1280,720))
    d=Darstellung()
    a=SimpleNamespace(darstellung=d,zeichenflaeche=pygame.Surface((1280,720)),
                      sprache=SimpleNamespace(sprache="en"))
    yield a
    kino._schlussbild.cache_clear()
    kino._titelflaeche.cache_clear()


def test_flugbahn_betritt_bild_und_gewinnt_tiefe():
    start=flug.flugzustand(0.)
    mitte=flug.flugzustand(.5)
    ende=flug.flugzustand(.78)
    p0=kino._kamera(6,0.).projiziere(*start.ort)
    p1=kino._kamera(6,.5).projiziere(*mitte.ort)
    p2=kino._kamera(6,.78).projiziere(*ende.ort)
    assert p0[0]<90 and p1[0]>300 and p2[0]>450
    assert p0[2]>p1[2] and p0[3]<p1[3]
    assert p2[1]>160 # Kopf bleibt trotz prächtiger Flügel im Kinofenster.
    assert p2[2]>kino._kamera(6,.78).projiziere(0,1.5,0)[2]
    assert flug.flugzustand(-1.)==start
    assert flug.flugzustand(2.)==flug.flugzustand(1.)


def test_fluegelschlaege_und_ausgebreitete_schlussfigur():
    werte=[flug.flugzustand(i/100).fluegel for i in range(101)]
    assert max(werte)>.95 and min(werte)<-.90
    assert sum(a*b<0 for a,b in zip(werte,werte[1:]))>=4
    assert abs(werte[-1])<.001
    assert flug.flugzustand(1.).breite>flug.flugzustand(0.).breite


def test_vier_transparente_posen_und_zwischenbilder(buehne):
    bilder=flug.flugbilder(buehne.darstellung)
    assert len(bilder)==4 and all(b.get_size()==(887,444) for b in bilder)
    assert len({hashlib.sha256(pygame.image.tobytes(b,"RGBA")).digest() for b in bilder})==4
    assert all(b.get_flags() & pygame.SRCALPHA for b in bilder)
    posen=[flug.flugtextur(bilder,i/16) for i in range(-16,17)]
    assert len({hashlib.sha256(pygame.image.tobytes(b,"RGBA")).digest() for b in posen})>=20
    assert flug._flugtextur.cache_info().currsize<=36
    assert flug.flugtextur(bilder,0.) is posen[16]


def _frame(a,phase,dauer=3.6):
    a.zeichenflaeche.fill((16,38,61))
    kino.zeichne_heldenkino(a,6,dauer-phase,dauer)
    return hashlib.sha256(pygame.image.tobytes(a.zeichenflaeche,"RGB")).digest()


def test_film_deterministisch_voll_und_kurz(buehne):
    frames=[_frame(buehne,t) for t in (1.15,1.38,1.65,1.95,2.25,2.70,3.10)]
    assert len(set(frames))==len(frames)
    assert _frame(buehne,1.65)==frames[2]
    assert _frame(buehne,.18,.92)!=_frame(buehne,.55,.92)


def test_fehlende_pose_fallback_und_ohne_numpy(buehne,monkeypatch):
    d=buehne.darstellung
    bilder=flug.flugbilder(d)
    with monkeypatch.context() as m:
        original=d._originalbild
        m.setattr(d,"_originalbild",lambda name: None if name==flug.PHOENIX_DATEIEN[1] else original(name))
        assert flug.flugbilder(d) is None
        assert _frame(buehne,1.5)!=_frame(buehne,2.4)
    flug._flugtextur.cache_clear()
    with monkeypatch.context() as m:
        m.setattr(flug,"np",None)
        assert flug.flugtextur(bilder,-1.).get_size()==flug._LEINWAND
        assert _frame(buehne,1.5)!=_frame(buehne,2.4)
    flug._flugtextur.cache_clear()
