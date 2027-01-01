"""Vordergrundverkehr über der Insel: sichtbare, aber seltene Flugbewegung."""
import math
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from spiel.anwendung import Anwendung
from spiel.haven_bevoelkerung import (
    UEBERFLUG_SCHIFF, UEBERFLUG_VOEGEL, _flugneigung, _sprite, _vogelkontrast,
    ueberflug_schiff, ueberflug_voegel, vordergrundverkehr_zeichnen,
)
from spiel.havenatmosphaere import havenatmosphaere


@pytest.mark.parametrize("plan,flug", [
    (UEBERFLUG_SCHIFF, lambda t: tuple(filter(None, (ueberflug_schiff(t),)))),
    (UEBERFLUG_VOEGEL, ueberflug_voegel),
])
def test_ueberflug_ist_sporadisch_und_ganz_ausserhalb_des_bildes(plan,flug):
    start,periode,dauer=plan
    assert not flug(start-.01)
    for runde in range(2):
        anfang=start+runde*periode
        poses = flug(anfang+.001)
        assert poses
        assert all(p.x-p.groesse/2>1280 if p.links
                   else p.x+p.groesse/2<0 for p in poses)
        mitte=flug(anfang+dauer*.5)
        assert all(500<p.x<780 and 120<p.y<475 for p in mitte)
        assert all(p.links==bool(runde) for p in mitte)
        ende=flug(anfang+dauer-.001)
        assert all(p.x+p.groesse/2<0 if p.links
                   else p.x-p.groesse/2>1280 for p in ende)
        assert not flug(anfang+dauer+.01)
        assert not flug(anfang+periode-.01)
        assert dauer<periode*.35
        for i in range(math.floor(dauer*20)-2):
            jetzt, danach=flug(anfang+i/20),flug(anfang+(i+1)/20)
            assert all(math.hypot(p.x-q.x,p.y-q.y)<9
                       for p,q in zip(jetzt,danach))


def test_fluegel_und_segelframes_und_perspektive():
    start,_,dauer=UEBERFLUG_VOEGEL
    poses=[p for i in range(int(dauer*20)) for p in ueberflug_voegel(start+i/20)]
    assert {p.bild for p in poses}=={0,1,2,3}
    assert 40<=min(p.groesse for p in poses)<max(p.groesse for p in poses)<=64
    assert len({p.bild for p in ueberflug_voegel(start+dauer*.5)})>1
    start,_,dauer=UEBERFLUG_SCHIFF
    poses=[ueberflug_schiff(start+i/20) for i in range(int(dauer*20))]
    assert {p.bild for p in poses}=={4,5}
    assert 110<=min(p.groesse for p in poses)<max(p.groesse for p in poses)<=150
    assert len({p.neigung for p in poses})>=3


def test_vordergrundverkehr_im_renderer(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a=Anwendung()
    try:
        a.name_eingabe="Flugverkehrstest"
        a._profil_bestaetigen()
        unveraendert=a.speicherung.pfad.read_bytes()
        b=pygame.Surface((1280,720))
        frei=(18,24,46)
        frames=[]
        for t in (9.5, 12.5, 14.0):
            b.fill(frei)
            atmos=havenatmosphaere(t,False,"tag")
            vordergrundverkehr_zeichnen(a.darstellung,b,atmos)
            # Die Sprite-Bildpunkte liegen selbst auf der mittleren Insel,
            # nicht nur auf dem Himmel oder an einem Rand.
            mitte=b.subsurface((285,190,710,240))
            assert pygame.mask.from_threshold(mitte,frei,(1,1,1,255)).count()<mitte.get_width()*mitte.get_height()
            frames.append(pygame.image.tobytes(b,"RGB"))
        assert len(set(frames))==3
        b.fill(frei)
        vordergrundverkehr_zeichnen(a.darstellung,b,havenatmosphaere(9.5,False,"tag"))
        assert pygame.image.tobytes(b,"RGB")==frames[0]
        for t,bewegung in ((0.,False),(32.,False),(24.,True)):
            b.fill(frei)
            leer=pygame.image.tobytes(b,"RGB")
            vordergrundverkehr_zeichnen(a.darstellung,b,havenatmosphaere(t,not bewegung,"tag"))
            assert pygame.image.tobytes(b,"RGB")==leer
        assert _sprite.cache_info().currsize<=256
        assert _flugneigung.cache_info().currsize<=96
        assert _vogelkontrast.cache_info().currsize<=96
        assert a.speicherung.pfad.read_bytes()==unveraendert
    finally:
        pygame.quit()
