"""Gezielte Regressionen für die neue, mehrschichtige Astral-Haven-Bühne."""
from copy import deepcopy
from itertools import combinations
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
from spiel.haven_25d import (
    HavenKamera, ebenen_positionen, INSEL_BEREICH, insel_punkt,
    zeichne_tiefenbuehne, INSEL_DATEI, HIMMEL_DATEI, WOLKEN_DATEI,
)
from spiel.havenoberflaeche import (
    HAVEN_ANKER, HAVEN_GEBAEUDE_TASTEN, HAVEN_HELDEN_TASTEN, MENUE_TASTEN,
    HAVEN_PROFIL_TASTE, HAVEN_BEGEGNUNG_TASTE, HAVEN_SPRACHE_TASTE, _gebaeudebild,
)
from spiel.havenatmosphaere import havenatmosphaere
from spiel.anwendung import Anwendung


def test_sanfte_kamera_und_entgegengesetzte_tiefe():
    kamera=HavenKamera()
    ruhe=ebenen_positionen(0,0,0.,False)
    kamera.aktualisieren(0.,(640,360),True)
    # Der erste Zielwechsel springt nicht sofort an die Endposition.
    x,y=kamera.aktualisieren(.016,(1280,720),True)
    assert 0 < x < 5 and 0 < y < 5
    for i in range(1,151):
        x,y=kamera.aktualisieren(.016*(i+1),(1280,720),True)
    assert 24 < x <= 25 and 12 < y <= 13
    f=ebenen_positionen(x,y,0.,True)
    assert f[0][0]>ruhe[0][0] and f[2][0]<ruhe[2][0]
    assert f[1]==ruhe[1]==INSEL_BEREICH.topleft
    assert kamera.aktualisieren(20.,(100,100),False)==(0.,0.)
    assert ebenen_positionen(50,-30,20.,False)==ruhe


def test_buehnengeometrie_und_bedienung():
    assert INSEL_BEREICH.size==(960,540)
    assert INSEL_BEREICH.contains(pygame.Rect(250,180,780,350))
    assert insel_punkt(0,70)==INSEL_BEREICH.topleft
    assert insel_punkt(1280,720)==INSEL_BEREICH.bottomright
    klicks=(*MENUE_TASTEN,HAVEN_PROFIL_TASTE,HAVEN_SPRACHE_TASTE,
            HAVEN_BEGEGNUNG_TASTE,*HAVEN_GEBAEUDE_TASTEN,
            *(r for r,_ in HAVEN_HELDEN_TASTEN))
    assert not any(a.colliderect(b) for a,b in combinations(klicks,2))
    for punkt,rect in zip(HAVEN_ANKER,HAVEN_GEBAEUDE_TASTEN):
        assert INSEL_BEREICH.collidepoint(punkt) and rect.collidepoint(punkt)
        assert INSEL_BEREICH.contains(rect)


def test_tiefenbilder_reduziert_und_fehlende_medien(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a=Anwendung()
    try:
        a.startbild_zeit=0.
        a.name_eingabe="Tiefe"
        a._profil_bestaetigen()
        vorher=deepcopy(a.speicherung.daten)
        datei=a.speicherung.pfad.read_bytes()
        d=a.darstellung
        assert all(d._originalbild(name) is not None
                   for name in (HIMMEL_DATEI,INSEL_DATEI,WOLKEN_DATEI))
        # Die bestätigte Stadt ist vom Hintergrund klar getrennt.
        bild=d._originalbild(INSEL_DATEI)
        assert bild.get_at((bild.get_width()-1,0)).a<16
        b=a.zeichenflaeche
        for maus,t in (((20,20),0.),((1260,690),25.)):
            a.maus=maus
            assert zeichne_tiefenbuehne(a,havenatmosphaere(t,True))
            frame=pygame.image.tobytes(b,"RGB")
            if t==0.:
                referenz=frame
            else:
                assert frame==referenz
        original=d._bildgroesse
        monkeypatch.setattr(d,"_bildgroesse",lambda name,*args:
            None if name==WOLKEN_DATEI else original(name,*args))
        assert zeichne_tiefenbuehne(a,havenatmosphaere(30))
        monkeypatch.setattr(d,"_bildgroesse",lambda name,*args:
            None if name==INSEL_DATEI else original(name,*args))
        assert not zeichne_tiefenbuehne(a,havenatmosphaere(30))
        a._rendern()  # Sichere Ersatzdarstellung; die Klickflächen bleiben gültig.
        for i,klick in enumerate(HAVEN_GEBAEUDE_TASTEN):
            a._mausklick(klick.center)
            a._tastendruck(pygame.K_RETURN)
            assert a.screen=="stadt" and a.stadt_fokus==i
            a._tastendruck(pygame.K_ESCAPE)
            assert a.screen=="menue"
            a._tastendruck(pygame.K_RETURN)
        assert a.speicherung.daten==vorher and a.speicherung.pfad.read_bytes()==datei
        # Der komplette Gebäudesprite bleibt in seinem echten Klickfeld.
        for i,(anker,klick) in enumerate(zip(HAVEN_ANKER,HAVEN_GEBAEUDE_TASTEN)):
            for stufe in range(4):
                assert klick.contains(_gebaeudebild(d,i,stufe).get_rect(midbottom=anker))
    finally:
        pygame.quit()
