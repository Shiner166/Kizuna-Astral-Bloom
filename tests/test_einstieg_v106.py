"""Verbindliche Einführungsübungen und einmalige Expeditionseinführung."""
from copy import deepcopy
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import pygame
import pytest
from spiel.anwendung import Anwendung
from spiel.akademieoberflaeche import AK_BRETT, AK_KACHEL, AK_NAECHSTE
from spiel.einstiegsoberflaeche import EINSTIEG_WEITER, LEKTIONEN, STUFEN
from spiel.expeditionsoberflaeche import (expedition_oeffnen, expedition_klick, expedition_taste,
    EXP_HELDEN, EXP_START, EXP_TUTORIAL_OK, EXP_TUTORIAL_ZURUECK)
from spiel.ultimateoberflaeche import UltimateTraining
from spiel.speicherung import Speicherung
from spiel.ultimates import ULTIMATE_MAX_LADUNG, ULTIMATE_LIMIT


@pytest.fixture
def app(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a=Anwendung()
    try:
        a._startbild_aktualisieren(2.0)
        a.name_eingabe="EinführungTester";a._profil_bestaetigen()
        yield a
    finally:
        pygame.quit()


def _warten(e, bedingung, grenze=500):
    for _ in range(grenze):
        if bedingung():return
        e.update(.15)
    assert bedingung()


def _lerntausch(app):
    ak=app.einstieg.akademie
    aktion=ak._aktueller_lernzug()
    assert aktion is not None
    for z,sp in aktion:
        app._mausklick((AK_BRETT.x+sp*AK_KACHEL+AK_KACHEL//2,AK_BRETT.y+z*AK_KACHEL+AK_KACHEL//2))
    _warten(app.einstieg,lambda:ak.phase!="animation")


def test_einfuehrung_pflichtkurs_deterministisch_und_einmalig(app,monkeypatch):
    a=app
    vorher=deepcopy(a.speicherung.daten)
    a._starte_level(1)
    assert a.screen=="einstieg" and a.einstieg.stufe==0
    assert a.akademie is None and a.ultimate_training is None
    for sprache in ("en","de"):
        a._sprache_wechseln(sprache);a._rendern()
    # Abbruch erteilt keine Freigabe und startet den Kurs erneut.
    a._tastendruck(pygame.K_ESCAPE)
    assert a.screen=="menue" and not a.speicherung.daten["einstieg_abgeschlossen"]
    a._starte_level(1)
    a._mausklick(EINSTIEG_WEITER.center)
    e=a.einstieg;ak=e.akademie
    assert ak.lektion.id==LEKTIONEN[0]
    a._mausklick(AK_NAECHSTE.center)
    assert e.stufe==0 and ak.phase=="bereit"
    # Die Vorführung benutzt das echte Modell, zählt aber niemals als Versuch.
    a._tastendruck(pygame.K_d)
    _warten(e,lambda:ak.phase=="bereit" and not ak.demonstration)
    assert not e.uebung_fertig and ak._sichtbare_schritte==0
    _lerntausch(a)
    assert ak._sichtbare_schritte==1 and not e.uebung_fertig
    _lerntausch(a)
    assert e.uebung_fertig and ak._sichtbare_schritte==2
    a._rendern();a._tastendruck(pygame.K_n)
    assert e.stufe==1 and e.phase=="erklaerung"
    a._rendern();a._tastendruck(pygame.K_RETURN)
    assert e.akademie.lektion.id==LEKTIONEN[1]
    _lerntausch(a)
    assert e.uebung_fertig
    a._mausklick(AK_NAECHSTE.center)
    assert e.stufe==2 and e.phase=="erklaerung"
    a._rendern();a._tastendruck(pygame.K_RETURN)
    u=e.ultimate
    assert u.typ==4 and u.modell.ultimate_ladung[4]==ULTIMATE_MAX_LADUNG
    a._mausklick(UltimateTraining.KARTEN[0].center)
    a._tastendruck(pygame.K_F1)
    assert u.typ==4 and not u.fertig
    a._tastendruck(pygame.K_F5)
    assert u.modell.ultimate_verbraucht=={4}
    assert u.modell.ultimate_rest==ULTIMATE_LIMIT-1
    assert not e.uebung_fertig or a.reduziert
    _warten(e,lambda:e.uebung_fertig)
    a._rendern();a._mausklick(UltimateTraining.START.center)
    assert e.phase=="abschluss"
    assert not a.speicherung.daten["einstieg_abgeschlossen"]
    # Keine Münzen, Ressourcen, Inventar oder normaler Akademiefortschritt.
    for k in ("muenzen","stadt","inventar","figuren_xp","akademie_abgeschlossen","abgeschlossen","freigeschaltet"):
        assert a.speicherung.daten[k]==vorher[k]
    # Bei einem Schreibfehler bleibt der finale Hinweis offen, kein Levelstart.
    original=a.speicherung._schreibe
    def fehlgeschlagen(_):raise OSError("test")
    monkeypatch.setattr(a.speicherung,"_schreibe",fehlgeschlagen)
    a._mausklick(EINSTIEG_WEITER.center)
    assert a.screen=="einstieg" and e.speicherfehler
    assert not a.speicherung.daten["einstieg_abgeschlossen"]
    a._rendern()
    monkeypatch.setattr(a.speicherung,"_schreibe",original)
    a._tastendruck(pygame.K_RETURN)
    assert a.einstieg is None and a.screen in ("spiel","narrativ")
    assert a.speicherung.daten["einstieg_abgeschlossen"]
    assert Speicherung(a.speicherung.pfad).daten["einstieg_abgeschlossen"]
    a._starte_level(1)
    assert a.screen!="einstieg"


def test_expeditionseinweisung_modal_persistiert_und_speichersicher(app,monkeypatch):
    a=app
    expedition_oeffnen(a,"stadt")
    assert a.expedition_tutorial
    a._rendern()
    expedition_klick(a,EXP_HELDEN[2].center)
    expedition_klick(a,EXP_START.center)
    assert not a.speicherung.daten["expeditionen"]["aktiv"]
    expedition_klick(a,EXP_TUTORIAL_ZURUECK.center)
    assert a.screen=="stadt" and not a.speicherung.daten["expedition_tutorial_gesehen"]
    expedition_oeffnen(a,"stadt")
    original=a.speicherung._schreibe
    def fehlgeschlagen(_):raise OSError("test")
    monkeypatch.setattr(a.speicherung,"_schreibe",fehlgeschlagen)
    expedition_klick(a,EXP_TUTORIAL_OK.center)
    assert a.expedition_tutorial and a.expedition_tutorial_fehler
    assert not a.speicherung.daten["expedition_tutorial_gesehen"]
    a._rendern()
    monkeypatch.setattr(a.speicherung,"_schreibe",original)
    expedition_taste(a,pygame.K_RETURN)
    assert not a.expedition_tutorial
    assert Speicherung(a.speicherung.pfad).daten["expedition_tutorial_gesehen"]
    expedition_klick(a,EXP_HELDEN[2].center)
    expedition_klick(a,EXP_START.center)
    assert a.speicherung.daten["expeditionen"]["aktiv"]
    expedition_oeffnen(a,"stadt")
    assert not a.expedition_tutorial
