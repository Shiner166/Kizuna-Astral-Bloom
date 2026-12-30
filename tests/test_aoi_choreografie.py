"""Renderer-Regressionen der räumlichen Ultimate, ohne Legacy-Animation."""
import os
from types import SimpleNamespace
import hashlib

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from spiel import aoi_25d_szene as raumszene
from spiel.aoikinematik import (
    AOI_KINO_VOLL, AOI_KINO_KURZ, _filmphase, aoi_kino_deckt_brett,
    zeichne_aoi_kino,
)
from spiel.darstellung import Darstellung


@pytest.fixture
def renderer():
    pygame.init()
    pygame.display.set_mode((1280,720))
    d=Darstellung()
    a=SimpleNamespace(
        darstellung=d, zeichenflaeche=pygame.Surface((1280,720)),
        sprache=SimpleNamespace(sprache="en"),
    )
    try:
        yield a
    finally:
        pygame.quit()


def _frame(a,phase,dauer=AOI_KINO_VOLL):
    # Jedes Einzelbild erhält das unveränderte Brett. Die Funktion darf
    # nicht voraussetzen, dass der unmittelbar vorige Kinoframe lief.
    a.zeichenflaeche.fill((16,56,94))
    zeichne_aoi_kino(a,dauer-phase,dauer)
    return hashlib.sha256(pygame.image.tobytes(a.zeichenflaeche,"RGB")).digest()


def test_neue_phase_deckt_brett_nur_bis_zum_wasserstoss():
    for dauer in (AOI_KINO_VOLL, AOI_KINO_KURZ):
        zeiten=[i*dauer/100 for i in range(101)]
        phasen=[_filmphase(dauer-t,dauer) for t in zeiten]
        assert phasen==sorted(phasen)
        assert phasen[-1]==pytest.approx(AOI_KINO_VOLL)
        assert any(1.15<phase<2.88 for phase in phasen)
        assert any(2.88<phase<3.6 for phase in phasen)
        for t,phase in zip(zeiten[:-1],phasen[:-1]):
            assert aoi_kino_deckt_brett(dauer-t,dauer)==(.43<=phase<2.88)


def test_raeumlicher_renderer_und_zeitabhaengige_schichten(renderer, monkeypatch):
    assert raumszene.szene_25d_verfuegbar(renderer.darstellung)
    szenen=[]
    wellen=[]
    orig_szene=raumszene.zeichne_szene_25d
    orig_welle=raumszene.zeichne_welle_25d
    def szene(ziel,d,phase):
        szenen.append(phase)
        return orig_szene(ziel,d,phase)
    def welle(ziel,d,phase):
        wellen.append(phase)
        return orig_welle(ziel,d,phase)
    monkeypatch.setattr(raumszene,"zeichne_szene_25d",szene)
    monkeypatch.setattr(raumszene,"zeichne_welle_25d",welle)
    # Der 2,5D-Wellenübergang erzeugt sein eigenes, einmalig gecachtes
    # Schlussbild bei Phase 2,88; spätere Frames müssen es wiederverwenden.
    raumszene._schlussbild.cache_clear()
    bilder=[_frame(renderer,t) for t in (1.35,1.94,2.70,3.10,3.40)]
    assert szenen==pytest.approx([1.35,1.94,2.70,2.88])
    assert wellen==pytest.approx([3.10,3.40])
    assert len(set(bilder))==len(bilder)
    # Sprung vor, zurück und wieder vor bleibt deterministisch.
    assert _frame(renderer,1.94)==bilder[1]
    assert _frame(renderer,2.70)==bilder[2]


@pytest.mark.parametrize("fehlend", [
    (raumszene.FERNE,raumszene.BUEHNE),
    raumszene.POSEN,
    (raumszene.BLUETE,raumszene.KRONE,raumszene.WELLE),
])
def test_unvollstaendige_kinomedien_haben_sicheren_rueckfall(renderer, monkeypatch, fehlend):
    d=renderer.darstellung
    original=d._originalbild
    monkeypatch.setattr(d,"_originalbild",lambda name: None if name in fehlend else original(name))
    for phase in (1.62,2.2,2.7,3.1,3.5):
        assert _frame(renderer,phase)
    assert _frame(renderer,1.62)!=_frame(renderer,2.7)
