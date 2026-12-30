"""Renderer der sechs neuen filmischen Astralkünste: reine, deterministische Frames."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
from types import SimpleNamespace
import hashlib
import pygame
import pytest
from spiel.darstellung import Darstellung
from spiel import heldenkino as kino


@pytest.fixture
def renderer():
    pygame.init()
    pygame.display.set_mode((1280,720))
    d=Darstellung()
    a=SimpleNamespace(darstellung=d,zeichenflaeche=pygame.Surface((1280,720)),
                      sprache=SimpleNamespace(sprache="en"))
    try:
        yield a
    finally:
        kino._schlussbild.cache_clear()
        kino._titelflaeche.cache_clear()


def _frame(a,typ,phase,dauer=3.6):
    a.zeichenflaeche.fill((16,38,61))
    kino.zeichne_heldenkino(a,typ,max(0.,dauer-phase),dauer)
    return hashlib.sha256(pygame.image.tobytes(a.zeichenflaeche,"RGB")).digest()


@pytest.mark.parametrize("typ",range(1,7))
def test_heldenkino_zeitphasen_und_determinismus(renderer,typ):
    a=renderer
    assert kino.heldenkino_verfuegbar(a.darstellung,typ)
    bilder=[_frame(a,typ,t) for t in (.20,.85,1.61,2.52,3.10,3.48)]
    assert len(set(bilder))==len(bilder)
    assert _frame(a,typ,1.61)==bilder[2]
    assert _frame(a,typ,3.10)==bilder[4]
    # Reguläres Ende gibt das bereits gezeichnete Brett vollständig frei.
    a.zeichenflaeche.fill((16,38,61))
    vorher=pygame.image.tobytes(a.zeichenflaeche,"RGB")
    kino.zeichne_heldenkino(a,typ,0.,3.6)
    assert vorher==pygame.image.tobytes(a.zeichenflaeche,"RGB")
    # Kurzfassung springt in die Bühne, aber läuft mit denselben Koordinaten.
    assert _frame(a,typ,.30,.92)!=_frame(a,typ,.76,.92)


def test_kameras_perspektive_und_verschiedene_pfade():
    pfade=[kino._kamera(typ,.62) for typ in range(1,7)]
    assert len(set(pfade))==6
    assert kino._kamera(1,.03)!=kino._kamera(1,.96)
    for k in pfade:
        v=kino.RaumVFX(k,1,1.,k.distanz)
        p0=k.projiziere(1.,1.4,-1.)
        p1=k.projiziere(1.,1.4,1.)
        assert p0[2]>p1[2] and p1[3]>p0[3]
        assert v.projektion(1.,1.4,1.)==pytest.approx(p1)


def test_geometrien_besitzen_vorder_hintertiefe_und_eigene_formen():
    formen=set()
    for typ,effekt in kino._MOTIVE.items():
        k=kino._kamera(typ,.85)
        v=kino.RaumVFX(k,typ,1.,k.distanz)
        effekt(v,.85,.82,.62)
        # Beide Tiefenseiten enthalten projizierte FX-Elemente.
        assert min(o[0] for o in v.objekte)<v.figurentiefe<max(o[0] for o in v.objekte)
        formen.add((len(v.objekte),tuple(sorted({o[1] for o in v.objekte}))))
    assert len(formen)==6


def test_fehlende_medien_robuster_rueckfall(renderer,monkeypatch):
    a=renderer
    original=a.darstellung._originalbild
    monkeypatch.setattr(a.darstellung,"_originalbild",
                       lambda name: None if name.startswith("kino_held_") else original(name))
    for typ in range(1,7):
        assert kino.heldenkino_verfuegbar(a.darstellung,typ)
        assert _frame(a,typ,1.57)!=_frame(a,typ,2.68)
    kino._schlussbild.cache_clear()


def test_ohne_numpy_verformt_und_brett_phasen(renderer,monkeypatch):
    a=renderer
    monkeypatch.setattr(kino.mesh,"np",None)
    assert _frame(a,4,1.51)!=_frame(a,4,1.90)
    for dauer in (.92,3.6):
        assert not kino.heldenkino_deckt_brett(dauer,dauer)
        assert kino.heldenkino_deckt_brett(dauer*.50,dauer)
        assert not kino.heldenkino_deckt_brett(.02,dauer)
        assert not kino.heldenkino_deckt_brett(0,dauer)
