"""Integration der Festetappen mit Sieg, Musik und direkter Kostümwahl."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")

import pygame
from spiel.anwendung import Anwendung
from spiel.festivaloberflaeche import FEST_TASTEN,FEST_SPIELEN,FEST_GARDEROBE
from spiel.spielmodi import SAISONEN,festival_kostuem,festival_fortschritt,FESTIVAL_PRAEMIEN
from spiel.weltoberflaeche import MUSIK_WELTEN,MUSIK_ZEILEN
from spiel.bindungen import kostuem_verfuegbar

def test_festival_flow_sieg_weiter_freischaltung_und_musik(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a=Anwendung()
    try:
        a.startbild_zeit=0.
        a.screen="modi"
        a._modus_aktion(1)
        for i,saison in enumerate(SAISONEN):
            a._mausklick(FEST_TASTEN[i].center)
            assert a.screen=="festival_detail"
            a.delta=.05
            a._update()
            assert a.audio.musik_wunsch=="festival_"+saison or a.audio.musik_aktuell=="festival_"+saison
            a._mausklick(FEST_SPIELEN.center)
            for stufe in range(1,4):
                assert a.spiel.level.festival_stufe==stufe and a.screen=="spiel"
                assert a.spiel.level.saison==saison
                # Nur die Ergebnis-Integration prüfen. Die echten Levelregeln
                # und Siege werden in den Modelltests separat ausgewertet.
                a.spiel.punkte=a.spiel.level.sterne[-1]+100
                a.spiel.beendet=a.spiel.gewonnen=True
                a._verarbeite_abschluss()
                assert a.screen=="ergebnis"
                assert a.abschluss_belohnung==FESTIVAL_PRAEMIEN[stufe-1]
                assert festival_fortschritt(a.speicherung.daten,saison)==stufe
                if stufe<3:
                    a._ergebnis_aktion(0)
                else:
                    typ,_=festival_kostuem(saison)
                    assert kostuem_verfuegbar(a.speicherung.daten,typ,"festival_"+saison)
                    a._ergebnis_aktion(1)
                    assert a.screen=="festival_detail" and a.fest_stufe==3
                    a._mausklick(FEST_GARDEROBE.center)
                    assert a.screen=="garderobe"
                    a._tastendruck(pygame.K_ESCAPE)
                    assert a.screen=="festival_detail"
            a._tastendruck(pygame.K_ESCAPE)
            assert a.screen=="festival"
        assert a.speicherung.daten["muenzen"]==sum(FESTIVAL_PRAEMIEN)*4
        a.screen="soundtrack"
        assert len(MUSIK_WELTEN)==len(MUSIK_ZEILEN)==13
        for saison in SAISONEN:
            i=MUSIK_WELTEN.index("festival_"+saison)
            a._mausklick(MUSIK_ZEILEN[i].center)
            assert a.musik_vorschau==i
            a._rendern()
    finally:pygame.quit()
