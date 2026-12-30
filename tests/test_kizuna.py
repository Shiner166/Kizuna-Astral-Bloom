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

def _erzaehlszene_schliessen(app):
    """Seit V9 steht vor neuen Kampagnenleveln eine klickbare Story-Szene."""
    if app.screen == "narrativ":
        app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "spiel"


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
        # Seit v10.1 nimmt der Namensdialog erst nach dem Titelbild Eingaben an.
        assert app.startbild_aktiv
        app._startbild_aktualisieren(2.0)
        assert not app.startbild_aktiv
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
        app.speicherung.einstieg_abschliessen()
        app._mausklick(MENUE_TASTEN[0].center)
        _erzaehlszene_schliessen(app)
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
        app.speicherung.einstieg_abschliessen()
        app._starte_level(1);_erzaehlszene_schliessen(app);app.tutorial_sichtbar=False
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


def test_v5_fortschritt_missionen_und_rahmen(tmp_path, monkeypatch):
    from spiel.speicherung import Speicherung
    import spiel.fortschritt as f
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr(f, "aktueller_tag", lambda:"2026-12-17")
    speichern=Speicherung()
    assert speichern.daten["figuren_xp"]=={str(i):0 for i in range(7)}
    speichern.avatar_waehlen(3)
    assert speichern.level_abgeschlossen(1,405,3,{3:100},2)==235
    assert speichern.daten["figuren_xp"]["3"]==100
    assert f.rahmen_stufe(100)==1 and f.spieler_xp(speichern.daten)>0
    assert len(f.tagesstand(speichern.daten)["belohnt"])==3
    assert speichern.level_abgeschlossen(1,405,3,{3:200},2)==20
    assert f.rahmen_stufe(speichern.daten["figuren_xp"]["3"])==2
    neu=Speicherung()
    assert neu.daten["avatar"]==3 and neu.daten["figuren_xp"]["3"]==300
    assert len(neu.daten["tagesmissionen"]["belohnt"])==3
    monkeypatch.setattr(f,"aktueller_tag",lambda:"2026-12-18")
    assert f.tagesstand(neu.daten)["siege"]==0
    assert neu.level_abgeschlossen(1,405,3,{},2)==155


def test_v5_waechter_bedingung_und_spezialschaden():
    from spiel.figur import Figur
    level=kampagne()
    assert [l.nummer for l in level if Spielzustand(l,l.nummer).hueter_max]==[4,8,12,16,20]
    zustand=Spielzustand(level[3],12)
    start=zustand.hueter_lp
    figur=zustand.feld.figuren[3][3]
    zustand.feld.figuren[3][3]=Figur(figur.typ,"linie_h")
    assert zustand.zug((3,3),(3,4))
    assert zustand.hueter_lp<start and zustand.kraefte_aktiviert>=1
    assert sum(zustand.figuren_treffer.values())>0
    if zustand.hueter_lp>0:
        zustand.punkte=max(zustand.punkte,zustand.level.sterne[2])
        assert not zustand.ziel_erreicht
        zustand.hueter_lp=0
        zustand._pruefe_abschluss()
        assert zustand.ziel_erreicht


def test_v5_soundtrack_weltwechsel_fallback(tmp_path,monkeypatch):
    import spiel.audio as modul
    from spiel.audio import Audio,WELTMUSIK,STARTWELT
    pygame.init()
    try:
        audio=Audio()
        for thema in WELTMUSIK:
            audio.setze_welt(thema)
            for _ in range(10):audio.update(.25)
            assert audio.musik_aktuell==thema and audio.musik_verfuegbar
            assert audio.musik_faktor==1 and pygame.mixer.music.get_busy()
            audio.setze_welt(thema)
            assert not audio._musik_wechselt
        def ersatz(*teile):
            if teile[-1]==WELTMUSIK["wald"][0]:return tmp_path/"fehlt.ogg"
            return pfad_zu_ressource(*teile)
        monkeypatch.setattr(modul,"pfad_zu_ressource",ersatz)
        audio.setze_welt("wald")
        for _ in range(10):audio.update(.25)
        assert audio.musik_aktuell==STARTWELT and audio.musik_verfuegbar
        audio.setze_lautstaerken(.5,.4,True)
        assert pygame.mixer.music.get_volume()==0
        audio.setze_lautstaerken(.5,.4,False)
        assert pygame.mixer.music.get_volume()>.45
    finally:
        pygame.quit()


def test_v5_weltoberflaechen_und_story(tmp_path,monkeypatch):
    from spiel.weltoberflaeche import SAMMEL_TASTEN,SAMMLUNG_AVATAR,ZURUECK,MUSIK_TASTE,MUSIK_ZEILEN,INTRO_OK
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    app=Anwendung()
    try:
        app.name_eingabe="Daniel";app._profil_bestaetigen()
        app._menue_aktion(2)
        assert app.screen=="sammlung"
        app._mausklick(SAMMEL_TASTEN[4].center)
        app._mausklick(SAMMLUNG_AVATAR.center)
        assert app.speicherung.daten["avatar"]==4
        app._rendern()
        app._mausklick(ZURUECK.center)
        app._menue_aktion(3)
        assert app.screen=="missionen";app._rendern()
        app._tastendruck(pygame.K_ESCAPE)
        app._menue_aktion(1)
        assert app.screen=="level"
        app._rendern()
        app._mausklick(MUSIK_TASTE.center)
        app._mausklick(MUSIK_ZEILEN[2].center)
        for _ in range(10):app.delta=.25;app._update()
        assert app.audio.musik_aktuell=="unterwasser"
        for code in ("de","en"):
            app._sprache_wechseln(code);app._rendern()
        app._mausklick(ZURUECK.center)
        assert app.screen=="level"
        app.speicherung.daten["freigeschaltet"]=20
        # V9 ersetzt die alte Kapitel-Einblendung durch echte Dialogszenen.
        # Die frühere Intro-Regression bleibt als Prüfung derselben sicheren
        # Zustandsgrenze im neuen Bildschirm bestehen.
        from spiel.narrativ import UEBERSPRINGEN
        app._starte_level(5)
        assert app.screen == "narrativ"
        assert app.narrativ.szene["level"] == 5
        assert not app.animation_laeuft
        app._rendern()
        app._mausklick(UEBERSPRINGEN.center)
        assert app.screen == "spiel" and not app.kapitel_intro
        app._starte_level(16)
        assert app.spiel.hueter_max>0
        assert app.screen == "narrativ"
        assert app.narrativ.szene["level"] == 16
        app._rendern()
        app._mausklick(UEBERSPRINGEN.center)
        assert app.screen == "spiel"
        app._tastendruck(pygame.K_ESCAPE)
        assert app.screen=="pause"
        for _ in range(10):app.delta=.25;app._update()
        assert app.audio.musik_aktuell=="boss" # v7: eigene Boss-Kampfmusik statt Himmelsmusik
    finally:
        pygame.quit()


def test_v5_wischzug(tmp_path,monkeypatch):
    from spiel.anwendung import BRETT_X,BRETT_Y,TILE
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    app=Anwendung()
    try:
        app.speicherung.einstieg_abschliessen()
        app._starte_level(1);_erzaehlszene_schliessen(app);app.tutorial_sichtbar=False
        erste,zweite=app.spiel.feld.legale_zuege()[0]
        def mitte(pos):
            return (BRETT_X+pos[1]*TILE+TILE//2,BRETT_Y+pos[0]*TILE+TILE//2)
        app._klicke_spielfeld(mitte(erste))
        app._wischzug(mitte(erste),mitte(zweite))
        assert app.spiel.zuege==39 and app.animationsschritte
    finally:
        pygame.quit()


def test_v6_neue_spielstaende_und_kompatibilitaet(tmp_path,monkeypatch):
    from spiel.speicherung import Speicherung,standard_spielstand
    import json
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    s=Speicherung()
    assert s.daten["muenzen"]==0 and standard_spielstand()["muenzen"]==0
    alt=standard_spielstand();alt["muenzen"]=234
    for k in ("kostueme","zusatzrekorde","festival_belohnt","atelier","endlos_bestenliste"):alt.pop(k)
    s.pfad.parent.mkdir(parents=True,exist_ok=True);s.pfad.write_text(json.dumps(alt))
    neu=Speicherung()
    assert neu.daten["muenzen"]==234 and not neu.daten["kostueme"]
    assert not neu.kostuem_wechseln(2)
    neu.level_abgeschlossen(1,405,3,{2:90},0)
    assert neu.kostuem_wechseln(2) and 2 in neu.daten["kostueme"]
    assert Speicherung().daten["kostueme"]==[2]
    assert neu.kostuem_wechseln(2) and not neu.daten["kostueme"]


def test_v6_endlos_und_separate_rekorde(tmp_path,monkeypatch):
    from spiel.spielmodi import zusatzlevel
    from spiel.speicherung import Speicherung
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    zustand=Spielzustand(zusatzlevel("endlos"),123)
    for _ in range(25):
        assert zustand.zug(*zustand.feld.legale_zuege()[0])
        assert not zustand.beendet and zustand.zuege==99
    assert zustand.punkte>0 and zustand.abschliessen() and zustand.gewonnen
    s=Speicherung()
    s.spielername_setzen("Daniel") if hasattr(s,"spielername_setzen") else s.transaktion(lambda d:d.update(spielername="Daniel"))
    assert s.zusatz_abschluss("endlos",zustand.punkte,True)==0
    s.zusatz_abschluss("endlos",1,True)
    neu=Speicherung()
    assert neu.daten["zusatzrekorde"]["endlos"]==zustand.punkte
    assert neu.daten["endlos_bestenliste"]==[{"name":"Daniel","punkte":zustand.punkte}]
    assert neu.daten["freigeschaltet"]==1 and neu.daten["muenzen"]==0


def test_v6_festivals_und_atelier(tmp_path,monkeypatch):
    from spiel.spielmodi import zusatzlevel,pruefe_atelier,SAISONEN
    from spiel.speicherung import Speicherung
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    for i,saison in enumerate(SAISONEN):
        l=zusatzlevel("festival",saison=i);s=Spielzustand(l,i)
        assert l.saison==saison and s.hueter_max==0 and s.feld.hat_legalen_zug()
        assert l.hindernisziel==len(l.hindernisse)>0
    save=Speicherung()
    assert save.zusatz_abschluss("festival.sakura",1000,True,"sakura")==75
    assert save.zusatz_abschluss("festival.sakura",1200,True,"sakura")==0
    assert save.daten["muenzen"]==75 and save.daten["freigeschaltet"]==1
    assert save.zusatz_abschluss("festival.winter",1500,False,"winter")==0
    cfg={"welt":3,"zuege":36,"ziel":1800,"kristalle":[[1,2,2],[5,4,1]]}
    save.atelier_speichern(cfg)
    assert Speicherung().daten["atelier"]==cfg
    custom=zusatzlevel("atelier",atelier=cfg)
    assert custom.zuege==36 and custom.punkteziel==1800 and custom.hindernisziel==2
    assert Spielzustand(custom,5).feld.hat_legalen_zug()
    assert pruefe_atelier({"welt":89,"kristalle":[[-1,0,1],[0,0,2],[0,0,2]]})["kristalle"]==[[0,0,2]]


def test_v6_alle_vier_teamkraefte():
    from spiel.spielmodi import TEAMS,teamfelder
    from spiel.figur import Figur
    for (typ_a,typ_b),name in TEAMS.items():
        s=Spielzustand(kampagne()[0],20)
        s.feld.figuren[3][3]=Figur(typ_a,"linie_h")
        s.feld.figuren[3][4]=Figur(typ_b,"linie_v")
        assert s.zug((3,3),(3,4))
        treffer=next(a for a in s.animationsschritte if a.art=="treffer")
        assert treffer.team==name and s.teams_aktiviert==1 and treffer.punkte>=100
        assert teamfelder(name,(3,3),(3,4)).issubset(treffer.treffer)


def test_v6_kristalle_verschwinden_und_werden_aufgefuellt():
    from spiel.spielmodi import zusatzlevel
    l=zusatzlevel("atelier",atelier={"kristalle":[[3,3,2]]})
    s=Spielzustand(l,24)
    assert s.feld.hindernisse[3][3]==2 and s.feld.figuren[3][3] is None
    s._aufloesen({(3,2)})
    if s.feld.hindernisse[3][3]:
        s._aufloesen({(3,2)})
    assert s.feld.hindernisse[3][3]==0 and s.feld.figuren[3][3] is not None
    assert s.entfernte_hindernisse==1
    assert all(f is not None for r in s.feld.figuren for f in r)


def test_v6_neue_bilder_stimmen_und_navigation(tmp_path,monkeypatch):
    from spiel.festivaloberflaeche import FEST_SPIELEN
    from spiel.atelieroberflaeche import MODUS_TASTEN,FEST_TASTEN,TEAM_TASTE,ATELIER_BRETT,ATELIER_SAVE,ATELIER_TEST,STORY_TASTE,STORY_OK,KOSTUEM_TASTE,ENDLOS_LISTE
    from spiel.weltoberflaeche import ZURUECK
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a=Anwendung()
    try:
        assert {"combo2","combo3","combo4","spezial","sieg"}.issubset(a.audio.standardstimmen)
        a.audio.stimme("combo3",vorschau=True)
        assert pygame.mixer.Channel(2).get_busy()
        for i in range(7):assert a.darstellung._originalbild(f"kostuem_{i}.jpg")
        for i in range(5):assert a.darstellung._originalbild(f"hueter_{i}.jpg")
        for s in ("sakura","sommer","herbst","winter"):assert a.darstellung._originalbild(f"festival_{s}.jpg")
        assert a.darstellung._originalbild("kristall.jpg")
        a.name_eingabe="Daniel";a._profil_bestaetigen()
        a._menue_aktion(7);assert a.screen=="modi"
        a._rendern()
        a._mausklick(ENDLOS_LISTE.center);assert a.screen=="endlosliste";a._rendern()
        a._mausklick(ZURUECK.center);a._mausklick(TEAM_TASTE.center);assert a.screen=="teams";a._rendern()
        a._mausklick(ZURUECK.center);a._mausklick(MODUS_TASTEN[2].center)
        assert a.screen=="atelier";a._mausklick(ATELIER_BRETT.center);a._rendern()
        a._mausklick(ATELIER_SAVE.center)
        a._mausklick(ATELIER_TEST.center);assert a.screen=="spiel" and a.spiel.level.modus=="atelier";a._rendern()
        a._tastendruck(pygame.K_ESCAPE);a._pausen_aktion(2)
        assert a.spiel.level.modus=="atelier"
        a._tastendruck(pygame.K_ESCAPE);a._pausen_aktion(3)
        assert a.screen=="atelier"
        a.screen="modi";a._mausklick(MODUS_TASTEN[1].center)
        assert a.screen=="festival";a._rendern();a._mausklick(FEST_TASTEN[3].center)
        assert a.screen=="festival_detail";a._rendern();a._mausklick(FEST_SPIELEN.center)
        assert a.spiel.level.saison=="winter";a._rendern()
        a.screen="modi";a._mausklick(MODUS_TASTEN[0].center);assert a.spiel.level.modus=="endlos"
        a._level_abschliessen();assert a.screen=="ergebnis";a._rendern()
        a._ergebnis_aktion(0);assert a.spiel.level.modus=="endlos"
        a.screen="sammlung";a._mausklick(STORY_TASTE.center);assert a.screen=="story";a._rendern()
        a._mausklick(STORY_OK.center);assert a.screen=="sammlung"
        for code in ("de","en"):
            a._sprache_wechseln(code)
            for s in ("modi","festival","atelier","teams","endlosliste","story","sammlung","soundtrack"):
                a.screen=s;a._rendern()
    finally:pygame.quit()


def test_v6_waechter_schild_und_spezialschaden():
    from spiel.spielmodi import HUETER_TYPEN,HUETER_KRAEFTE
    from spiel.figur import Figur
    for i,nummer in enumerate((4,8,12,16,20)):
        s=Spielzustand(kampagne()[nummer-1],nummer)
        assert s.hueter_typ==HUETER_TYPEN[i] and s.hueter_kraft==HUETER_KRAEFTE[i]
        s.hueter_schild=True
        pos=next((z,c) for z in range(8) for c in range(8) if not s.feld.hindernisse[z][c])
        z,c=pos;s.feld.figuren[z][c]=Figur(s.hueter_typ)
        lp=s.hueter_lp;s._aufloesen({pos})
        assert s.hueter_lp<lp and not s.hueter_schild
        assert any(a.hueter_schaden>0 for a in s.animationsschritte)

def test_v7_boss_angriff_abwehr_raserei():
    for nummer in (4,8,12,16,20):
        s=Spielzustand(kampagne()[nummer-1],123)
        assert s.bindung_lp==100
        assert s.hueter_angriff_zaehler in (3,4)
        s.hueter_angriff_zaehler=1
        normal=s.hueter_angriffsschaden
        s._boss_gegenschlag(False)
        assert s.bindung_lp==100-normal
        assert s.hueter_schild
        assert s.animationsschritte[-1].art=="bossangriff"
        assert s.animationsschritte[-1].boss_schaden==normal
        s.hueter_lp=s.hueter_max//2
        assert s.hueter_phase==2 and s.hueter_angriffsschaden>normal
        s.hueter_angriff_zaehler=1
        s._boss_gegenschlag(True)
        assert s.bindung_lp==100-normal and not s.hueter_schild
        assert s.hueter_blockiert==1 and s.animationsschritte[-1].boss_abwehr
        assert s.hueter_angriff_zaehler in (2,3)
        s.bindung_lp=1;s.hueter_angriff_zaehler=1
        s._boss_gegenschlag(False)
        assert s.bindung_lp==0 and s.beendet and not s.gewonnen
        assert not s.ziele_erreicht()

def test_v7_ungueltiger_zug_kein_bossangriff():
    s=Spielzustand(kampagne()[3],17)
    legal=set(s.feld.legale_zuege());alle=[((z,c),(z,c+1)) for z in range(8) for c in range(7)]
    zug=next(zug for zug in alle if zug not in legal)
    s.hueter_angriff_zaehler=1
    assert not s.zug(*zug)
    assert s.hueter_angriff_zaehler==1 and s.bindung_lp==100
    assert not any(a.art=="bossangriff" for a in s.animationsschritte)

def test_v7_echter_gueltiger_zug_loest_angriff_aus():
    s=Spielzustand(kampagne()[19],17)
    s.hueter_angriff_zaehler=1
    schwach=s.figuren_treffer[s.hueter_typ];aktiv=s.kraefte_aktiviert
    assert s.zug(*s.feld.legale_zuege()[0])
    angriff=s.animationsschritte[-1]
    assert angriff.art=="bossangriff"
    assert angriff.boss_abwehr==(s.figuren_treffer[s.hueter_typ]>schwach or s.kraefte_aktiviert>aktiv or any(x.spezial_neu for x in s.animationsschritte))
    assert s.bindung_lp==100-angriff.boss_schaden
    assert s.feld.hat_legalen_zug()

def test_v7_neues_menue_karte_arena_alle_bosse(tmp_path,monkeypatch):
    from spiel.anwendung import TILE
    from spiel.weltoberflaeche import LEVEL_TASTEN,INTRO_OK
    from spiel.atlasoberflaeche import ATLAS_SPIEL
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a=Anwendung()
    try:
        assert all(a.darstellung._originalbild(x) for x in ["hauptmenue.jpg","weltenkarte.jpg"]+[f"boss_{i}.jpg" for i in range(5)])
        a.name_eingabe="Daniel";a._profil_bestaetigen()
        for code in ("en","de"):
            a._sprache_wechseln(code);a.screen="menue";a._rendern()
            a._mausklick(MENUE_TASTEN[1].center);assert a.screen=="level";a._rendern()
            a.speicherung.daten["freigeschaltet"]=20
            for i in (3,7,11,15,19):
                a.screen="level";a._mausklick(LEVEL_TASTEN[i].center)
                assert a.screen=="level" and a.level_fokus==i
                a._mausklick(ATLAS_SPIEL.center)
                assert a.bossarena and a.spiel.level.nummer==i+1
                a._rendern()
                _erzaehlszene_schliessen(a)
                if a.kapitel_intro:a._mausklick(INTRO_OK.center)
                if a.boss_tutorial_sichtbar:a._tastendruck(pygame.K_ESCAPE)
                a._rendern()
                pos1,pos2=a.spiel.feld.legale_zuege()[0]
                def mitte(pos):return (a.brett_x+pos[1]*TILE+TILE//2,a.brett_y+pos[0]*TILE+TILE//2)
                a._mausklick(mitte(pos1));a._mausklick(mitte(pos2))
                assert a.spiel.anzahl_zuege==1
                a._rendern()
                a.animationsschritte.clear()
                a.spiel.hueter_lp=max(1,a.spiel.hueter_max//2);a.spiel.hueter_angriff_zaehler=1
                a.spiel._boss_gegenschlag(False);a._boss_feedback(a.spiel.animationsschritte[-1]);a.boss_info_zeit=.6
                a._rendern()
    finally:pygame.quit()

def test_v7_kampfbonus_und_angriffswarnung():
    s=Spielzustand(kampagne()[19],42)
    s.hueter_angriff_zaehler=1
    vorher=s.hueter_angriffsschaden
    s.hueter_lp=s.hueter_max//2
    assert s.hueter_angriffsschaden>vorher
    s._boss_gegenschlag(False,vorher)
    assert s.bindung_lp==100-vorher
    s.hueter_angriff_zaehler=1
    vorher=s.punkte
    s._boss_gegenschlag(True)
    assert s.punkte-vorher==25+s.level.nummer*5
    assert s.animationsschritte[-1].punkte==25+s.level.nummer*5
