"""Visuelle Regressionen für lebende Materialien und individuelle Tätigkeiten."""
from copy import deepcopy
import os

os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")

import numpy as np
import pygame
import pytest

from spiel.havenleben import (
    AKTIVITAETEN, REQUISITEN_DATEI, _requisite, _rechteck,
    _BLUETEN, _BANNER, _WASSER, _TEICHE,
    insel_leben_zeichnen, gebaeude_leben_zeichnen,
    gefaehrten_aktivitaet_zeichnen, gefaehrten_pose, aktivitaet_text,
    gefaehrten_aktionsbild,
)
from spiel.haven_25d import INSEL_BEREICH
from spiel.havenatmosphaere import havenatmosphaere
from spiel.havenoberflaeche import _chibi, HAVEN_HELDEN_TASTEN
from spiel.anwendung import Anwendung
from spiel.ausbau import GEBAEUDE


def _textur():
    b=pygame.Surface((1280,720),depth=32)
    x,y=np.indices(b.get_size())
    farben=np.stack(((x*11+y*3)%256,(x*7+y*13)%256,(x*3+y*17)%256),axis=-1).astype(np.uint8)
    pygame.surfarray.blit_array(b,farben)
    return b,farben


def test_materialanimation_veraendert_lokale_texturen_und_nicht_die_hud_flaechen():
    b,original=_textur()
    a=havenatmosphaere(5.2)
    insel_leben_zeichnen(b,a)
    erste=pygame.surfarray.array3d(b)
    # Jedes vorhandene Material bewegt sich tatsächlich, auch ohne die
    # Hintergrundkamera, die Himmelswolken oder die separat gemalten Funken.
    for region in (_BLUETEN[0],_BANNER[0],_WASSER[0],_TEICHE[0]):
        r=_rechteck(*region)
        assert np.any(erste[r.x:r.right,r.y:r.bottom]!=original[r.x:r.right,r.y:r.bottom])
    assert np.array_equal(erste[:,:85],original[:,:85])
    assert np.array_equal(erste[:,INSEL_BEREICH.bottom+1:],original[:,INSEL_BEREICH.bottom+1:])
    pygame.surfarray.blit_array(b,original)
    insel_leben_zeichnen(b,a)
    assert np.array_equal(pygame.surfarray.array3d(b),erste)
    pygame.surfarray.blit_array(b,original)
    insel_leben_zeichnen(b,havenatmosphaere(8.7))
    assert not np.array_equal(pygame.surfarray.array3d(b),erste)
    pygame.surfarray.blit_array(b,original)
    insel_leben_zeichnen(b,havenatmosphaere(40,True))
    assert np.array_equal(pygame.surfarray.array3d(b),original)


def test_sechs_haeuser_nur_nach_realem_bau_animiert():
    b,original=_textur()
    r=pygame.Rect(500,200,120,110)
    a=havenatmosphaere(9.1)
    for i in range(6):
        pygame.surfarray.blit_array(b,original)
        gebaeude_leben_zeichnen(b,i,0,r,a)
        assert np.array_equal(pygame.surfarray.array3d(b),original)
        gebaeude_leben_zeichnen(b,i,3,r,a)
        neu=pygame.surfarray.array3d(b)
        assert not np.array_equal(neu,original)
        assert np.array_equal(neu[:r.x],original[:r.x])
        pygame.surfarray.blit_array(b,original)
        gebaeude_leben_zeichnen(b,i,3,r,havenatmosphaere(9.1,True))
        assert np.array_equal(pygame.surfarray.array3d(b),original)


@pytest.mark.parametrize("phase",("tag","abend","nacht","morgen"))
def test_gewaehlte_tageszeiten_respektieren_reduzierte_bewegung(phase):
    assert havenatmosphaere(3,False,phase).phase==phase
    assert havenatmosphaere(110,False,phase).phase==phase
    ruhig=havenatmosphaere(1,True,phase)
    assert ruhig.phase==phase and not ruhig.bewegung
    assert ruhig==havenatmosphaere(300,True,phase)


def test_alle_acht_neuen_requisiten_und_sieben_eigene_taetigkeiten(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    app=Anwendung()
    try:
        app.startbild_zeit=0.
        app.name_eingabe="Leben"
        app._profil_bestaetigen()
        d=app.darstellung
        assert d._originalbild(REQUISITEN_DATEI) is not None
        for i in range(8):
            s=_requisite(d,i)
            assert s is not None and 10<=max(s.get_size())<=78 and s.get_bounding_rect().w>4
        assert len(set(AKTIVITAETEN))==7
        b=pygame.Surface((1280,720))
        for r,typ in HAVEN_HELDEN_TASTEN:
            original=_chibi(d,typ)
            assert original is not None
            assert gefaehrten_pose(original,typ,0,False) is original
            assert gefaehrten_pose(original,typ,15.2,True).get_size()==original.get_size()
            for sprache in ("en","de"):
                assert aktivitaet_text(typ,sprache)
            frames=[]
            for t in (2.,3.8,5.):
                b.fill((24,41,63))
                # Yuki und Kai handeln mit gezeichneten Körper-Keyposes.
                # Die anderen fünf Gefährten behalten ihre Requisiten.
                aktion=gefaehrten_aktionsbild(d,typ,t,True)
                if aktion is not None:
                    b.blit(aktion,aktion.get_rect(midbottom=(r.centerx,r.bottom-20)))
                gefaehrten_aktivitaet_zeichnen(d,b,typ,r.centerx,r.bottom-20,r,havenatmosphaere(t),False)
                frames.append(pygame.image.tobytes(b,"RGB"))
            assert len(set(frames))>1,typ
        daten=app.speicherung.daten
        daten["stadt"]["gebaeude"].update({k:3 for k in GEBAEUDE})
        vorher=deepcopy(daten)
        datei=app.speicherung.pfad.read_bytes()
        for t in (1,5,45,65):
            app.zeit=t
            app._rendern()
        assert daten==vorher
        assert app.speicherung.pfad.read_bytes()==datei
    finally:
        pygame.quit()
