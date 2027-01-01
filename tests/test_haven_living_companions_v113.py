"""Integration der neuen Stadtfenster und der profilbezogenen Begrüßungen."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")

import pygame
import pytest
from spiel.anwendung import Anwendung
from spiel.haven_gruesse import begruessung, begruessung_stufe
from spiel.havenoberflaeche import HAVEN_HELDEN_TASTEN
from spiel.haven_interaktion import GESPRACH_SCHLIESSEN
from spiel.bindungen import ROMANTIK_TYPEN


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a=Anwendung()
    try:
        a._startbild_aktualisieren(2.0)
        a.name_eingabe="Astra"
        a._profil_bestaetigen()
        a.speicherung.entwickler_aktion("level")
        a.speicherung.entwickler_aktion("ausbau")
        yield a
    finally:
        pygame.quit()


def test_begruessung_vertieft_sich_nur_durch_echte_gespraeche(app):
    # Die Änderung wird mit echten, gespeicherten Bindungsabschlüssen
    # geprüft, nicht nur mit einer manipulierten Stufenvariable.
    app._speichere_einstellung("haven_tageszeit","tag")
    daten=app.speicherung.daten
    typ=2
    vorher=begruessung(daten,typ,"en")
    assert begruessung_stufe(daten,typ)==0
    gesehen={vorher}
    for stufe in range(3):
        assert app.speicherung.bindung_abschliessen(typ,stufe,0)
        assert begruessung_stufe(app.speicherung.daten,typ)==stufe+1
        text=begruessung(app.speicherung.daten,typ,"en")
        assert text not in gesehen
        gesehen.add(text)
        app.haven_interaktion.gruss_varianten[typ]=0
        app._mausklick(HAVEN_HELDEN_TASTEN[typ][0].center)
        assert app.haven_interaktion.typ==typ
        assert app.haven_interaktion.zeile()==text
        vor=app.speicherung.pfad.read_bytes()
        app._rendern()
        app._mausklick(GESPRACH_SCHLIESSEN.center)
        assert app.speicherung.pfad.read_bytes()==vor
    if typ in ROMANTIK_TYPEN:
        freund=begruessung(app.speicherung.daten,typ,"en")
        assert app.speicherung.bindung_abschliessen(typ,2,1)
        assert begruessung(app.speicherung.daten,typ,"en")!=freund
        assert app.speicherung.bindung_abschliessen(typ,2,0)
        assert begruessung(app.speicherung.daten,typ,"en")==freund
    app.name_eingabe="Neues Profil"
    app._profil_bestaetigen()
    assert begruessung_stufe(app.speicherung.daten,typ)==0
    assert begruessung(app.speicherung.daten,typ,"en")==vorher
    app.name_eingabe="Astra"
    app._profil_bestaetigen()
    assert begruessung_stufe(app.speicherung.daten,typ)==3
    assert app.haven_begegnungen.aktiv is None
    assert not app.haven_begegnungen.modal
    assert not app.haven_entwicklung.modal


@pytest.mark.parametrize("phase",("morgen","tag","abend","nacht"))
def test_stadt_rendern_und_beide_sprachen(app,phase):
    app._speichere_einstellung("haven_tageszeit",phase)
    for sprache in ("en","de"):
        app._sprache_wechseln(sprache)
        app.zeit=24.
        app._rendern()
        app.screen="sammlung"
        app._rendern()
        app.screen="menue"
    app._speichere_einstellung("reduzierte_bewegung",True)
    vorher=app.speicherung.pfad.read_bytes()
    app._rendern()
    assert app.speicherung.pfad.read_bytes()==vorher


def test_grusszeilen_passen_in_hud_und_profil(app):
    from spiel.bindungen import standard_bindungen
    d=app.darstellung
    b=pygame.Surface((1280,720))
    for typ in range(7):
        for stufe in range(4):
            daten={"bindungen": standard_bindungen()}
            for antwort in (0,1):
                daten["bindungen"][str(typ)].update(stufe=stufe,antworten=[antwort]*stufe)
                for sprache in ("en","de"):
                    for variante in (0,1):
                        text=begruessung(daten,typ,sprache,"tag",variante)
                        for breite,groesse,hoehe in ((394,15,62),(488,18,65),(478,19,80)):
                            rects=d.text_umgebrochen(b,text,(0,0),breite,groesse)
                            assert rects[-1].bottom<=hoehe,(typ,stufe,sprache,text)
                            assert all(r.right<=breite for r in rects)
