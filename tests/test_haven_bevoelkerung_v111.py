"""Regressionen des sichtbaren, rein dekorativen Stadtverkehrs."""
import math
import os

os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")

import pygame
import pytest

from spiel.haven_bevoelkerung import (
    BEWOHNER_DATEI,VERKEHR_DATEI,LAUFWEGE,laufpose,frachtpose,
    _weglaengen,_sprite,bevoelkerung_zeichnen,himmelsverkehr_zeichnen,
    hafenverkehr_zeichnen)
from spiel.havenatmosphaere import havenatmosphaere
from spiel.anwendung import Anwendung


@pytest.mark.parametrize("weg",LAUFWEGE)
def test_bewohner_laufen_tatsaechlich_und_bleiben_auf_dem_weg(weg):
    laengen,gesamt=_weglaengen(weg.punkte)
    halb=gesamt/weg.tempo+weg.pause
    anfang=laufpose(weg,0.)
    krypt=laufpose(weg,2*halb)
    assert math.hypot(anfang.x-krypt.x,anfang.y-krypt.y)<1e-6
    posen=[laufpose(weg,i/20.) for i in range(math.ceil(2*halb*20))]
    assert {p.bild for p in posen if p.laeuft}=={0,1,2,3}
    assert len({(round(p.x),round(p.y)) for p in posen})>60
    assert {p.links for p in posen}=={False,True}
    assert len({(p.x,p.y) for p in posen if not p.laeuft})==2
    assert {p.bild for p in posen if not p.laeuft}=={1}
    for p,q in zip(posen,posen[1:]):
        assert math.hypot(p.x-q.x,p.y-q.y)<=weg.tempo/20.+1e-6
    reduziert=laufpose(weg,0.,False)
    assert reduziert==laufpose(weg,12345.,False)
    assert not reduziert.laeuft


def test_frachtfahrt_hat_ankunft_halt_und_ausfahrt():
    assert frachtpose(4)[0]<334
    halt=frachtpose(9)
    assert halt[0]==334 and not halt[2] and halt[3]>0
    assert frachtpose(23)[0]<334 and frachtpose(23)[2]
    assert frachtpose(32) is None
    # Eintritt und Austritt erst neben der sichtbaren Stadt, nicht durch
    # Herausteleportieren aus einem belebten Bildschirmbereich.
    assert frachtpose(43.-6.1)[0]<=-60
    assert frachtpose(35.-6.1-.01)[0]<=-60


def test_sprite_atlanten_im_echten_renderer(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a=Anwendung()
    try:
        a.name_eingabe="Bevoelkerungstest"
        a._profil_bestaetigen()
        for datei,anzahl,groesse in ((BEWOHNER_DATEI,12,36),(VERKEHR_DATEI,7,100)):
            for i in range(anzahl):
                sprite=_sprite(a.darstellung,datei,i,groesse,False,(255,255,255))
                assert sprite is not None
                assert sprite.get_bounding_rect(min_alpha=96).width>5
                assert sprite.get_flags() & pygame.SRCALPHA
        vor=a.speicherung.pfad.read_bytes()
        b=pygame.Surface((1280,720))
        daten=[]
        for t in (2.,8.,12.):
            a.zeit=t
            atmos=havenatmosphaere(t,False,"tag")
            b.fill((18,24,46))
            himmelsverkehr_zeichnen(a.darstellung,b,atmos)
            hafenverkehr_zeichnen(a.darstellung,b,atmos)
            bevoelkerung_zeichnen(a.darstellung,b,atmos)
            daten.append(pygame.image.tobytes(b,"RGB"))
            a._rendern()
        assert len(set(daten))==3
        assert a.speicherung.pfad.read_bytes()==vor
        frames=[]
        for t in (2.,36.):
            atmos=havenatmosphaere(t,True,"tag")
            b.fill((18,24,46))
            himmelsverkehr_zeichnen(a.darstellung,b,atmos)
            hafenverkehr_zeichnen(a.darstellung,b,atmos)
            bevoelkerung_zeichnen(a.darstellung,b,atmos)
            frames.append(pygame.image.tobytes(b,"RGB"))
        assert frames[0]==frames[1]
    finally:
        pygame.quit()
