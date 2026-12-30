"""Zusätzliche Festkostüme behalten Originalgrafiken und bestehende Spielstände."""
from copy import deepcopy
from hashlib import sha256
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame
import pytest
from spiel.anwendung import Anwendung
from spiel.bindungen import (kostuem_varianten, kostuem_verfuegbar, aktives_kostuem,
                              kostuem_bilddatei, KOSTUEM_VARIANTEN)
from spiel.erinnerungsalbum import album_eintraege
from spiel.festivaloberflaeche import (festival_oeffnen, FEST_TASTEN,
                                      FEST_GARDEROBE_ERSTE, FEST_GARDEROBE_ZWEITE)
from spiel.heldenoberflaeche import GARDEROBE_ZURUECK, GARDEROBE_SAISON_ANLEGEN
from spiel.ressourcen import pfad_zu_ressource
from spiel.speicherung import Speicherung
from spiel.spielmodi import (SAISONEN, FESTIVAL_PRAEMIEN, festival_kostuem,
                             festival_kostueme, festival_rekord_schluessel)

ZUSATZKOSTUEME = (
    ("sommer", 0, 5, "8b9cf81101426cd12b76003d3693f20a61613638c5b3f4f586c3709d04ff1341"),
    ("herbst", 1, 3, "c3dec8262b5ed2c03dd82bf14da4cbc5bf8373da4c97ee34921e9e2de265d54b"),
    ("winter", 4, 6, "1b24d0b3927ead1ab53f3360462dabd9aa7cec320b30cc668c5f57dbd0f9b144"),
)


@pytest.mark.parametrize("saison,typ,alt_typ,digest",ZUSATZKOSTUEME)
def test_beide_finalkostueme_und_unveraenderte_originale(tmp_path,saison,typ,alt_typ,digest):
    s=Speicherung(tmp_path/"save.json")
    variante="festival_"+saison
    assert [n for n,_ in festival_kostueme(saison)] == [alt_typ, typ]
    assert festival_kostuem(saison) == festival_kostuem(saison,alt_typ)
    assert festival_kostuem(saison,typ)[0] == typ
    assert kostuem_varianten(typ) == (*KOSTUEM_VARIANTEN,variante)
    assert kostuem_varianten(alt_typ) == (*KOSTUEM_VARIANTEN,variante)
    datei=kostuem_bilddatei(typ,variante)
    assert datei==f"festival_outfit_{saison}_{typ}.webp"
    assert sha256(pfad_zu_ressource("medien","grafiken",datei).read_bytes()).hexdigest()==digest
    assert kostuem_bilddatei(typ,variante,gross=True)==datei
    assert kostuem_bilddatei(alt_typ,variante)==f"festival_outfit_{saison}.jpg"
    assert not kostuem_verfuegbar(s.daten,typ,variante)
    assert not s.kostuem_waehlen(typ,variante)
    # Erst der alte zusammenhängende Fortschrittsmarker (alle drei Etappen) zählt.
    for i, praemie in enumerate(FESTIVAL_PRAEMIEN,1):
        assert s.zusatz_abschluss(festival_rekord_schluessel(saison,i),2000,True,saison)==praemie
        assert kostuem_verfuegbar(s.daten,typ,variante)==(i==3)
        assert kostuem_verfuegbar(s.daten,alt_typ,variante)==(i==3)
    vor=s.daten["muenzen"]
    assert s.kostuem_waehlen(alt_typ,variante)
    # Schon abgeschlossene Festepisoden bestehender Profile geben direkt
    # beide verfügbaren Outfits, ohne einen neuen Speicherschlüssel zu benötigen.
    s=Speicherung(s.pfad)
    assert aktives_kostuem(s.daten,alt_typ)==variante
    assert kostuem_verfuegbar(s.daten,typ,variante)
    assert aktives_kostuem(s.daten,typ)=="standard"
    assert s.kostuem_waehlen(typ,variante)
    assert s.daten["muenzen"]==vor
    s=Speicherung(s.pfad)
    assert aktives_kostuem(s.daten,typ)==variante
    assert aktives_kostuem(s.daten,alt_typ)==variante
    assert s.kostuem_waehlen(typ,"standard")
    assert kostuem_verfuegbar(s.daten,typ,variante)
    assert s.kostuem_waehlen(typ,variante)
    assert all(not kostuem_verfuegbar(s.daten,n,variante) for n in range(7) if n not in (typ,alt_typ))


def test_festival_detail_zwei_button_pfade_garderobe_avatar_album(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    a=Anwendung()
    try:
        a._startbild_aktualisieren(2.0)
        a.name_eingabe="Festival Skins";a._profil_bestaetigen()
        assert not FEST_GARDEROBE_ERSTE.colliderect(FEST_GARDEROBE_ZWEITE)
        for saison,typ,alt_typ,_ in ZUSATZKOSTUEME:
            variante="festival_"+saison
            i=SAISONEN.index(saison)
            festival_oeffnen(a);a._mausklick(FEST_TASTEN[i].center)
            # Der zweite Button führt zur richtigen Figur, gibt aber nichts frei.
            a._mausklick(FEST_GARDEROBE_ZWEITE.center)
            assert a.screen=="garderobe" and a.sammlung_fokus==typ and a.garderobe_fokus==3
            vor=deepcopy(a.speicherung.daten)
            a._mausklick(GARDEROBE_SAISON_ANLEGEN.center)
            assert a.speicherung.daten==vor and a.garderobe_status=="gesperrt"
            for lang in ("en","de"):
                a._sprache_wechseln(lang);a._rendern()
            a._mausklick(GARDEROBE_ZURUECK.center)
            for stufe in (1,2,3):
                assert a.speicherung.zusatz_abschluss(festival_rekord_schluessel(saison,stufe),2000,True,saison)>0
            # Maus und Tastatur führen auch nach Fertigstellung zu den beiden
            # individuellen Belohnungen, nicht zum gleichen Bild.
            a._mausklick(FEST_GARDEROBE_ERSTE.center)
            assert a.sammlung_fokus==alt_typ
            a._mausklick(GARDEROBE_SAISON_ANLEGEN.center)
            a._mausklick(GARDEROBE_ZURUECK.center)
            a._tastendruck(pygame.K_l)
            assert a.screen=="garderobe" and a.sammlung_fokus==typ
            a._mausklick(GARDEROBE_SAISON_ANLEGEN.center)
            assert aktives_kostuem(a.speicherung.daten,typ)==variante
            assert aktives_kostuem(a.speicherung.daten,alt_typ)==variante
            datei=kostuem_bilddatei(typ,variante)
            assert a.darstellung.portraet_datei(typ)==datei
            assert a.darstellung.portraet_datei(typ,standardkleidung=True)==f"figur_{typ}.jpg"
            assert a.darstellung._originalbild(datei).get_size()==(864,1152)
            assert a.darstellung._bildgroesse(datei,84,84).get_size()==(84,84)
            for lang in ("en","de"):
                a._sprache_wechseln(lang);a._rendern()
                eintrag=next(e for e in album_eintraege(a,3) if e.id==f"kostuem_{typ}_{variante}")
                assert eintrag.frei and eintrag.bild==datei
                assert festival_kostuem(saison,typ)[1][lang=="en"] in eintrag.titel
            a._mausklick(GARDEROBE_ZURUECK.center)
            a._rendern()
        assert sum(e.frei for e in album_eintraege(a,3))==13 # 7 Standard, 6 Festival
    finally:
        pygame.quit()
