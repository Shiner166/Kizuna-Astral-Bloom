"""Dauerhafte Festepisoden: Etappen, Migration, Kostüme und zweisprachige Navigation."""
from copy import deepcopy
import os
import json
from itertools import combinations
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame
import pytest
from spiel.anwendung import Anwendung
from spiel.bindungen import (aktives_kostuem, kostuem_varianten, kostuem_verfuegbar,
    kostuem_bilddatei)
from spiel.festivaloberflaeche import (festival_oeffnen, FEST_TASTEN, FEST_STUFEN_TASTEN,
    FEST_SPIELEN, FEST_GARDEROBE, FEST_GESCHICHTEN, FEST_SPRACHE)
from spiel.heldenoberflaeche import (GARDEROBE_SAISON, GARDEROBE_SAISON_ANLEGEN, GARDEROBE_ZURUECK)
from spiel.spielmodi import (SAISONEN, FESTIVAL_PRAEMIEN, festival_kostuem, festival_fortschritt,
    festival_freigeschaltet, festival_rekord_schluessel, zusatzlevel, rekord_schluessel)
from spiel.spielzustand import Spielzustand
from spiel.speicherung import Speicherung, standard_spielstand
from spiel.weltoberflaeche import ZURUECK


def _abschluss(s, saison, stufe, punkte=2000, gewonnen=True):
    return s.zusatz_abschluss(festival_rekord_schluessel(saison,stufe),punkte,gewonnen,saison)


def test_alle_12_festivaletappen_separate_zielwerte_und_spielfelder():
    schluessel=set()
    for i, saison in enumerate(SAISONEN):
        layouts=set()
        for n in range(1,4):
            level=zusatzlevel("festival",saison=i,stufe=n)
            assert level.saison==saison and level.festival_stufe==n and level.modus=="festival"
            assert level.hindernisziel==len(level.hindernisse)<=12
            layout=tuple((h["zeile"],h["spalte"],h["schichten"]) for h in level.hindernisse)
            assert len(layout)==len(set((z,s) for z,s,_ in layout))
            layouts.add(layout)
            schluessel.add(rekord_schluessel(level))
            if n==1:
                assert rekord_schluessel(level)=="festival."+saison
                assert level.punkteziel==900+i*250 and level.zuege==32-i*2
                assert not level.sammelziele
            else:
                assert level.sammelziele[festival_kostuem(saison)[0]]>0
            for seed in range(3):
                zustand=Spielzustand(level,seed)
                assert zustand.hueter_max==0 and zustand.feld.hat_legalen_zug()
                assert all(f is not None or zustand.feld.hindernisse[z][s]>0
                           for z,zeile in enumerate(zustand.feld.figuren) for s,f in enumerate(zeile))
        assert len(layouts)==3
    assert len(schluessel)==12
    with pytest.raises(ValueError):
        zusatzlevel("festival",stufe=4)


def test_etappen_sperren_einmalpraemien_rekorde_und_kosmetik(tmp_path):
    s=Speicherung(tmp_path/"save.json")
    for saison in SAISONEN:
        typ,name=festival_kostuem(saison)
        variante="festival_"+saison
        assert variante in kostuem_varianten(typ)
        assert not kostuem_verfuegbar(s.daten,typ,variante)
        assert not s.kostuem_waehlen(typ,variante)
        assert not festival_freigeschaltet(s.daten,saison,2)
        vorher=deepcopy(s.daten)
        assert _abschluss(s,saison,3)==0 and s.daten==vorher
        assert _abschluss(s,saison,1,1000,False)==0
        assert festival_fortschritt(s.daten,saison)==0
        for n, praemie in enumerate(FESTIVAL_PRAEMIEN,1):
            assert festival_freigeschaltet(s.daten,saison,n)
            assert _abschluss(s,saison,n,2000)==praemie
            assert festival_fortschritt(s.daten,saison)==n
            assert _abschluss(s,saison,n,3000)==0
            assert _abschluss(s,saison,n,2000)==0
            assert s.daten["zusatzrekorde"][festival_rekord_schluessel(saison,n)]==3000
        assert kostuem_verfuegbar(s.daten,typ,variante)
        assert aktives_kostuem(s.daten,typ)=="standard"  # niemals automatisch anlegen
        assert not kostuem_verfuegbar(s.daten,(typ+1)%7,variante)
        assert s.kostuem_waehlen(typ,variante)
        assert aktives_kostuem(Speicherung(s.pfad).daten,typ)==variante
        s.daten["freigeschaltet"]=20
        s.daten["figuren_xp"][str(typ)]=100
        assert s.bindung_abschliessen(typ,0,0)
        assert s.bindung_abschliessen(typ,1,0)
        for outfit in ("fest","bindung",variante,"standard",variante):
            assert s.kostuem_waehlen(typ,outfit)
            assert aktives_kostuem(s.daten,typ)==outfit
            assert (typ in s.daten["kostueme"])==(outfit=="fest")
            assert s.daten["bindungen"][str(typ)]["kostuem"]==(outfit=="bindung")
    assert s.daten["muenzen"]==len(SAISONEN)*sum(FESTIVAL_PRAEMIEN)
    assert s.daten["abgeschlossen"]==[] and not s.daten["sterne"]


def test_legacy_marker_und_beschaedigte_neue_eintraege(tmp_path):
    alt=standard_spielstand(); alt.pop("festival_kostueme")
    alt["festival_belohnt"]=["sakura","sommer.3","winter","winter.2","winter.3","winter.99"]
    alt["zusatzrekorde"]={"festival.sakura":1234,"festival.winter.3":2345,"festival.winter.4":99}
    alt["muenzen"]=75
    pfad=tmp_path/"save.json";pfad.write_text(json.dumps(alt),encoding="utf8")
    s=Speicherung(pfad)
    assert festival_fortschritt(s.daten,"sakura")==1
    assert festival_fortschritt(s.daten,"sommer")==0
    assert festival_fortschritt(s.daten,"winter")==3
    assert s.daten["zusatzrekorde"]=={"festival.sakura":1234,"festival.winter.3":2345}
    assert _abschluss(s,"sakura",1,2000)==0 and s.daten["muenzen"]==75
    assert _abschluss(s,"sakura",2)==100
    assert not kostuem_verfuegbar(s.daten,2,"festival_sakura")
    s.daten["festival_kostueme"]={"2":"festival_sakura","6":"festival_winter","1":"festival_winter","3":None}
    sauber=s._validiere(s.daten)
    assert sauber["festival_kostueme"]=={"6":"festival_winter"}
    assert aktives_kostuem(sauber,6)=="festival_winter"


def test_festival_detail_und_garderobe_maus_tastatur_rendern(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a=Anwendung()
    try:
        a._startbild_aktualisieren(2.0)
        a.name_eingabe="Daniel";a._profil_bestaetigen()
        a.screen="modi"; festival_oeffnen(a)
        assert a.screen=="festival"
        for rects in ((*FEST_TASTEN,ZURUECK,FEST_SPRACHE),(*FEST_STUFEN_TASTEN,FEST_SPIELEN,ZURUECK,FEST_GARDEROBE,FEST_SPRACHE)):
            assert all(pygame.Rect(0,0,1280,720).contains(r) for r in rects)
            assert not any(r.colliderect(q) for r,q in combinations(rects,2))
        for i,saison in enumerate(SAISONEN):
            a._mausklick(FEST_TASTEN[i].center)
            assert a.screen=="festival_detail" and a.fest_fokus==i and a.fest_stufe==1
            for sprache in ("en","de"):
                a._sprache_wechseln(sprache);a._rendern()
                a._mausklick(FEST_STUFEN_TASTEN[2].center)
                a._mausklick(FEST_SPIELEN.center)
                assert a.screen=="festival_detail"  # Finale bleibt gesperrt.
                a._rendern()
            a._tastendruck(pygame.K_1);a._tastendruck(pygame.K_RETURN)
            assert a.spiel.level.festival_stufe==1 and a.spiel.level.saison==saison
            assert a.screen=="spiel"
            a._tastendruck(pygame.K_ESCAPE);a._pausen_aktion(3)
            assert a.screen=="festival_detail" and a.fest_stufe==1
            for n in (1,2,3):
                assert _abschluss(a.speicherung,saison,n)==FESTIVAL_PRAEMIEN[n-1]
                a._mausklick(FEST_STUFEN_TASTEN[n-1].center);a._rendern()
            a._mausklick(FEST_GARDEROBE.center)
            assert a.screen=="garderobe" and a.garderobe_fokus==3
            typ,_=festival_kostuem(saison)
            datei=kostuem_bilddatei(typ,"festival_"+saison)
            assert a.darstellung._originalbild(datei) is not None
            a._mausklick(GARDEROBE_SAISON_ANLEGEN.center)
            assert aktives_kostuem(a.speicherung.daten,typ)=="festival_"+saison
            assert a.darstellung.portraet_datei(typ)==datei
            assert a.darstellung.portraet_datei(typ,standardkleidung=True)==f"figur_{typ}.jpg"
            a._rendern()
            a._mausklick(GARDEROBE_SAISON.center);assert a.garderobe_fokus==0
            a._rendern();a._mausklick(GARDEROBE_SAISON.center)
            assert a.garderobe_fokus==3
            a._mausklick(GARDEROBE_ZURUECK.center);assert a.screen=="festival_detail"
            a._tastendruck(pygame.K_ESCAPE);assert a.screen=="festival"
        a._tastendruck(pygame.K_ESCAPE);assert a.screen=="modi"
        assert all(len(szenen)==3 and all(len(episode)==3 for episode in szenen) for szenen in FEST_GESCHICHTEN)
    finally:pygame.quit()
