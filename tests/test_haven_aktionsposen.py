"""Kais Pflanze ist bodengebunden, Yukis Buch Teil der Körperanimation."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest
import numpy as np
from spiel.havenleben import (
    AKTIONS_DATEI, _aktionsbilder, _pflanzenbild, _requisite,
    gefaehrten_aktionsbild, gefaehrten_aktivitaet_zeichnen, kai_topf_rechteck,
)
from spiel.havenatmosphaere import havenatmosphaere
from spiel.havenoberflaeche import HAVEN_HELDEN_TASTEN
from spiel.ressourcen import pfad_zu_ressource


class _Grafiken:
    def _originalbild(self, name):
        return pygame.image.load(str(pfad_zu_ressource("medien", "grafiken", name))).convert_alpha()


@pytest.fixture
def grafiken():
    pygame.init()
    pygame.display.set_mode((1280,720))
    try:
        yield _Grafiken()
    finally:
        _aktionsbilder.cache_clear()
        _pflanzenbild.cache_clear()
        _requisite.cache_clear()
        pygame.quit()


@pytest.mark.parametrize("typ,zeit", [(1,3.8),(5,2.1)])
def test_echte_aktualisierte_koerper_keyposes(grafiken,typ,zeit):
    assert grafiken._originalbild(AKTIONS_DATEI)
    erste = gefaehrten_aktionsbild(grafiken,typ,0.,True)
    zweite = gefaehrten_aktionsbild(grafiken,typ,zeit,True)
    assert erste is not None and zweite is not None
    assert erste is not zweite
    assert erste.get_size() == zweite.get_size()
    a,b = erste.get_bounding_rect(96), zweite.get_bounding_rect(96)
    assert abs(a.bottom-b.bottom)<=1
    assert not np.array_equal(pygame.surfarray.array3d(erste),pygame.surfarray.array3d(zweite))
    # Reduzierte Bewegung ist unabhängig von der gewählten Uhrzeit stabil.
    assert gefaehrten_aktionsbild(grafiken,typ,zeit,False) is erste
    assert gefaehrten_aktionsbild(grafiken,typ,500.,False) is erste


def test_topf_bleibt_unveraendert_auf_seinem_boden_waehrend_die_blaetter_wippen(grafiken):
    r = next(r for r,typ in HAVEN_HELDEN_TASTEN if typ==5)
    b = pygame.Surface((1280,720))
    basis = _pflanzenbild(_requisite(grafiken,5),(255,255,255),0)
    platz = kai_topf_rechteck(r,basis)
    bilder=[]
    for zeit,x,fuss in ((.5,r.centerx-10,r.bottom-18),(1.4,r.centerx+8,r.bottom-20),(2.1,r.centerx-8,r.bottom-22)):
        b.fill((25,45,75))
        gefaehrten_aktivitaet_zeichnen(grafiken,b,5,x,fuss,r,havenatmosphaere(zeit,False,"tag"),False)
        bilder.append(pygame.surfarray.array3d(b))
    # Keramik und Kontaktschatten bleiben selbst bei fremden Figuren-Koordinaten
    # standortfest; nur die obere Krone darf zeitlich bedingt variieren.
    fest = pygame.Rect(platz.x,platz.y+round(platz.h*.5),platz.w,platz.h//2+5)
    referenz=bilder[0][fest.x:fest.right,fest.y:fest.bottom]
    assert np.any(referenz != (25,45,75))
    for bild in bilder[1:]:
        assert np.array_equal(bild[fest.x:fest.right,fest.y:fest.bottom],referenz)
    assert any(not np.array_equal(bilder[0],bild) for bild in bilder[1:])


def test_yuki_hat_keine_zweite_schwebende_buchgrafik(grafiken):
    r = next(r for r,typ in HAVEN_HELDEN_TASTEN if typ==1)
    b=pygame.Surface((1280,720));b.fill((25,45,75))
    vorher=pygame.image.tobytes(b,"RGB")
    gefaehrten_aktivitaet_zeichnen(grafiken,b,1,r.centerx,r.bottom-18,r,havenatmosphaere(4.),False)
    assert pygame.image.tobytes(b,"RGB")==vorher
    assert gefaehrten_aktionsbild(grafiken,1,4.,True) is not None


def test_fehlender_atlas_fuehrt_weder_zu_absturz_noch_fliegendem_topf(grafiken,monkeypatch):
    original=grafiken._originalbild
    monkeypatch.setattr(grafiken,"_originalbild",lambda name: None if name==AKTIONS_DATEI else original(name))
    _aktionsbilder.cache_clear()
    assert gefaehrten_aktionsbild(grafiken,1,4.,True) is None
    assert gefaehrten_aktionsbild(grafiken,5,4.,True) is None
    r = next(r for r,typ in HAVEN_HELDEN_TASTEN if typ==5)
    b=pygame.Surface((1280,720));b.fill((25,45,75))
    vorher=pygame.image.tobytes(b,"RGB")
    gefaehrten_aktivitaet_zeichnen(grafiken,b,5,r.centerx,r.bottom-18,r,havenatmosphaere(4.),False)
    assert pygame.image.tobytes(b,"RGB")==vorher
