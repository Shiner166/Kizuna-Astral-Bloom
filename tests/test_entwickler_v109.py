"""Entwicklerprofil: isolierte Testfreigaben, echte Ranglisten-Sperre und Persistenz."""
from copy import deepcopy
import json

import pytest

from spiel.ausbau import GEBAEUDE, MAX_STUFE, RESSOURCEN, stadt_kosten
from spiel.bindungen import (kostuem_varianten, kostuem_verfuegbar,
                             aktives_kostuem, bindung_stufe)
from spiel.spielmodi import SAISONEN, FESTIVAL_PRAEMIEN, festival_rekord_schluessel
from spiel.speicherung import Speicherung, standard_spielstand


def test_entwicklerprofile_standard_und_migration():
    roh = standard_spielstand()
    del roh["entwicklerprofil"], roh["entwickler_designs"]
    neu = Speicherung._validiere(roh)
    assert neu["entwicklerprofil"] is False
    assert neu["entwickler_designs"] is False
    roh["entwickler_designs"] = True  # nur gültig mit Markierung
    assert not Speicherung._validiere(roh)["entwickler_designs"]
    roh["entwicklerprofil"] = "true"
    assert not Speicherung._validiere(roh)["entwicklerprofil"]


def test_designs_ohne_erfundene_fortschritte_und_alle_avatare_persistent(tmp_path):
    pfad = tmp_path / "spielstand.json"
    speicher = Speicherung(pfad)
    speicher.profil_laden("Test")
    alt = deepcopy(speicher.daten)
    assert all(not kostuem_verfuegbar(alt,t,"fest") for t in range(7))
    assert speicher.entwickler_aktion("designs")
    assert speicher.daten["entwickler_designs"]
    # Reine kosmetische Freischaltung, einschließlich saisonaler/Bindungskostüme.
    for feld in ("figuren_xp", "bindungen", "festival_belohnt", "abgeschlossen",
                 "freigeschaltet", "sterne", "bestwerte", "story_gesehen", "muenzen"):
        assert speicher.daten[feld] == alt[feld]
    for typ in range(7):
        assert bindung_stufe(speicher.daten,typ) == 0
        for variante in kostuem_varianten(typ):
            assert kostuem_verfuegbar(speicher.daten,typ,variante)
            assert speicher.kostuem_waehlen(typ,variante)
            assert aktives_kostuem(speicher.daten,typ) == variante
            # Echten Neustart für jedes Outfit testen, auch Fest/Bindung ohne XP/Bindung.
            speicher = Speicherung(pfad)
            assert aktives_kostuem(speicher.daten,typ) == variante
            assert speicher.daten["entwicklerprofil"] is True
    assert speicher.daten["festival_belohnt"] == []
    # Fest-Spiel bleibt normal belohnbar, jede Etappe höchstens einmal.
    for saison in SAISONEN:
        key=festival_rekord_schluessel(saison,1)
        assert speicher.zusatz_abschluss(key,500,True,saison) == FESTIVAL_PRAEMIEN[0]
        assert speicher.zusatz_abschluss(key,600,True,saison) == 0


def test_material_genau_restbedarf_und_alle_gebaeude_regelkonform(tmp_path):
    pfad=tmp_path/"spielstand.json"
    speicher=Speicherung(pfad)
    speicher.profil_laden("Baumeister")
    # Bestehendes Rathaus und überzähligen Holzbestand respektieren.
    speicher.transaktion(lambda d: (
        d["stadt"]["gebaeude"].update(rathaus=1),
        d["stadt"]["ressourcen"].update(holz=9999,kristall=1,essenz=8)))
    bedarf=dict.fromkeys(RESSOURCEN,0)
    for haus,stufe in speicher.daten["stadt"]["gebaeude"].items():
        for i in range(stufe,MAX_STUFE):
            for res,n in stadt_kosten(haus,i).items():
                bedarf[res]+=n
    assert speicher.entwickler_aktion("material")
    material=deepcopy(speicher.daten["stadt"]["ressourcen"])
    assert material == {res:max(bedarf[res], {"holz":9999,"kristall":1,"essenz":8}[res]) for res in RESSOURCEN}
    assert speicher.entwickler_aktion("material")
    assert speicher.daten["stadt"]["ressourcen"] == material
    # Ausbau bezahlt die normalen Kosten; kein doppeltes Gutschreiben.
    assert speicher.entwickler_aktion("ausbau")
    assert speicher.daten["stadt"]["gebaeude"] == dict.fromkeys(GEBAEUDE,MAX_STUFE)
    assert speicher.daten["stadt"]["ressourcen"] == {res:material[res]-bedarf[res] for res in RESSOURCEN}
    nachher=deepcopy(speicher.daten)
    assert speicher.entwickler_aktion("ausbau")
    assert speicher.daten == nachher
    assert Speicherung(pfad).daten["stadt"] == nachher["stadt"]


def test_ranklisten_sperre_alte_sicherung_und_andere_profile(tmp_path):
    pfad=tmp_path/"spielstand.json"
    speicher=Speicherung(pfad)
    speicher.profil_laden("Anna")
    speicher.level_abgeschlossen(1,111,3)
    speicher.zusatz_abschluss("endlos",333,True)
    annas=deepcopy(speicher.daten)
    speicher.profil_laden("Daniel")
    speicher.level_abgeschlossen(1,1000,3)
    speicher.zusatz_abschluss("endlos",2000,True)
    assert {e["name"] for e in speicher.daten["rangliste"]} == {"Anna","Daniel"}
    alt=pfad.read_bytes()
    assert speicher.entwickler_aktion("level")
    for feld in ("muenzen", "abgeschlossen", "sterne", "bestwerte", "story_gesehen"):
        assert speicher.daten[feld] == json.loads(alt)[feld]
    assert speicher.daten["freigeschaltet"] == 20
    # Die .bak wird bei Markierung aus dem alten Ranglistenstand gebildet.
    assert any(e["name"] == "Daniel" for e in json.loads(pfad.with_suffix(".bak").read_bytes())["rangliste"])
    speicher = Speicherung(pfad)
    assert speicher.daten["entwicklerprofil"]
    assert {e["name"] for e in speicher.daten["rangliste"]} == {"Anna"}
    assert {e["name"] for e in speicher.daten["endlos_bestenliste"]} == {"Anna"}
    assert speicher.level_abgeschlossen(20,9999,3) > 0
    speicher.zusatz_abschluss("endlos",9999,True)
    for liste in ("rangliste","endlos_bestenliste"):
        assert {e["name"] for e in speicher.daten[liste]} == {"Anna"}
    speicher.profil_laden("ANNA")
    assert speicher.daten["entwicklerprofil"] is False
    for feld in ("freigeschaltet","muenzen","stadt","sterne","abgeschlossen","bestwerte"):
        assert speicher.daten[feld] == annas[feld]
    speicher.level_abgeschlossen(2,555,3)
    speicher.profil_laden("daniel")
    assert speicher.daten["entwicklerprofil"]
    assert any(e["level"] == 2 and e["punkte"] == 555 for e in speicher.daten["rangliste"])
    # Ein altes Backup mit Rängen darf die ausgeschlossenen Ränge nicht
    # wiederbeleben, auch wenn gerade ein anderes Profil aktiv ist.
    speicher.profil_laden("Anna")
    pfad.with_suffix(".bak").write_bytes(alt)
    speicher=Speicherung(pfad)
    assert {e["name"].casefold() for e in speicher.daten["rangliste"]} == {"anna"}
    assert {e["name"].casefold() for e in speicher.daten["endlos_bestenliste"]} == {"anna"}


def test_entwickler_rollback_bei_schreibfehler(tmp_path,monkeypatch):
    speicher=Speicherung(tmp_path/"spielstand.json")
    assert speicher.entwickler_aktion("material") is False
    speicher.profil_laden("Mika")
    speicher.level_abgeschlossen(1,123,3)
    alt=deepcopy(speicher.daten)
    original=speicher.pfad.read_bytes()
    def fehler(*args,**kwargs):
        raise OSError("Test-Schreibfehler")
    monkeypatch.setattr(speicher,"_schreibe",fehler)
    with pytest.raises(OSError):
        speicher.entwickler_aktion("designs")
    assert speicher.daten == alt
    assert original == speicher.pfad.read_bytes()
    with pytest.raises(ValueError):
        speicher.entwickler_aktion("unbekannt")


def test_alte_hauptdatei_kann_entwickler_ranglisten_nicht_wiederbeleben(tmp_path):
    """Selbst eine gültige alte Hauptdatei hebt die Markierung aus dem Archiv nicht auf."""
    pfad = tmp_path / "spielstand.json"
    speicher = Speicherung(pfad)
    speicher.profil_laden("Anna")
    speicher.level_abgeschlossen(1, 123, 3)
    speicher.zusatz_abschluss("endlos", 456, True)
    speicher.profil_laden("Daniel")
    speicher.level_abgeschlossen(1, 321, 3)
    speicher.zusatz_abschluss("endlos", 654, True)
    alt = pfad.read_bytes()
    assert speicher.entwickler_aktion("designs")
    # Archiv ist aktuell; nur die Hauptdatei wurde manuell zurückgespielt.
    pfad.write_bytes(alt)
    speicher = Speicherung(pfad)
    assert speicher.daten["entwicklerprofil"] is True
    assert speicher.daten["entwickler_designs"] is False
    assert speicher.daten["muenzen"] == json.loads(alt)["muenzen"]
    for liste in ("rangliste", "endlos_bestenliste"):
        assert {e["name"] for e in speicher.daten[liste]} == {"Anna"}
    speicher.profil_laden("Anna")
    assert not speicher.daten["entwicklerprofil"]
    speicher.profil_laden("Daniel")
    assert speicher.daten["entwicklerprofil"]
    assert Speicherung(pfad).daten["entwicklerprofil"]


def test_entwickleroberflaeche_aktionen_und_alle_portraets(tmp_path, monkeypatch):
    """Die echte Bestätigungsmaske synchronisiert freigeschaltete Kleidung mit der Darstellung."""
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    import pygame
    from spiel.anwendung import Anwendung
    from spiel.bindungen import kostuem_bilddatei
    from spiel.entwickleroberflaeche import KARTEN, LOGIN_OK, ABBRECHEN, BESTAETIGEN
    from spiel.heldenoberflaeche import garderobe_oeffnen, _garderobe_anlegen
    app = Anwendung()
    try:
        app._startbild_aktualisieren(2.0)
        app.name_eingabe = "Garderobentest"
        app._profil_bestaetigen()
        assert app.screen == "menue"
        assert app.entwickler.oeffnen()
        app.entwickler.text("hallo")
        app._mausklick(LOGIN_OK.center)
        assert app.entwickler.freigabe
        app._mausklick(KARTEN[0].center)
        assert app.entwickler.auswahl == 0
        app._mausklick(ABBRECHEN.center)
        assert app.entwickler.auswahl is None
        assert not app.speicherung.daten["entwicklerprofil"]
        # Erst die ausdrückliche Bestätigung verändert das Profil.
        app._mausklick(KARTEN[0].center)
        app._mausklick(BESTAETIGEN.center)
        assert app.entwickler.status == "ok"
        assert app.speicherung.daten["entwickler_designs"]
        app.entwickler.taste(pygame.K_ESCAPE)
        for typ in range(7):
            app.sammlung_fokus = typ
            garderobe_oeffnen(app)
            for i, variante in enumerate(kostuem_varianten(typ)):
                _garderobe_anlegen(app, i)
                assert app.garderobe_status == "angelegt"
                assert aktives_kostuem(app.speicherung.daten, typ) == variante
                # Kein Asset-Fallback und keine falsche Zuordnung zum Standardbild.
                bild = kostuem_bilddatei(typ, variante)
                assert app.darstellung.portraet_datei(typ) == bild
                assert app.darstellung._originalbild(bild) is not None
                assert app.darstellung._originalbild(kostuem_bilddatei(typ, variante, gross=True)) is not None
                assert app.darstellung.portraet_datei(typ, standardkleidung=True) == f"figur_{typ}.jpg"
            app._rendern()
        for sprache in ("de", "en"):
            app._sprache_wechseln(sprache)
            app._rendern()
        neustart = Speicherung(app.speicherung.pfad)
        assert neustart.daten["entwickler_designs"]
        assert all(aktives_kostuem(neustart.daten, typ) == kostuem_varianten(typ)[-1] for typ in range(7))
    finally:
        pygame.quit()
