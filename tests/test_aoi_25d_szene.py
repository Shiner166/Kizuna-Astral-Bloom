"""Gezielte Regressionen: räumliche Projektion und Aoi-Bühne 4.0."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import hashlib
import pygame
import pytest

from spiel.darstellung import Darstellung
from spiel.aoi_25d_szene import (
    PerspektivKamera, _kamera, _lotusobjekte, _wassersegmente,
    FERNE, MITTE, VORNE, TROPFEN, szene_25d_verfuegbar,
    zeichne_szene_25d, zeichne_welle_25d,
)


@pytest.fixture
def renderer():
    pygame.init()
    pygame.display.set_mode((1280,720))
    try:
        yield Darstellung(),pygame.Surface((1280,720))
    finally:
        pygame.quit()


def test_kamera_perspektive_nahe_objekte_besitzen_groesseren_faktor():
    kamera=PerspektivKamera(0.,0.,7.,1.5,640.,360.)
    hinten=kamera.projiziere(1.,1.5,-3.)
    mitte=kamera.projiziere(1.,1.5,0.)
    vorne=kamera.projiziere(1.,1.5,3.)
    assert vorne[2]<mitte[2]<hinten[2]
    assert vorne[3]>mitte[3]>hinten[3]
    assert vorne[0]>mitte[0]>hinten[0]
    assert kamera.projiziere(0.,1.5,8.) is None


def test_orbit_projiziert_weltobjekte_je_nach_tiefe_unterschiedlich():
    c1,c2=_kamera(.04),_kamera(.52)
    # Nahe Säule und ferner Torbogen reagieren deutlich unterschiedlich
    # auf Orbit/Dolly, statt synchron auf einem Bildschirmbild zu gleiten.
    a,b=c1.projiziere(-3.55,0,1.8),c2.projiziere(-3.55,0,1.8)
    c,d=c1.projiziere(-5.7,0,-3.8),c2.projiziere(-5.7,0,-3.8)
    assert abs((a[0]-b[0])-(c[0]-d[0]))>25
    assert a[3] != pytest.approx(b[3])


def test_lotus_und_water_helix_haben_vorder_und_hintertiefe():
    kamera=_kamera(.56)
    koerper=kamera.projiziere(0.,.5,0.)
    lotus=_lotusobjekte(kamera,.56)
    wasser=_wassersegmente(kamera,.56,1.,0.)
    for liste in (lotus,wasser):
        tiefen=[p[0] for p in liste]
        assert min(tiefen)<koerper[2]<max(tiefen)
        assert tiefen==sorted(tiefen,reverse=True)


def _bild(ziel,d,phase):
    ziel.fill((17,42,63))
    if phase<2.88:
        anker=zeichne_szene_25d(ziel,d,phase)
        assert anker and {"kopf","hand","fuss","rect"}<=set(anker)
    else:
        zeichne_welle_25d(ziel,d,phase)
    return hashlib.sha256(pygame.image.tobytes(ziel,"RGB")).digest()


def test_25d_rendering_deterministisch_und_kompletter_brettreveal(renderer):
    d,ziel=renderer
    assert szene_25d_verfuegbar(d)
    phase=1.35,1.91,2.50,2.82,3.10,3.42
    frames=[_bild(ziel,d,p) for p in phase]
    assert len(set(frames))==len(frames)
    assert _bild(ziel,d,phase[2])==frames[2]
    assert _bild(ziel,d,phase[4])==frames[4]
    # Bei regulärem Ende verändert der Renderer das schon gezeichnete
    # Spielbrett nicht mehr: keine Filmanteile können den Treffer verdecken.
    ziel.fill((17,42,63))
    vorher=pygame.image.tobytes(ziel,"RGB")
    zeichne_welle_25d(ziel,d,3.6)
    assert vorher==pygame.image.tobytes(ziel,"RGB")


def test_fehlende_neue_tiefenmedien_erlauben_altgrafik_rueckfall(renderer,monkeypatch):
    d,ziel=renderer
    original=d._originalbild
    monkeypatch.setattr(d,"_originalbild",lambda name: None if name in
                        (FERNE,MITTE,VORNE,TROPFEN) else original(name))
    assert szene_25d_verfuegbar(d)
    assert _bild(ziel,d,1.70)!=_bild(ziel,d,2.70)
    assert _bild(ziel,d,3.32)
