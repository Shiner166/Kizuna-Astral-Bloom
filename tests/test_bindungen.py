"""Unabhängige Regressionen für Begegnungen, Einwilligung und Persistenz."""
from copy import deepcopy
import json
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest
from spiel.anwendung import Anwendung
from spiel.bindungen import (GEFAEHRTEN, ROMANTIK_TYPEN, begegnung_level,
    begegnung_status, begegnung_verfuegbar, bindung_stufe, bindung_weg,
    kostuem_aktiv, kostuem_frei, standard_bindungen, validiere_bindungen)
from spiel.bindungsoberflaeche import (BINDUNG_HELDEN, BINDUNG_SZENE,
    BINDUNG_ANTWORT, BINDUNG_WEITER, BINDUNG_KOSTUEM, BINDUNG_VORSCHAU, BINDUNG_VORHERIGE)
from spiel.speicherung import Speicherung, standard_spielstand


def _ohne_bindungen(daten):
    return {k: v for k, v in daten.items() if k != "bindungen"}


def test_v101_migration_bewahrt_alle_alten_felder(tmp_path):
    pfad = tmp_path / "spielstand.json"
    alt = standard_spielstand()
    del alt["bindungen"]
    alt.update(spielername="Test", sprache="de", muenzen=321,
               freigeschaltet=8, avatar=5, abgeschlossen=list(range(1,8)),
               sterne={"1":3,"2":2}, bestwerte={"1":12345}, kostueme=[0,5],
               story_gesehen=["kapitel_1"], akademie_abgeschlossen=["erzeugen_nova"],
               boss_tutorial_gesehen=True)
    alt["figuren_xp"].update({"0":200, "5":800})
    alt["inventar"].update(hammer=2, zeitkristall=1)
    alt["stadt"]["ressourcen"].update(holz=222, kristall=33, essenz=66)
    alt["stadt"]["gebaeude"].update(rathaus=2, markt=1)
    alt["talente"]["5"].update(bindung=2, sigill=1)
    alt["einstellungen"]["reduzierte_bewegung"] = True
    pfad.write_text(json.dumps(alt), encoding="utf-8")
    speicher = Speicherung(pfad)
    assert speicher.warnung is None
    assert _ohne_bindungen(speicher.daten) == alt
    assert speicher.daten["bindungen"] == standard_bindungen()
    assert speicher.bindung_abschliessen(0,0,1)
    neu = Speicherung(pfad)
    assert _ohne_bindungen(neu.daten) == alt
    assert bindung_stufe(neu.daten,0) == 1
    assert neu.daten["bindungen"]["0"]["antworten"] == [1]


def test_beschaedigte_felder_einzeln_repariert_und_kanon_erhalten(tmp_path):
    pfad = tmp_path / "spielstand.json"
    alt = standard_spielstand()
    alt["muenzen"] = 123
    alt["freigeschaltet"] = 10
    alt["figuren_xp"]["1"] = 120
    alt["kostueme"] = [1]
    alt["bindungen"] = {
        "0":{"stufe":3,"antworten":[0,True,1],"weg":"romantik","kostuem":True},
        "1":{"stufe":3,"antworten":[1,1,1],"weg":"romantik","kostuem":True},
        "2":{"stufe":2,"antworten":[1,0,1],"weg":"romantik","kostuem":1},
        "3":{"stufe":False,"antworten":[0],"kostuem":True},
        "4":{"stufe":99,"antworten":[1,1,1]},
        "5":[],
        "6":{"stufe":3,"antworten":[0,0,1],"weg":"unbekannt","kostuem":False},
        "7":{"stufe":3,"antworten":[0,0,0]},
    }
    pfad.write_text(json.dumps(alt), encoding="utf-8")
    speicher = Speicherung(pfad)
    assert speicher.warnung is None and speicher.daten["muenzen"] == 123
    eintraege = speicher.daten["bindungen"]
    assert set(eintraege)=={str(i) for i in range(7)}
    assert eintraege["0"]=={"stufe":1,"antworten":[0],"weg":"freundschaft","kostuem":False}
    assert eintraege["1"]["weg"]=="freundschaft" and kostuem_aktiv(speicher.daten,1)
    assert speicher.daten["kostueme"]==[]  # Keine zwei aktiven Outfits.
    assert eintraege["2"]=={"stufe":2,"antworten":[1,0],"weg":"freundschaft","kostuem":False}
    for i in (3,4,5):
        assert eintraege[str(i)] == standard_bindungen()[str(i)]
    assert bindung_weg(speicher.daten,6)=="romantik"
    for ungueltig in (None, [], "kaputt", True):
        assert validiere_bindungen(ungueltig)==standard_bindungen()


@pytest.mark.parametrize("typ", range(7))
def test_alle_21_begegnungen_fortschritt_kampagne_und_wiederholung(tmp_path, typ):
    speicher = Speicherung(tmp_path / "spielstand.json")
    for index in range(3):
        level = begegnung_level(typ,index)
        speicher.daten["freigeschaltet"] = max(1,level-1)
        if level > 1:
            assert begegnung_status(speicher.daten,typ,index)=="gesperrt"
            assert not speicher.bindung_abschliessen(typ,index,1)
        speicher.daten["freigeschaltet"] = level
        vorher = deepcopy(speicher.daten)
        assert begegnung_status(speicher.daten,typ,index)=="bereit"
        assert begegnung_verfuegbar(speicher.daten,typ)
        if index < 2:
            assert not speicher.bindung_abschliessen(typ,index+1,1)
        for antwort in (True, -1, 2, "1", None):
            assert not speicher.bindung_abschliessen(typ,index,antwort)
        assert speicher.bindung_abschliessen(typ,index,1)
        assert _ohne_bindungen(speicher.daten)==_ohne_bindungen(vorher)
        assert bindung_stufe(speicher.daten,typ)==index+1
        assert kostuem_frei(speicher.daten,typ)==(index>=1)
        assert begegnung_status(speicher.daten,typ,index)=="abgeschlossen"
        fertig = deepcopy(speicher.daten)
        assert not speicher.bindung_abschliessen(typ,index,1)  # Doppelklick
        assert speicher.daten == fertig
        speicher = Speicherung(speicher.pfad)
        assert bindung_stufe(speicher.daten,typ)==index+1
    assert not begegnung_verfuegbar(speicher.daten,typ)
    assert bindung_weg(speicher.daten,typ)==("romantik" if typ in ROMANTIK_TYPEN else "freundschaft")
    if typ in ROMANTIK_TYPEN:
        assert speicher.bindung_abschliessen(typ,2,0)
        assert bindung_weg(speicher.daten,typ)=="freundschaft"
        assert speicher.bindung_abschliessen(typ,2,1)
        assert bindung_stufe(speicher.daten,typ)==3
    else:
        assert not speicher.bindung_abschliessen(typ,2,0)
        assert bindung_weg(speicher.daten,typ)=="freundschaft"
    assert all(bindung_stufe(speicher.daten,i)==0 for i in range(7) if i!=typ)


def test_kostueme_exklusiv_und_speicherfehler_rollt_zurueck(tmp_path,monkeypatch):
    speicher = Speicherung(tmp_path / "spielstand.json")
    speicher.daten["freigeschaltet"] = 20
    speicher.daten["figuren_xp"]["3"] = 100
    assert not speicher.bindung_kostuem_wechseln(3)
    assert speicher.kostuem_wechseln(3)
    assert 3 in speicher.daten["kostueme"]
    assert speicher.bindung_abschliessen(3,0,0)
    assert speicher.bindung_abschliessen(3,1,0)
    assert speicher.bindung_kostuem_wechseln(3)
    assert kostuem_aktiv(speicher.daten,3) and 3 not in speicher.daten["kostueme"]
    assert speicher.kostuem_wechseln(3)
    assert not kostuem_aktiv(speicher.daten,3) and 3 in speicher.daten["kostueme"]
    vorher = deepcopy(speicher.daten)
    disk = speicher.pfad.read_bytes()
    def kaputt(_daten):
        raise OSError("simulierter Schreibfehler")
    with monkeypatch.context() as m:
        m.setattr(speicher,"_schreibe",kaputt)
        for aktion in (lambda: speicher.bindung_abschliessen(3,2,1),
                       lambda: speicher.bindung_kostuem_wechseln(3)):
            with pytest.raises(OSError):
                aktion()
            assert speicher.daten==vorher
            assert speicher.pfad.read_bytes()==disk
    assert speicher.bindung_kostuem_wechseln(3)
    assert speicher.bindung_abschliessen(3,2,0)
    neu = Speicherung(speicher.pfad)
    assert kostuem_aktiv(neu.daten,3) and 3 not in neu.daten["kostueme"]
    assert bindung_weg(neu.daten,3)=="freundschaft"


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a=Anwendung()
    try:
        a.startbild_zeit=0.
        a.name_eingabe="Test"
        a._profil_bestaetigen()
        a.speicherung.daten["freigeschaltet"]=20
        yield a
    finally:
        pygame.quit()


def test_gui_alle_dialoge_beidsprachig_mit_bewusster_bestaetigung(app,monkeypatch):
    """Alle 21 Szenen mit 9 Leseseiten, beiden Antwortzweigen und Sprachen."""
    app.speicherung.daten["einstellungen"]["reduzierte_bewegung"]=True
    app._bindung_oeffnen(0)
    ui=app.bindungsoberflaeche
    rects=[]
    text=app.darstellung.text
    def protokoll(flaeche,inhalt,*args,**kwargs):
        r=text(flaeche,inhalt,*args,**kwargs)
        if flaeche is app.zeichenflaeche:
            rects.append((inhalt,r))
        return r
    monkeypatch.setattr(app.darstellung,"text",protokoll)
    def anzeigen():
        for sprache in ("en","de"):
            app.sprache.setze(sprache)
            rects.clear()
            app._rendern()
            for inhalt,r in rects:
                assert pygame.Rect(0,0,1280,720).contains(r),(inhalt,r,sprache,ui.typ,ui.szene,ui.abschnitt)
    # Ein Dialog mit gewählter Antwort darf ohne bestätigten Abschluss
    # weder den Fortschritt noch die Beziehungsart ändern.
    app._mausklick(BINDUNG_SZENE[0].center)
    while ui.abschnitt==0:
        app._mausklick(BINDUNG_WEITER.center)
    app._mausklick(BINDUNG_ANTWORT[1].center)
    app._tastendruck(pygame.K_ESCAPE)
    assert bindung_stufe(app.speicherung.daten,0)==0
    for typ,karte in enumerate(BINDUNG_HELDEN):
        app._mausklick(karte.center)
        assert ui.typ==typ
        for index in range(3):
            app._mausklick(BINDUNG_SZENE[index].center)
            assert ui.szene==index and ui.abschnitt==0
            assert ui.seiten_anzahl(0)==5 and ui.seiten_anzahl(1)==1 and ui.seiten_anzahl(2)==3
            while ui.abschnitt==0:
                anzeigen()
                app._mausklick(BINDUNG_WEITER.center)
            assert ui.abschnitt==1
            anzeigen()
            app._tastendruck(pygame.K_RETURN)
            assert ui.abschnitt==1  # Keine automatische Antwort.
            # Zweiten Zweig bis zur letzten Seite lesen, anschließend zurück
            # zur bewussten Entscheidung – vor Bestätigung keine Persistenz.
            app._mausklick(BINDUNG_ANTWORT[1].center)
            assert ui.abschnitt==2 and ui.antwort==1
            while ui.seite+1 < ui.seiten_anzahl():
                anzeigen()
                app._mausklick(BINDUNG_WEITER.center)
            anzeigen()
            assert bindung_stufe(app.speicherung.daten,typ)==index
            while ui.abschnitt==2:
                app._mausklick(BINDUNG_VORHERIGE.center)
            assert ui.abschnitt==1 and ui.antwort is None
            app._mausklick(BINDUNG_ANTWORT[0].center)
            assert ui.abschnitt==2 and ui.antwort==0
            while ui.szene is not None:
                anzeigen()
                assert bindung_stufe(app.speicherung.daten,typ)==index
                app._mausklick(BINDUNG_WEITER.center)
            assert bindung_stufe(app.speicherung.daten,typ)==index+1
        assert bindung_weg(app.speicherung.daten,typ)=="freundschaft"
        app._mausklick(BINDUNG_VORSCHAU.center)
        anzeigen()
        app._mausklick(BINDUNG_KOSTUEM.center)
        assert kostuem_aktiv(app.speicherung.daten,typ)
        anzeigen()
    assert all(bindung_stufe(app.speicherung.daten,i)==3 for i in range(7))


def test_erweiterte_erzaehlungen_vollstaendig_und_eindeutig():
    from spiel.bindungserzaehlung import ERZAEHLUNGEN
    assert len(ERZAEHLUNGEN)==7 and all(len(reihe)==3 for reihe in ERZAEHLUNGEN)
    alle_texte=set()
    for typ,reihe in enumerate(ERZAEHLUNGEN):
        for index,e in enumerate(reihe):
            assert len(e.vor)==8 and all(len(v)==2 for v in e.danach) and len(e.abschluss)==2
            assert {z.sprecher for z in e.vor}=={"figur","du","erzaehlung"}
            assert e.danach[0]!=e.danach[1]
            for z in e.vor+e.danach[0]+e.danach[1]+e.abschluss:
                assert z.ausdruck in (-1,0,1)
                assert all(isinstance(t,str) and len(t)>8 for t in z.text)
                assert z.text not in alle_texte
                alle_texte.add(z.text)
    assert len(alle_texte)==294


def test_album_erinnerung_gespeicherte_romantik_nur_lesbar(app):
    """Beide Antworttasten und Seitenwechsel ändern in der Galerie keinen Save."""
    speicher=app.speicherung
    for index in range(3):
        assert speicher.bindung_abschliessen(2,index,1)
    vorher=deepcopy(speicher.daten)
    datei=speicher.pfad.read_bytes()
    app._bindung_oeffnen(2,"album")
    ui=app.bindungsoberflaeche
    assert not ui.erinnerung_oeffnen(3) and not ui.erinnerung_oeffnen(True)
    assert ui.erinnerung_oeffnen(2) and ui.lesemodus and ui.antwort==1
    while ui.abschnitt==0:
        app._tastendruck(pygame.K_RETURN)
    app._mausklick(BINDUNG_ANTWORT[0].center)
    app._tastendruck(pygame.K_1)
    assert ui.abschnitt==1 and ui.antwort==1
    app._rendern()
    app._tastendruck(pygame.K_RETURN)
    assert ui.abschnitt==2
    app._tastendruck(pygame.K_LEFT)
    assert ui.abschnitt==1 and ui.antwort==1
    app._tastendruck(pygame.K_RETURN)
    while ui.szene is not None:
        app._tastendruck(pygame.K_RETURN)
    assert app.screen=="album" and speicher.daten==vorher and speicher.pfad.read_bytes()==datei
    app._bindung_oeffnen(2,"album")
    assert app.bindungsoberflaeche.erinnerung_oeffnen(2)
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen=="album" and speicher.daten==vorher
    app._bindung_oeffnen(5,"album")
    assert not app.bindungsoberflaeche.erinnerung_oeffnen(0)
    assert speicher.daten==vorher
