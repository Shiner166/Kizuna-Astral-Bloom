"""Gezielte Regressionstests der deformierbaren, perspektivischen Aoi-Textur."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")

import pygame
import pytest
from spiel import aoi_25d_figur as figur
from spiel.darstellung import Darstellung


@pytest.fixture
def zeichner():
    pygame.init()
    pygame.display.set_mode((1280,720))
    try:
        yield (pygame.Surface((1280,720),pygame.SRCALPHA),Darstellung())
    finally:
        pygame.quit()


def _frame(ziel,d,phase,gier=.62,wind=.75):
    ziel.fill((0,0,0,0))
    anker=figur.zeichne_figur_25d(ziel,d,phase,640,675,620,gier,wind)
    return anker,pygame.image.tobytes(ziel,"RGBA")


def test_alle_keyposen_und_anker_sind_auf_sichtbarer_textur(zeichner):
    ziel,d=zeichner
    assert figur.figur_verfuegbar(d)
    bilder=[]
    for phase in (1.43,2.1,2.69):
        anker,daten=_frame(ziel,d,phase)
        bilder.append(daten)
        for key in ("kopf","hand","hand2"):
            x,y=anker[key]
            assert ziel.get_rect().collidepoint(x,y)
            assert ziel.get_at((x,y)).a>40, (key,phase,(x,y))
        assert abs(anker["fuss"][0]-640)<12
        assert abs(anker["fuss"][1]-675)<12
    assert len(set(bilder))==3


def test_mesh_waehrend_gleicher_pose_reagiert_auf_gier_und_wind(zeichner):
    if figur.np is None:pytest.skip("Optionaler NumPy-Mesh nicht installiert")
    ziel,d=zeichner
    anker_a,bild_a=_frame(ziel,d,2.13,-.8,-1.)
    anker_b,bild_b=_frame(ziel,d,2.13,.8,1.)
    assert bild_a!=bild_b
    assert anker_a["hand"]!=anker_b["hand"] or anker_a["hand2"]!=anker_b["hand2"]
    # Fester Standpunkt trotz der unterschiedlichen Tiefe der Körperbereiche.
    assert anker_a["fuss"]==anker_b["fuss"]==(640,675)
    assert abs(anker_a["kopf"][0]-anker_b["kopf"][0])<35
    gx,gy=figur._gitter(1,2.13,.8,1.)
    # Aufenthaltsgewichte: die verschiedenen Körperbereiche werden nicht
    # als gemeinsam verschobene Bildfläche animiert.
    kopf=figur._anker_verformen(gx,gy,*figur._ANKER[1]["kopf"])
    haar=figur._anker_verformen(gx,gy,.22,.30)
    stoff=figur._anker_verformen(gx,gy,.22,.55)
    assert abs((haar[0]-.22)-(stoff[0]-.22))>.001
    assert abs((kopf[1]-figur._ANKER[1]["kopf"][1])-(haar[1]-.30))>.001


def test_warp_deterministisch_bei_zeitsprung(zeichner):
    ziel,d=zeichner
    anker0,bild0=_frame(ziel,d,2.71,-.25,.4)
    _frame(ziel,d,1.30,.9,-.9)
    _frame(ziel,d,2.01,-.8,.8)
    anker1,bild1=_frame(ziel,d,2.71,-.25,.4)
    assert anker0==anker1 and bild0==bild1


def test_anker_und_pygame_fallback_bei_fehlenden_medien(zeichner,monkeypatch):
    ziel,d=zeichner
    monkeypatch.setattr(figur,"np",None)
    anker,daten=_frame(ziel,d,2.71)
    assert anker["kopf"]!=anker["hand"]
    assert ziel.get_at(anker["kopf"]).a>30
    orig=d._originalbild
    monkeypatch.setattr(d,"_originalbild",lambda name: None if name in figur.POSEN else orig(name))
    assert not figur.figur_verfuegbar(d)
    anker,_=_frame(ziel,d,1.50)
    assert anker["kopf"][1]<anker["fuss"][1]
    assert not ziel.get_bounding_rect()
