"""Regressionstests für Kampagne, Animationen, Übersetzungen und Bedienung."""
import os
import random
from pathlib import Path
from string import Formatter

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
from spiel.anwendung import Anwendung, MENUE_TASTEN, TUTORIAL_OK, SPRACHE_TASTE
from spiel.kombinationen import finde_treffer
from spiel.level import lade_kampagne
from spiel.ressourcen import pfad_zu_ressource
from spiel.spielzustand import Spielzustand
from spiel.spielfeld import Spielfeld
from spiel.sprache import Sprache

def kampagne():
    return lade_kampagne(pfad_zu_ressource("daten","level","level.json"))

def test_alle_zwanzig_level():
    level = kampagne()
    assert [l.nummer for l in level] == list(range(1,21))
    assert level[0].zuege == 40 and level[0].punkteziel == 300
    assert not level[0].hindernisse and level[0].tutorial
    for einzel in level:
        assert einzel.hindernisziel == len(einzel.hindernisse)
        feld = Spielfeld(random.Random(einzel.nummer), einzel.hindernisse)
        assert not finde_treffer(feld.figuren,feld.hindernisse)
        assert feld.hat_legalen_zug()

def test_sprachen_und_platzhalter():
    sprache = Sprache()
    assert sprache.sprache == "en"
    assert sprache.texte["de"].keys() == sprache.texte["en"].keys()
    for schluessel in sprache.texte["de"]:
        de, en = (sprache.texte[s][schluessel] for s in ("de","en"))
        assert {k for _,k,_,_ in Formatter().parse(de) if k} == {k for _,k,_,_ in Formatter().parse(en) if k}
    assert sprache.texte["de"]["menue.level"] == "Level auswählen"

def test_gueltiger_tausch_erzeugt_bewegungsfolge():
    zustand = Spielzustand(kampagne()[0],42)
    zug = zustand.feld.legale_zuege()[0]
    assert zustand.zug(*zug)
    assert zustand.zuege == 39 and zustand.punkte >= 30
    schritte = zustand.animationsschritte
    assert schritte[0].art == "tausch"
    assert schritte[1].art == "treffer" and schritte[1].treffer
    assert schritte[2].art == "fall"
    assert any(f.start != f.ziel for f in schritte[2].figuren)

def test_ungueltiger_tausch_wird_animiert_zurueckgesetzt():
    zustand = Spielzustand(kampagne()[0],17)
    legal = set(zustand.feld.legale_zuege())
    alle = [((z,s),(z,s+1)) for z in range(8) for s in range(7)]
    zug = next(zug for zug in alle if zug not in legal)
    vorher = zustand.feld.kopie_figuren()
    assert not zustand.zug(*zug)
    assert zustand.feld.figuren == vorher
    assert zustand.zuege == 40 and zustand.punkte == 0
    assert [schritt.art for schritt in zustand.animationsschritte] == ["tausch","tausch"]

def test_schnelle_zugpruefung_entspricht_vollstaendiger_pruefung():
    for seed in range(12):
        feld = Spielfeld(random.Random(seed))
        erwartet = set()
        for z in range(8):
            for s in range(8):
                for r,c in ((z+1,s),(z,s+1)):
                    if r>=8 or c>=8: continue
                    feld.figuren[z][s],feld.figuren[r][c]=feld.figuren[r][c],feld.figuren[z][s]
                    if finde_treffer(feld.figuren,feld.hindernisse): erwartet.add(((z,s),(r,c)))
                    feld.figuren[z][s],feld.figuren[r][c]=feld.figuren[r][c],feld.figuren[z][s]
        assert set(feld.legale_zuege()) == erwartet

def test_ui_und_animationen(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    app=Anwendung()
    try:
        assert app.screen == "profil" and app.sprache.sprache == "en"
        app._tastendruck(pygame.K_RETURN)
        assert app.screen == "profil" and app.name_fehler
        pygame.event.post(pygame.event.Event(pygame.TEXTINPUT, text="Daniel"))
        app._ereignisse_verarbeiten()
        app._rendern()
        app._tastendruck(pygame.K_RETURN)
        assert app.screen == "menue" and app.speicherung.daten["spielername"] == "Daniel"
        assert app.audio.musik_verfuegbar and pygame.mixer.music.get_busy()
        app.audio.spiele("combo3")
        assert pygame.mixer.Channel(1).get_busy() and pygame.mixer.music.get_busy()

        app._mausklick(SPRACHE_TASTE.center)
        assert app.sprache.sprache == "de"
        for code in ("de","en"):
            app._sprache_wechseln(code)
            for screen in ("menue","level","shop","bestenliste","einstellungen"):
                app.screen=screen
                app._rendern()
        app.screen="menue"
        app._mausklick(MENUE_TASTEN[0].center)
        assert app.screen == "spiel" and app.tutorial_sichtbar
        app._rendern()
        app._mausklick(TUTORIAL_OK.center)
        assert not app.tutorial_sichtbar
        zug=app.spiel.feld.legale_zuege()[0]
        app._spielzug(*zug)
        assert app.animationsschritte
        zuege=app.spiel.zuege
        app._spielzug(*app.spiel.feld.legale_zuege()[0])
        assert app.spiel.zuege == zuege
        app._tastendruck(pygame.K_ESCAPE)
        assert app.screen == "pause"
        zeit=app.animationszeit
        app.delta=.04
        app._update()
        assert app.animationszeit == zeit
        app._tastendruck(pygame.K_ESCAPE)
        for _ in range(200):
            app._update()
            if not app.animationsschritte: break
            app._rendern()
        assert not app.animationsschritte
        app._speichere_einstellung("reduzierte_bewegung",True)
        if app.screen == "spiel":
            app._spielzug(*app.spiel.feld.legale_zuege()[0])
            assert not app.animationsschritte
        if app.screen == "spiel":
            app._tastendruck(pygame.K_ESCAPE)
            app._pausen_aktion(4)
            assert app.abbruch_bestaetigen
            app._tastendruck(pygame.K_RETURN)
            assert app.screen == "menue" and app.aktiv and app.spiel is None
        # Alle Bilddateien sind wirklich ladbar, keine Platzhalter.
        for typ in range(7):
            assert app.darstellung._originalbild(f"figur_{typ}.jpg") is not None
        for name in ("kirschblueten","wald","unterwasser","himmel","kosmos","shop","hammer","zeitkristall","sternenwirbel"):
            assert app.darstellung._originalbild(f"{name}.jpg") is not None
    finally:
        pygame.quit()


def test_sieben_astralkraefte_formationen():
    from spiel.figur import Figur
    from spiel.kombinationen import finde_treffergruppen, spezialfaehigkeit_fuer
    formationen = {
        "linie_h": {(3,s) for s in range(1,5)},
        "linie_v": {(z,3) for z in range(1,5)},
        "diagonal": {(2,2),(2,3),(3,2),(3,3)},
        "aura": {(3,s) for s in range(1,6)},
        "explosion": {(2,2),(2,3),(2,4),(3,2),(4,2)},
        "kreuz": {(3,2),(3,3),(3,4),(2,3),(4,3)},
        "nova": {(3,s) for s in range(1,7)},
    }
    for spezial, zellen in formationen.items():
        figuren = [[Figur(0) if (z,s) in zellen else None for s in range(8)] for z in range(8)]
        gruppen = finde_treffergruppen(figuren)
        assert len(gruppen) == 1
        assert spezialfaehigkeit_fuer(gruppen[0]) == spezial


def test_vierer_tausch_erzeugt_echte_aktivierbare_spezialfigur():
    from spiel.figur import Figur
    from spiel.kombinationen import finde_treffergruppen, spezialfaehigkeit_fuer
    # Suche einen reproduzierbaren legalen Vierertausch im echten Spielfeld.
    gefunden = False
    for seed in range(50):
        zustand = Spielzustand(kampagne()[0],seed)
        for a,b in zustand.feld.legale_zuege():
            f=zustand.feld.figuren
            f[a[0]][a[1]],f[b[0]][b[1]]=f[b[0]][b[1]],f[a[0]][a[1]]
            special = any(spezialfaehigkeit_fuer(g) in ("linie_h","linie_v") for g in finde_treffergruppen(f,zustand.feld.hindernisse))
            f[a[0]][a[1]],f[b[0]][b[1]]=f[b[0]][b[1]],f[a[0]][a[1]]
            if special:
                assert zustand.zug(a,b)
                erster = zustand.animationsschritte[1]
                assert any(v in ("linie_h","linie_v") for v in erster.spezial_neu.values())
                assert not (set(erster.spezial_neu) & erster.treffer)
                gefunden = True
                break
        if gefunden:
            break
    assert gefunden
    # Horizontaler und vertikaler Strahl entfernen nach einem Nachbartausch eine ganze Reihe.
    for art in ("linie_h","linie_v"):
        zustand=Spielzustand(kampagne()[0],12)
        zustand.feld.figuren[3][3].spezial=art
        assert zustand.zug((3,3),(3,4))
        treffer=zustand.animationsschritte[1]
        assert treffer.spezial_aktiv[(3,4)] == art
        erwartung={(3,s) for s in range(8)} if art=="linie_h" else {(z,4) for z in range(8)}
        assert erwartung <= treffer.treffer
        assert treffer.punkte >= 80


def test_drei_sterne_tatsaechlich_erreichbar():
    level=kampagne()[0]
    zustand=Spielzustand(level,42)
    assert not zustand.abschliessen()
    zustand.punkte=level.sterne[0]
    zustand._pruefe_abschluss()
    assert zustand.ziel_erreicht and not zustand.beendet
    assert zustand.abschliessen() and zustand.gewonnen
    zustand=Spielzustand(level,43)
    zustand.punkte=level.sterne[2]
    zustand._pruefe_abschluss()
    assert zustand.beendet and zustand.gewonnen


def test_lokale_namen_und_alter_spielstand(tmp_path):
    import json
    from spiel.speicherung import Speicherung, standard_spielstand
    pfad=tmp_path/"spielstand.json"
    alt=standard_spielstand()
    del alt["spielername"],alt["rangliste"]
    alt["bestwerte"]={"1":800}
    pfad.write_text(json.dumps(alt))
    speichern=Speicherung(pfad)
    assert speichern.daten["bestwerte"] == {"1":800}
    assert speichern.daten["rangliste"] == []
    speichern.speichere_spielername("Daniel")
    speichern.level_abgeschlossen(1,405,3)
    speichern.speichere_spielername("Hana")
    speichern.level_abgeschlossen(1,450,3)
    speichern.speichere_spielername("daniel")
    speichern.level_abgeschlossen(1,460,3)
    neu=Speicherung(pfad)
    assert [r["name"] for r in neu.daten["rangliste"]] == ["daniel","Hana"]
    assert neu.daten["rangliste"][0]["punkte"]==460
    assert neu.daten["bestwerte"]["1"]==800


def test_bildschirmeffekte_alle_kraefte_und_pause(tmp_path, monkeypatch):
    from spiel.animationen import Animationsschritt, BewegteFigur
    from spiel.effekte import PALETTEN
    from spiel.darstellung import BREITE, HOEHE
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    app=Anwendung()
    try:
        app.name_eingabe="Daniel";app._profil_bestaetigen()
        app._starte_level(1);app.tutorial_sichtbar=False
        for art in PALETTEN:
            for erzeugt in (True,False):
                app.bildschirmeffekte.zuruecksetzen()
                schritt=Animationsschritt("treffer",.34,[BewegteFigur(2,None,(3,3),(3,3))],{(3,3)},
                    kaskade=2 if art=="kombo" else 1,spezial_neu={(3,3):art} if erzeugt and art!="kombo" else {},
                    spezial_aktiv={(3,3):art} if not erzeugt and art!="kombo" else {},punkte=80)
                app._treffer_feedback(schritt)
                eff=app.bildschirmeffekte
                assert eff.aktiv and eff.ereignis.art==art
                eff.update(.31)
                basis=pygame.Surface((BREITE,HOEHE));basis.fill((0,0,0))
                eff.zeichne(basis,app.darstellung,app.uebersetzung)
                # Auch Bereiche jenseits der Brettgrenzen verändern sich.
                assert any(basis.get_at((x,y))[:3] != (0,0,0) for x in range(1150,1230,20) for y in range(250,450,30))
                assert any(basis.get_at((x,y))[:3] != (0,0,0) for x in range(40,200,30) for y in range(500,670,30))
                vorher=eff.ereignis.zeit
                app.screen="pause";app.delta=.1;app._update()
                assert eff.ereignis.zeit==vorher
                app.screen="spiel"
                eff.update(2)
                assert not eff.aktiv
        app._speichere_einstellung("reduzierte_bewegung",True)
        app._treffer_feedback(schritt)
        assert not app.bildschirmeffekte.aktiv
    finally:
        pygame.quit()


def test_stimmenimport_und_abspielen(tmp_path, monkeypatch):
    import io, wave, zipfile
    from werkzeuge.stimmen_importieren import importiere, QUELLEN
    from spiel.audio import Audio
    import spiel.audio
    # Nur eine synthetische Testdatei, kein echtes Sprachsample.
    speicher=io.BytesIO()
    with wave.open(speicher,"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(22050)
        w.writeframes(b"\x00\x00"*11025)
    archiv=tmp_path/"test.zip"
    with zipfile.ZipFile(archiv,"w") as z:
        for i,namen in enumerate(QUELLEN.values()):
            z.writestr(f"Unterordner/{namen[0]}.wav",speicher.getvalue())
        z.writestr("../../nicht_auspacken.txt","test")
    ziel=tmp_path/"stimmen"
    ergebnis=importiere(archiv,ziel)
    assert set(ergebnis)==set(QUELLEN)
    assert len(list(ziel.iterdir()))==5
    assert importiere(archiv,ziel)==ergebnis
    assert not (tmp_path/"nicht_auspacken.txt").exists()
    def testpfad(*teile):
        if teile[:2]==("medien","stimmen"):
            return ziel/teile[2]
        return pfad_zu_ressource(*teile)
    monkeypatch.setattr(spiel.audio,"pfad_zu_ressource",testpfad)
    pygame.init()
    try:
        audio=Audio()
        assert set(audio.stimmen)==set(QUELLEN)
        audio.stimme("combo2",vorschau=True)
        assert pygame.mixer.Channel(2).get_busy()
        audio.setze_lautstaerken(.3,.5,False,False)
        assert not pygame.mixer.Channel(2).get_busy()
        audio.stimme("combo3")
        assert not pygame.mixer.Channel(2).get_busy()
    finally:
        pygame.quit()


def test_groesseres_fenster_und_englisch(monkeypatch):
    from spiel.speicherung import standard_spielstand
    from spiel.anwendung import STANDARD_FENSTER
    monkeypatch.setattr(pygame.display,"get_desktop_sizes",lambda:[(1920,1080)])
    assert Anwendung._standard_fenstergroesse()==STANDARD_FENSTER==(1536,864)
    monkeypatch.setattr(pygame.display,"get_desktop_sizes",lambda:[(1366,768)])
    breite,hoehe=Anwendung._standard_fenstergroesse()
    assert breite<1366 and hoehe<768 and abs(breite/hoehe-16/9)<.01
    assert standard_spielstand()["sprache"]=="en" and Sprache("invalid").sprache=="en"
