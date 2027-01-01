"""Integrationstests für den Haven, den Weltatlas und die Heldenübersicht.

Die Prüfungen benutzen die echten Bildschirm-Klickzonen und Pygame-Zeichnung;
keine Spielregeln oder Speichermodelle werden für die neuen Screens ersetzt.
"""
from copy import deepcopy
from itertools import combinations
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from spiel.anwendung import Anwendung
from spiel.speicherung import Speicherung


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Anwendung()
    try:
        assert a.screen == "profil"
        a.name_eingabe = "Daniel"
        a._tastendruck(pygame.K_RETURN)
        assert a.screen == "menue"
        a.speicherung.einstieg_abschliessen()
        yield a
    finally:
        pygame.quit()


def _klick(a, rect):
    a._mausklick(rect.center)


def _sichtbare_frame(a):
    a._rendern()
    assert a.zeichenflaeche.get_size() == (1280,720)


def _rechtecke_getrennt(*rechtecke):
    logical = pygame.Rect(0,0,1280,720)
    for r in rechtecke:
        assert logical.contains(r) and r.width > 0 and r.height > 0, r
    for a,b in combinations(rechtecke,2):
        assert not a.colliderect(b), (a,b,a.clip(b))


def test_haven_alle_menueaktionen_und_keine_stummen_tasten(app):
    from spiel.havenoberflaeche import MENUE_TASTEN
    from spiel.weltoberflaeche import MENUE_TASTEN as KOMPAT_TASTEN
    assert tuple(MENUE_TASTEN) == tuple(KOMPAT_TASTEN)
    assert len(MENUE_TASTEN) == 15
    erwartungen = {
        0:"narrativ", 1:"level", 2:"sammlung", 3:"missionen",
        4:"shop", 5:"bestenliste", 6:"einstellungen", 7:"modi",
        8:"menue", 9:"stadt", 10:"akademie", 11:"storyarchiv",
        12:"expeditionen", 13:"album", 14:"rundgang",
    }
    # Jeder Menüpunkt muss über den sichtbaren Button sein bisheriges Ziel
    # erreichen. Auch echte Rücknavigation und Abbruchdialog verwenden.
    for index in range(1,15):
        assert app.screen == "menue"
        _klick(app, MENUE_TASTEN[index])
        assert app.screen == erwartungen[index], index
        if index == 8:
            assert app.abbruch_bestaetigen and app.abbruch_ziel == "beenden"
        _sichtbare_frame(app)
        app._tastendruck(pygame.K_ESCAPE)
        assert app.screen == "menue" and not app.abbruch_bestaetigen, index
    # Keyboard-Fokus auf jeden Menüpunkt erreichbar.
    fokus = set()
    for _ in range(15):
        fokus.add(app.fokus)
        app._tastendruck(pygame.K_DOWN)
    assert fokus == set(range(15))
    app.fokus = 10
    app._tastendruck(pygame.K_RETURN)
    assert app.screen == "akademie"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "menue"
    _klick(app,MENUE_TASTEN[0])
    assert app.screen == erwartungen[0]
    assert app.spiel.level.nummer == 1
    assert app.narrativ.szene["level"] == 1


def test_haven_gebaeude_oeffnen_genau_den_zugeordneten_bauplatz(app):
    from spiel.havenoberflaeche import HAVEN_GEBAEUDE_TASTEN
    from spiel.ausbau import GEBAEUDE
    assert len(HAVEN_GEBAEUDE_TASTEN) == len(GEBAEUDE) == 6
    vorher = deepcopy(app.speicherung.daten)
    for i, rechteck in enumerate(HAVEN_GEBAEUDE_TASTEN):
        assert app.screen == "menue"
        _klick(app,rechteck)
        assert app.screen == "menue" and app._haven_fahrt.index == i
        app._tastendruck(pygame.K_RETURN)  # Kamerafahrt gezielt überspringen
        assert app.screen == "stadt", GEBAEUDE[i]
        assert app.stadt_fokus == i, GEBAEUDE[i]
        _sichtbare_frame(app)
        app._tastendruck(pygame.K_ESCAPE)
        assert app.screen == "menue"
        app._tastendruck(pygame.K_RETURN)  # Rückfahrt beenden
    from spiel.havenoberflaeche import HAVEN_HELDEN_TASTEN
    assert {typ for _,typ in HAVEN_HELDEN_TASTEN} == set(range(7))
    for rechteck,typ in HAVEN_HELDEN_TASTEN:
        _klick(app,rechteck)
        assert app.screen == "menue" and app.haven_interaktion.typ == typ
        _sichtbare_frame(app)
        app._tastendruck(pygame.K_RETURN)  # Profil aus dem Stadtgespräch
        assert app.screen == "sammlung" and app.sammlung_fokus == typ
        _sichtbare_frame(app)
        app._tastendruck(pygame.K_ESCAPE)
        assert app.screen == "menue"
    # Normale Navigation verbraucht nichts und baut nichts automatisch.
    assert app.speicherung.daten == vorher


def test_haven_profil_und_sprachen_bleiben_echt_und_persistent(app):
    from spiel.havenoberflaeche import HAVEN_PROFIL_TASTE
    from spiel.anwendung import SPRACHE_TASTE, PROFIL_OK
    assert app.sprache.sprache == "en"
    _klick(app, SPRACHE_TASTE)
    assert app.sprache.sprache == "de"
    assert Speicherung(app.speicherung.pfad).daten["sprache"] == "de"
    _klick(app, HAVEN_PROFIL_TASTE)
    assert app.screen == "profil" and app.name_eingabe == "Daniel"
    app.name_eingabe = ""
    _klick(app, PROFIL_OK)
    assert app.screen == "profil" and app.name_fehler
    app.name_eingabe = "Ren Fan"
    _klick(app, PROFIL_OK)
    assert app.screen == "menue"
    assert Speicherung(app.speicherung.pfad).daten["spielername"] == "Ren Fan"
    # Ein neuer Name startet unabhängig in Englisch. Der Sprachwechsel
    # wird nur auf seinem Profil gespeichert, nicht auf Daniel.
    assert app.sprache.sprache == "en"
    app._tastendruck(pygame.K_TAB)
    assert app.sprache.sprache == "de"
    assert Speicherung(app.speicherung.pfad).daten["sprache"] == "de"
    _klick(app, HAVEN_PROFIL_TASTE)
    app.name_eingabe = "Daniel"
    _klick(app, PROFIL_OK)
    assert app.sprache.sprache == "de"


def test_atlas_auswaehlen_ist_keine_partie_und_sperre_bleibt_gueltig(app):
    from spiel.havenoberflaeche import MENUE_TASTEN
    from spiel.atlasoberflaeche import LEVEL_TASTEN, ATLAS_SPIEL, ATLAS_SHOP, ATLAS_ZURUECK, MUSIK_TASTE
    from spiel.weltoberflaeche import LEVEL_TASTEN as KOMPAT_LEVEL
    assert tuple(KOMPAT_LEVEL) == tuple(LEVEL_TASTEN)
    _klick(app,MENUE_TASTEN[1])
    assert app.screen == "level" and app.level_fokus == 0
    vorher = deepcopy(app.speicherung.daten)
    for i in range(20):
        _klick(app,LEVEL_TASTEN[i])
        assert app.screen == "level" and app.level_fokus == i
        assert app.spiel is None
    _klick(app,ATLAS_SPIEL)
    assert app.screen == "level" and app.spiel is None
    assert app.speicherung.daten == vorher
    _klick(app,MUSIK_TASTE)
    assert app.screen == "soundtrack"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "level"
    _klick(app,ATLAS_SHOP)
    assert app.screen == "shop"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "level"
    _klick(app,ATLAS_ZURUECK)
    assert app.screen == "menue"
    _klick(app,MENUE_TASTEN[1])
    assert app.level_fokus == 0
    app._tastendruck(pygame.K_RIGHT)
    assert app.level_fokus == 1
    app._tastendruck(pygame.K_RETURN)
    assert app.screen == "level" and app.spiel is None
    app._tastendruck(pygame.K_LEFT)
    assert app.level_fokus == 0
    _klick(app,ATLAS_SPIEL)
    assert app.screen == "narrativ" and app.spiel.level.nummer == 1
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "spiel"


def test_helden_auswahl_avatar_story_talent_kostuem_und_tastatur(app):
    from spiel.havenoberflaeche import MENUE_TASTEN
    from spiel.heldenoberflaeche import (
        SAMMEL_TASTEN,SAMMLUNG_AVATAR,HELDEN_TALENT,HELDEN_STORY,
        HELDEN_KOSTUEM,HELDEN_ZURUECK,GARDEROBE_KARTEN,GARDEROBE_ZURUECK,
    )
    from spiel.ausbauoberflaeche import TALENT_TASTE
    assert HELDEN_TALENT == TALENT_TASTE
    assert len(SAMMEL_TASTEN) == 7
    # Echtes Kostümsystem: unter 90 XP gesperrt, danach speicherbar.
    _klick(app,MENUE_TASTEN[2])
    assert app.screen == "sammlung"
    for typ,rect in enumerate(SAMMEL_TASTEN):
        _klick(app,rect)
        assert app.sammlung_fokus == typ and app.screen == "sammlung"
        _sichtbare_frame(app)
    assert app.speicherung.daten["avatar"] == 0
    _klick(app,HELDEN_KOSTUEM)
    assert app.screen == "garderobe"
    _klick(app,GARDEROBE_KARTEN[1])
    assert app.speicherung.daten["kostueme"] == []
    app.speicherung.daten["figuren_xp"]["6"] = 160
    _klick(app,GARDEROBE_KARTEN[1])
    assert app.speicherung.daten["kostueme"] == [6]
    _klick(app,GARDEROBE_ZURUECK)
    assert app.screen == "sammlung"
    _klick(app,SAMMLUNG_AVATAR)
    assert app.speicherung.daten["avatar"] == 6
    gespeichert = Speicherung(app.speicherung.pfad)
    assert gespeichert.daten["avatar"] == 6 and gespeichert.daten["kostueme"] == [6]
    _klick(app,HELDEN_STORY)
    assert app.screen == "story" and app.sammlung_fokus == 6
    _sichtbare_frame(app)
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "sammlung"
    _klick(app,HELDEN_TALENT)
    assert app.screen == "talente" and app.sammlung_fokus == 6
    _sichtbare_frame(app)
    app.talent_fokus = 0
    app._tastendruck(pygame.K_RETURN)
    assert app.speicherung.daten["talente"]["6"]["bindung"] == 1
    assert app.speicherung.daten["talente"]["0"]["bindung"] == 0
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "sammlung"
    app._tastendruck(pygame.K_LEFT)
    assert app.sammlung_fokus == 5
    app._tastendruck(pygame.K_RETURN)
    assert app.speicherung.daten["avatar"] == 5
    app._tastendruck(pygame.K_t)
    assert app.screen == "talente" and app.sammlung_fokus == 5
    app._tastendruck(pygame.K_ESCAPE)
    _klick(app,HELDEN_ZURUECK)
    assert app.screen == "menue"


@pytest.mark.parametrize("sprache", ["en","de"])
@pytest.mark.parametrize("reduziert", [False,True])
def test_neue_ansichten_alle_sprachen_und_bewegungsmodi(app,sprache,reduziert):
    from spiel.havenoberflaeche import MENUE_TASTEN
    from spiel.atlasoberflaeche import ATLAS_ZURUECK
    from spiel.heldenoberflaeche import HELDEN_ZURUECK
    app._sprache_wechseln(sprache)
    app.speicherung.daten["einstellungen"]["reduzierte_bewegung"] = reduziert
    for index,zurueck in ((1,ATLAS_ZURUECK),(2,HELDEN_ZURUECK)):
        assert app.screen == "menue"
        _sichtbare_frame(app)
        _klick(app,MENUE_TASTEN[index])
        for delta in (.016,.5):
            app.delta=delta
            app._update()
            _sichtbare_frame(app)
        assert app.sprache.sprache == sprache
        _klick(app,zurueck)
        assert app.screen == "menue"


def test_neue_klickbereiche_ueberlappen_nicht():
    from spiel.anwendung import SPRACHE_TASTE
    from spiel.havenoberflaeche import (
        MENUE_TASTEN,HAVEN_PROFIL_TASTE,HAVEN_GEBAEUDE_TASTEN,HAVEN_HELDEN_TASTEN,HAVEN_EXTRA
    )
    from spiel.atlasoberflaeche import LEVEL_TASTEN,ATLAS_SPIEL,ATLAS_SHOP,ATLAS_ZURUECK,MUSIK_TASTE,ATLAS_EXTRA
    from spiel.heldenoberflaeche import (
        SAMMEL_TASTEN,SAMMLUNG_AVATAR,HELDEN_TALENT,HELDEN_STORY,
        HELDEN_KOSTUEM,HELDEN_ZURUECK,HELDEN_EXTRA,
    )
    _rechtecke_getrennt(*MENUE_TASTEN,HAVEN_PROFIL_TASTE,*HAVEN_GEBAEUDE_TASTEN,
                         *(r for r,_ in HAVEN_HELDEN_TASTEN),*(r for r,_ in HAVEN_EXTRA),SPRACHE_TASTE)
    _rechtecke_getrennt(*LEVEL_TASTEN,ATLAS_SPIEL,ATLAS_SHOP,ATLAS_ZURUECK,MUSIK_TASTE,
                         *(r for r,_ in ATLAS_EXTRA),SPRACHE_TASTE)
    _rechtecke_getrennt(*SAMMEL_TASTEN,SAMMLUNG_AVATAR,HELDEN_TALENT,HELDEN_STORY,HELDEN_KOSTUEM,
                         HELDEN_ZURUECK,*(r for r,_ in HELDEN_EXTRA),SPRACHE_TASTE)


def test_helden_und_atlas_sprache_auf_eigener_ansicht_wechselbar(app):
    from spiel.anwendung import SPRACHE_TASTE
    from spiel.havenoberflaeche import MENUE_TASTEN
    from spiel.atlasoberflaeche import ATLAS_ZURUECK
    from spiel.heldenoberflaeche import HELDEN_ZURUECK
    for index,zurueck in ((1,ATLAS_ZURUECK),(2,HELDEN_ZURUECK)):
        _klick(app,MENUE_TASTEN[index])
        screen=app.screen
        _klick(app,SPRACHE_TASTE)
        assert app.screen == screen and app.sprache.sprache == "de"
        assert Speicherung(app.speicherung.pfad).daten["sprache"] == "de"
        _sichtbare_frame(app)
        _klick(app,SPRACHE_TASTE)
        assert app.screen == screen and app.sprache.sprache == "en"
        _klick(app,zurueck)
        assert app.screen == "menue"


def test_helden_alle_figurtexte_xp_talentpunkte_und_keine_textabschnitte(app,monkeypatch):
    from spiel.heldenoberflaeche import SAMMEL_TASTEN
    from spiel.havenoberflaeche import MENUE_TASTEN
    from spiel.ausbau import talentpunkte
    from spiel.haven_gruesse import begruessung
    # Echte verschieden hohe Werte statt identischer Platzhalter.
    for typ in range(7):
        app.speicherung.daten["figuren_xp"][str(typ)] = 81 + typ*97
    vorher = deepcopy(app.speicherung.daten)
    zeichne_text = app.darstellung.text
    zeichne_umbruch = app.darstellung.text_umgebrochen
    inhalte, dialoge = [], []
    def text(flaeche, inhalt, *args, **kwargs):
        rect = zeichne_text(flaeche,inhalt,*args,**kwargs)
        if app.screen == "sammlung" and flaeche is app.zeichenflaeche:
            assert pygame.Rect(0,0,1280,720).contains(rect), (inhalt,rect)
            inhalte.append(inhalt)
        return rect
    def umbruch(flaeche, inhalt, *args, **kwargs):
        rechtecke=zeichne_umbruch(flaeche,inhalt,*args,**kwargs)
        if app.screen == "sammlung" and flaeche is app.zeichenflaeche and args and args[0] == (54,202):
            assert all(pygame.Rect(54,202,488,65).contains(rect) for rect in rechtecke),(inhalt,rechtecke)
            dialoge.append(inhalt)
        return rechtecke
    monkeypatch.setattr(app.darstellung,"text",text)
    monkeypatch.setattr(app.darstellung,"text_umgebrochen",umbruch)
    _klick(app,MENUE_TASTEN[2])
    for sprache in ("en","de"):
        app.sprache.setze(sprache)
        for typ,rect in enumerate(SAMMEL_TASTEN):
            _klick(app,rect)
            inhalte.clear()
            dialoge.clear()
            _sichtbare_frame(app)
            assert app.uebersetzung(f"figur.{typ}") in inhalte
            assert app.uebersetzung(f"figur.rolle.{typ}") in inhalte
            assert app.uebersetzung("sammlung.band",xp=vorher["figuren_xp"][str(typ)]) in inhalte
            assert app.uebersetzung("talent.punkte",punkte=talentpunkte(vorher,typ)) in inhalte
            assert dialoge == [begruessung(vorher,typ,sprache,app.haven_interaktion.atmos().phase,
                                           0 if app.reduziert else int(app.zeit//18)%2)]
    assert app.speicherung.daten == vorher


def test_atlas_alle_zwanzig_level_zeigen_echte_ziele_boni_sterne_und_rekorde(app,monkeypatch):
    from spiel.atlasoberflaeche import LEVEL_TASTEN,DETAIL_FLAECHE,atlas_ziele
    from spiel.havenoberflaeche import MENUE_TASTEN
    from spiel.ausbau import kampagnenboni

    daten = app.speicherung.daten
    daten["freigeschaltet"]=14  # fertige, offene und gesperrte Abschnitte
    daten["abgeschlossen"]=list(range(1,14))
    daten["sterne"]={str(i):(i%3)+1 for i in range(1,14)}
    daten["bestwerte"]={str(i):4497+i*19 for i in range(1,14)}
    daten["stadt"]["gebaeude"].update(rathaus=2,bibliothek=2)
    daten["avatar"]=4
    daten["figuren_xp"]["4"]=320
    daten["talente"]["4"].update(bindung=1,sigill=1)
    boni=kampagnenboni(daten)
    assert boni["zuege"] == 3  # wirklich vorhandene Stadt- und Heldentat
    vorher=deepcopy(daten)
    texte=[]
    zeichne_text=app.darstellung.text
    def protokoll(flaeche,inhalt,*args,**kwargs):
        rect=zeichne_text(flaeche,inhalt,*args,**kwargs)
        if app.screen == "level" and flaeche is app.zeichenflaeche:
            assert pygame.Rect(0,0,1280,720).contains(rect),(inhalt,rect)
            if DETAIL_FLAECHE.contains(rect):
                texte.append(inhalt)
        return rect
    monkeypatch.setattr(app.darstellung,"text",protokoll)
    _klick(app,MENUE_TASTEN[1])
    for sprache in ("en","de"):
        app.sprache.setze(sprache)
        for i,klickzone in enumerate(LEVEL_TASTEN):
            _klick(app,klickzone)
            assert app.level_fokus == i and app.spiel is None
            level=app.level_liste[i]
            punkte,zuege,zusaetze=atlas_ziele(app,level)
            assert punkte == level.punkteziel
            assert zuege == level.zuege + boni["zuege"]
            assert len(zusaetze) == len(level.sammelziele)+bool(level.hindernisziel)+((i+1)%4==0)
            for typ,menge in level.sammelziele.items():
                assert any(app.uebersetzung(f"figur.{typ}") in s and str(menge) in s for s in zusaetze)
            if level.hindernisziel:
                assert any(str(level.hindernisziel) in s and ("Kristallsiegel" if sprache=="de" else "crystal seals") in s for s in zusaetze)
            if (i+1)%4==0:
                assert app.uebersetzung("boss.besiege") in zusaetze
            texte.clear()
            _sichtbare_frame(app)
            assert str(punkte) in texte and str(zuege) in texte
            assert all(str(schwelle) in texte for schwelle in level.sterne)
            assert all(ziel in texte for ziel in zusaetze)
            assert app.uebersetzung("level.rekord",punkte=daten["bestwerte"].get(str(i+1),0)) in texte
    assert daten == vorher and app.spiel is None


def test_atlas_extra_nav_tatsaechlich_zu_stadt_helden_akademie_archiv(app):
    from spiel.havenoberflaeche import MENUE_TASTEN
    from spiel.atlasoberflaeche import ATLAS_EXTRA
    routen = {9:"stadt",2:"sammlung",10:"akademie",11:"storyarchiv"}
    assert {index for _,index in ATLAS_EXTRA} == set(routen)
    for rect,index in ATLAS_EXTRA:
        _klick(app,MENUE_TASTEN[1])
        assert app.screen=="level"
        _klick(app,rect)
        assert app.screen==routen[index]
        app._tastendruck(pygame.K_ESCAPE)
        assert app.screen=="menue"


def test_neue_ansichten_ueberleben_wiederholtes_pygame_starten(tmp_path):
    """Prüft SDL-Neustarts in eigenem Prozess, auch bei nativen C-Fehlern."""
    import subprocess
    import sys
    code = """
import pygame
from spiel.anwendung import Anwendung
from spiel.weltoberflaeche import MENUE_TASTEN
for _ in range(3):
    a=Anwendung()
    a.name_eingabe="QA"
    a._profil_bestaetigen()
    for i in (0,1,2):
        a.screen="menue"
        if i:
            a._mausklick(MENUE_TASTEN[i].center)
        a._rendern()
    pygame.quit()
"""
    ergebnis=subprocess.run([sys.executable,"-c",code],capture_output=True,text=True,
                            env=dict(os.environ,LOCALAPPDATA=str(tmp_path)),timeout=60)
    assert ergebnis.returncode == 0, (ergebnis.returncode,ergebnis.stderr)


def test_haven_anzeige_stammt_aus_echtem_profil_und_baufortschritt(app,monkeypatch):
    from spiel.ausbau import RESSOURCEN,GEBAEUDE
    from spiel.fortschritt import rang,spieler_xp,statis
    daten=app.speicherung.daten
    daten.update(muenzen=987,freigeschaltet=5,abgeschlossen=[1,2,3,4],spielername="Haven QA")
    daten["sterne"]={"1":3,"2":3,"3":2,"4":1}
    daten["bestwerte"]={"1":673,"2":901,"3":1234,"4":2000}
    daten["stadt"]["ressourcen"].update(dict(zip(RESSOURCEN,(876,765,654))))
    daten["stadt"]["gebaeude"].update(rathaus=2,heiligtum=1,schmiede=2)
    vorher=deepcopy(daten)
    zeichne_text=app.darstellung.text
    zeichne_umbruch=app.darstellung.text_umgebrochen
    texte=[]
    def text(flaeche,inhalt,*args,**kwargs):
        rect=zeichne_text(flaeche,inhalt,*args,**kwargs)
        if app.screen=="menue" and flaeche is app.zeichenflaeche:
            assert pygame.Rect(0,0,1280,720).contains(rect),(inhalt,rect)
            texte.append(inhalt)
        return rect
    def umbruch(flaeche,inhalt,*args,**kwargs):
        rects=zeichne_umbruch(flaeche,inhalt,*args,**kwargs)
        if app.screen=="menue" and flaeche is app.zeichenflaeche:
            assert all(pygame.Rect(16,598,516,106).contains(r) for r in rects),(inhalt,rects)
        return rects
    monkeypatch.setattr(app.darstellung,"text",text)
    monkeypatch.setattr(app.darstellung,"text_umgebrochen",umbruch)
    for sprache in ("en","de"):
        app.sprache.setze(sprache)
        for typ in range(7):
            app.zeit=typ*9.+.1
            texte.clear()
            _sichtbare_frame(app)
            stufe,stand,ziel=rang(spieler_xp(daten))
            assert daten["spielername"] in texte
            assert app.uebersetzung("profil.spielerrang",stufe=stufe) in texte
            assert f"{stand}/{ziel} "+("EP" if sprache=="de" else "XP") in texte
            assert str(daten["muenzen"]) in texte
            assert f"{statis(daten)['sterne']}/60" in texte
            assert all(str(daten["stadt"]["ressourcen"][k]) in texte for k in RESSOURCEN)
            assert all(app.uebersetzung("stadt.name."+k) in texte for k in GEBAEUDE)
            assert any("Level 5" in s and app.uebersetzung("menue.fortschritt",fortschritt=4) in s for s in texte)
            assert any("3/6" in s for s in texte)
    assert daten==vorher


def test_helden_extra_nav_tatsaechlich_zu_atlas_und_akademie(app):
    from spiel.havenoberflaeche import MENUE_TASTEN
    from spiel.heldenoberflaeche import HELDEN_EXTRA
    routen={1:"level",10:"akademie"}
    assert {index for _,index in HELDEN_EXTRA} == set(routen)
    for rect,index in HELDEN_EXTRA:
        _klick(app,MENUE_TASTEN[2])
        assert app.screen=="sammlung"
        _klick(app,rect)
        assert app.screen==routen[index]
        app._tastendruck(pygame.K_ESCAPE)
        assert app.screen=="menue"


def test_haven_chibi_atlas_sieben_echte_unterschiedliche_sprites(app):
    from hashlib import sha256
    from spiel.havenoberflaeche import _chibi
    bilder=[]
    for typ in range(7):
        bild=_chibi(app.darstellung,typ)
        assert bild is not None,typ
        assert 0<bild.get_width()<=73 and 0<bild.get_height()<=80
        sichtbare_flaeche=bild.get_bounding_rect(min_alpha=128)
        assert sichtbare_flaeche.w and sichtbare_flaeche.h
        assert any(bild.get_at(p).a<128 for p in (bild.get_rect().topleft,
            (bild.get_width()-1,0),(0,bild.get_height()-1),
            (bild.get_width()-1,bild.get_height()-1))),typ
        bilder.append(sha256(pygame.image.tobytes(bild,"RGBA")).hexdigest())
    assert len(set(bilder)) == 7
