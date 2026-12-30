"""Mehrprofil-GUI, vier Power-ups, Albumkunst und Stimmwahl."""
import os
from copy import deepcopy
from itertools import combinations
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import pygame
import pytest
from spiel.anwendung import Anwendung, POWERUP_PREISE, SHOP_KARTEN, SHOP_KAUF_TASTEN, STIMM_TASTEN, STIMM_VARIANTEN
from spiel.speicherung import POWERUPS, Speicherung
from spiel.erinnerungsalbum import album_eintraege
from spiel.kampfoberflaeche import NORMAL_POWERUP_TASTEN
from spiel.bossarena import BOSS_POWERUP_TASTEN
from spiel.ultimateoberflaeche import ultimate_tasten
from spiel.havenoberflaeche import MENUE_TASTEN
from spiel.ressourcen import pfad_zu_ressource


@pytest.fixture
def app(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a=Anwendung()
    try:
        a._startbild_aktualisieren(2.0)
        a.name_eingabe="Daniel"
        a._profil_bestaetigen()
        yield a
    finally:
        pygame.quit()


def test_namensdialog_laden_oder_neu_inklusive_sprachwahl(app):
    app.speicherung.einstieg_abschliessen()
    app.speicherung.level_abgeschlossen(1,730,3,{2:15})
    app.speicherung.speichere_einstellung("stimme_0","b")
    app._sprache_wechseln("en")
    app._profil_oeffnen()
    app._sprache_wechseln("de")
    # Keine Änderung am alten Spieler während der Eingabe.
    assert app.speicherung.daten["sprache"]=="en"
    app.name_eingabe="Hana"
    assert not app.speicherung.profil_vorhanden("Hana")
    app._rendern()
    app._profil_bestaetigen()
    assert app.sprache.sprache=="de"
    assert app.speicherung.daten["freigeschaltet"]==1
    assert app.speicherung.daten["muenzen"]==0
    assert app.speicherung.daten["einstellungen"]["stimme_0"]=="standard"
    assert not app.speicherung.daten["einstieg_abgeschlossen"]
    assert app.speicherung.daten["rangliste"][0]["name"]=="Daniel"
    app._menue_aktion(0)
    assert app.screen=="einstieg"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen=="menue"
    app._profil_oeffnen()
    app.name_eingabe="  DANIEL  "
    assert app.speicherung.profil_vorhanden(app.name_eingabe)
    app._rendern()
    app._profil_bestaetigen()
    assert app.sprache.sprache=="en"
    assert app.speicherung.daten["freigeschaltet"]==2
    assert app.speicherung.daten["einstellungen"]["stimme_0"]=="b"
    assert app.speicherung.daten["einstieg_abgeschlossen"]
    assert app.spiel is None
    assert app.level_fokus==1


def test_shop_preise_vierprodukte_und_quit_position(app):
    assert POWERUP_PREISE=={"hammer":50,"zeitkristall":150,"sternenwirbel":100,"astralsegen":250}
    assert len(POWERUPS)==len(SHOP_KARTEN)==len(SHOP_KAUF_TASTEN)==4
    for a,b in combinations(SHOP_KARTEN,2):assert not a.colliderect(b)
    assert MENUE_TASTEN[8].y>max(MENUE_TASTEN[12].bottom,MENUE_TASTEN[13].bottom)
    app.speicherung.daten["muenzen"]=249
    app._oeffne_shop()
    for lang in ("en","de"):
        app._sprache_wechseln(lang);app._rendern()
    app._mausklick(SHOP_KAUF_TASTEN[3].center)
    assert app.kauf_auswahl is None and app.speicherung.daten["inventar"]["astralsegen"]==0
    app.speicherung.daten["muenzen"]=400
    app._mausklick(SHOP_KAUF_TASTEN[3].center)
    assert app.kauf_auswahl=="astralsegen"
    app._tastendruck(pygame.K_RETURN)
    assert app.speicherung.daten["muenzen"]==150
    assert app.speicherung.daten["inventar"]["astralsegen"]==1


@pytest.mark.parametrize("level",[2,4])
def test_astralsegen_auswahl_ohne_zugkosten_und_budget(app,level,monkeypatch):
    app.speicherung.daten["freigeschaltet"]=20
    app._starte_level(level)
    if app.screen=="narrativ":app.narrativ.schliessen()
    app.boss_tutorial_sichtbar=app.kapitel_intro=app.tutorial_sichtbar=False
    app.boss_auftritt_zeit=0.
    app.speicherung.daten["inventar"]["astralsegen"]=2
    s=app.spiel
    s.ultimate_ladung[0]=12
    s.ultimate_verbraucht.add(1)
    vor=(s.zuege,s.punkte,s.ultimate_rest)
    r=(BOSS_POWERUP_TASTEN if level==4 else NORMAL_POWERUP_TASTEN)[3]
    app._mausklick(r.center)
    assert app.astralsegen_zielauswahl
    app._rendern()
    # Full/used slots and cancelled selection never consume.
    app._mausklick(ultimate_tasten(app)[0].center)
    app._tastendruck(pygame.K_F2)
    assert app.speicherung.daten["inventar"]["astralsegen"]==2
    app._tastendruck(pygame.K_ESCAPE)
    assert not app.astralsegen_zielauswahl
    app._tastendruck(pygame.K_4)
    app._tastendruck(pygame.K_F5)
    assert s.ultimate_ladung[4]==12
    assert s.ultimate_bereit(4)
    assert (s.zuege,s.punkte,s.ultimate_rest)==vor
    assert app.speicherung.daten["inventar"]["astralsegen"]==1
    assert not app.astralsegen_zielauswahl
    # Failed inventory commit cannot add charge.
    app._tastendruck(pygame.K_4)
    monkeypatch.setattr(app.speicherung,"_schreibe",lambda _: (_ for _ in ()).throw(OSError("disk")))
    app._tastendruck(pygame.K_F3)
    assert s.ultimate_ladung[2]==0 and app.speicherung.daten["inventar"]["astralsegen"]==1


def test_album_alle_individuellen_begegnungsgrafiken(app):
    from hashlib import sha256
    e=album_eintraege(app,2)
    assert len(e)==21 and len({x.bild for x in e})==21
    hashes={sha256(pfad_zu_ressource("medien","grafiken",x.bild).read_bytes()).digest() for x in e}
    assert len(hashes)==21


def test_stimmwahl_gui_waehlt_und_spielt_profilbezogen(app,monkeypatch):
    # Die alte A/B-Auswahl bleibt nur für Installationen ohne finales Pack.
    monkeypatch.setattr(app.audio,"finale_stimmen",{})
    app.screen="einstellungen"
    probes=[]
    monkeypatch.setattr(app.audio,"ultimate_stimmprobe",lambda typ,v: probes.append((typ,v)) or True)
    app._mausklick(STIMM_TASTEN[0][1].center)
    assert app.speicherung.daten["einstellungen"]["stimme_0"]=="a"
    app._mausklick(STIMM_TASTEN[2][2].center)
    assert app.speicherung.daten["einstellungen"]["stimme_2"]=="b"
    assert probes==[(0,"a"),(2,"b")]
    app._rendern()
    assert Speicherung(app.speicherung.pfad).daten["einstellungen"]["stimme_2"]=="b"


def test_finale_stimmproben_aller_helden_ohne_profilwechsel(app,monkeypatch):
    from spiel.anwendung import FINALE_STIMM_TASTEN
    app.screen="einstellungen"
    vorher=dict(app.speicherung.daten["einstellungen"])
    proben=[]
    monkeypatch.setattr(app.audio,"stimme",lambda name,*args,**kw:proben.append((name,kw.get("vorschau"))))
    for typ,rechteck in enumerate(FINALE_STIMM_TASTEN):
        app._mausklick(rechteck.center)
    assert proben==[(f"ultimate_{typ}",True) for typ in range(7)]
    assert app.speicherung.daten["einstellungen"]==vorher
    for sprache in ("en","de"):
        app.sprache.setze(sprache)
        app._rendern()


def test_kinomodus_profilbezogen_und_validiert(app):
    from spiel.anwendung import EINSTELLUNG_ZEILEN
    app.screen = "einstellungen"
    assert app.speicherung.daten["einstellungen"]["cinematic_ultimate"] == "voll"
    app._mausklick(EINSTELLUNG_ZEILEN[7].center)
    assert app.speicherung.daten["einstellungen"]["cinematic_ultimate"] == "kurz"
    app._tastendruck(pygame.K_RIGHT)
    assert app.speicherung.daten["einstellungen"]["cinematic_ultimate"] == "sofort"
    app._rendern()
    s = Speicherung(app.speicherung.pfad)
    assert s.daten["einstellungen"]["cinematic_ultimate"] == "sofort"
    with pytest.raises(ValueError):
        s.speichere_einstellung("cinematic_ultimate", "invalid")
    s.profil_laden("Neues Profil")
    assert s.daten["einstellungen"]["cinematic_ultimate"] == "voll"
    assert s.profil_laden("Daniel")
    assert s.daten["einstellungen"]["cinematic_ultimate"] == "sofort"


def test_voice_credits_maus_tastatur_und_beide_sprachen(app):
    from spiel.anwendung import CREDITS_TASTE, CREDITS_ZURUECK
    app.screen = "einstellungen"
    for sprache in ("en", "de"):
        app._sprache_wechseln(sprache)
        app._rendern()
        app._mausklick(CREDITS_TASTE.center)
        assert app.screen == "credits"
        app._rendern()
        schrift = app._credits_schrift
        for zeichen in "玄野武宏東北きりたん雨晴はう白上虎太郎冥鳴ひまり青山龍星四国めたん":
            assert schrift.metrics(zeichen)[0] is not None
        app._mausklick(CREDITS_ZURUECK.center)
        assert app.screen == "einstellungen"
    app._tastendruck(pygame.K_c)
    assert app.screen == "credits"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "einstellungen"
