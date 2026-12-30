"""Lokale Profile: unabhängige Fortschritte, gemeinsame Bestenlisten und Altstände."""
from copy import deepcopy
import json
from pathlib import Path

import pytest

from spiel.speicherung import Speicherung, standard_spielstand, gueltiger_name, POWERUPS
from spiel.expeditionen import ANDENKEN, expedition_finden


def _privat(daten):
    return {k: v for k,v in daten.items() if k not in ("spielername","rangliste","endlos_bestenliste")}


def test_profile_wechsel_und_beide_gemeinsamen_bestenlisten(tmp_path):
    p=tmp_path/"spielstand.json";s=Speicherung(p)
    assert not s.profil_vorhanden("Daniel")
    assert s.profil_laden("  Daniel  ","de") is False
    assert s.profil_vorhanden("DANIEL") and s.daten["sprache"]=="de"
    s.einstieg_abschliessen();s.expedition_tutorial_abschliessen()
    s.level_abgeschlossen(1,600,3,{0:240})
    s.zusatz_abschluss("endlos",1700,True)
    s.speichere_einstellung("musik",.12);s.avatar_waehlen(1)
    s.speichere_einstellung("stimme_0","a");s.speichere_einstellung("stimme_2","b")
    s.transaktion(lambda d:d["inventar"].update(astralsegen=2,hammer=1))
    s.expedition_starten(2,"bluetenpfad");s.story_abschliessen("scene_a");s.akademie_abschliessen("lesson_a")
    s.baue_gebaeude("rathaus")
    vorher=deepcopy(s.daten)
    assert s.profil_laden("Hana") is False
    assert s.daten["sprache"]=="en" and s.daten["muenzen"]==0
    assert _privat(s.daten)==_privat(standard_spielstand())
    assert s.daten["rangliste"]==vorher["rangliste"]
    assert s.daten["endlos_bestenliste"]==vorher["endlos_bestenliste"]
    s.level_abgeschlossen(1,700,3,{2:12});s.zusatz_abschluss("endlos",2000,True)
    s.speichere_einstellung("musik",.8)
    assert s.daten["einstellungen"]["stimme_0"]==s.daten["einstellungen"]["stimme_2"]=="standard"
    s.speichere_einstellung("stimme_0","b")
    hana=deepcopy(s.daten)
    # Ein anderer Benutzer sieht die gemeinsamen Bestenlisten, aber nicht
    # Daniels XP, Inventar, Stadt, Begegnungen, Sprache oder Tutorialflags.
    assert s.profil_laden("  dAnIeL  ", "en") is True
    assert s.daten["spielername"]=="dAnIeL" and s.daten["sprache"]=="de"
    assert _privat(s.daten)==_privat(vorher)
    assert [r["name"] for r in s.daten["rangliste"]]==["Hana","dAnIeL"]
    assert [r["name"] for r in s.daten["endlos_bestenliste"]]==["Hana","dAnIeL"]
    assert s.profil_namen()==("dAnIeL","Hana")
    datei=json.loads(p.read_text(encoding="utf-8"))
    assert datei["spielername"]=="dAnIeL" and set(datei["profile"])=={"hana"}
    assert not any(k in datei["profile"]["hana"] for k in ("rangliste","endlos_bestenliste"))
    s=Speicherung(p)
    assert _privat(s.daten)==_privat(vorher)
    assert s.profil_laden("Hana","de") is True and s.daten["sprache"]=="en"
    assert _privat(s.daten)==_privat(hana)
    assert s.profil_laden("Mika","de") is False and s.daten["sprache"]=="de"
    assert s.profil_laden("Mika","en") is True and s.daten["sprache"]=="de"
    assert SpeicherGleich(s)


def SpeicherGleich(s):
    return Speicherung(s.pfad).daten==s.daten


def test_casefold_trim_ungueltige_namen_und_alte_api(tmp_path):
    s=Speicherung(tmp_path/"spielstand.json")
    for name in (None,"", "  ", "../Daniel", "x"*21,"abc\nxyz"):
        assert not gueltiger_name(name) and not s.profil_vorhanden(name)
        with pytest.raises(ValueError):s.profil_laden(name)
    assert not s.pfad.exists()
    assert not s.profil_laden("  Straße  ")
    s.transaktion(lambda d:d.update(muenzen=9))
    assert s.profil_vorhanden("STRASSE")
    assert s.profil_laden("STRASSE") and s.daten["muenzen"]==9
    assert s.profil_namen()==("STRASSE",)
    s.speichere_spielername("Kai")
    assert s.daten["muenzen"]==0
    s.speichere_spielername("straße")
    assert s.daten["muenzen"]==9


def _legacy(name="Daniel"):
    alt=standard_spielstand();alt["spielername"]=name
    for k in ("einstieg_abgeschlossen","expedition_tutorial_gesehen"):alt.pop(k)
    alt["inventar"].pop("astralsegen")
    alt.update(freigeschaltet=5,abgeschlossen=[1,2,3,4],muenzen=123, sprache="de",
               bestwerte={"1":800},sterne={"1":3})
    alt["expeditionen"]={"aktiv":[{"held":2,"route":"bluetenpfad","siege":1}],"andenken":[ANDENKEN[0].id]}
    alt["rangliste"]=[{"name":"Daniel","level":1,"punkte":800,"sterne":3}]
    alt["endlos_bestenliste"]=[{"name":"Daniel","punkte":350}]
    return alt


def test_migration_benannter_altstand_ohne_neue_flags(tmp_path):
    p=tmp_path/"spielstand.json";alt=_legacy();p.write_text(json.dumps(alt),encoding="utf-8")
    s=Speicherung(p)
    assert s.daten["einstieg_abgeschlossen"] and s.daten["expedition_tutorial_gesehen"]
    assert s.daten["inventar"]["astralsegen"]==0
    assert s.profil_vorhanden("Daniel")
    assert s.profil_laden("Hana") is False
    assert s.daten["muenzen"]==0 and not s.daten["einstieg_abgeschlossen"] and not s.daten["expedition_tutorial_gesehen"]
    assert s.profil_laden(" daniel ") is True
    assert s.daten["muenzen"]==123 and s.daten["bestwerte"]=={"1":800}
    assert s.daten["expeditionen"]==alt["expeditionen"]
    assert s.daten["einstieg_abgeschlossen"] and s.daten["expedition_tutorial_gesehen"]
    assert SpeicherGleich(s)


def test_migration_unbenannt_erstes_profil_uebernimmt_daten(tmp_path):
    p=tmp_path/"spielstand.json";p.write_text(json.dumps(_legacy("")),encoding="utf-8")
    s=Speicherung(p)
    assert not s.profil_vorhanden("Daniel")
    assert s.profil_laden("Daniel","en") is False
    assert s.daten["muenzen"]==123 and s.daten["freigeschaltet"]==5
    assert s.daten["sprache"]=="en" and s.daten["einstieg_abgeschlossen"]
    s.profil_laden("Kai");assert s.daten["muenzen"]==0
    s.profil_laden("Daniel");assert s.daten["muenzen"]==123


def test_umschalten_fehlgeschlagen_ist_atomar(tmp_path,monkeypatch):
    s=Speicherung(tmp_path/"spielstand.json");s.profil_laden("Aoi");s.level_abgeschlossen(1,405,3)
    s.profil_laden("Yuki");s.level_abgeschlossen(1,500,3)
    vorher=deepcopy(s.daten);profile=deepcopy(s._profile);disk=s.pfad.read_bytes()
    def kaputt(*a):raise OSError("Datenträger voll")
    monkeypatch.setattr(s,"_schreibe",kaputt)
    for name in ("Aoi","NeuesProfil"):
        with pytest.raises(OSError):s.profil_laden(name)
        assert s.daten==vorher and s._profile==profile and s.pfad.read_bytes()==disk
    with pytest.raises(OSError):s.einstieg_abschliessen()
    with pytest.raises(OSError):s.expedition_tutorial_abschliessen()
    assert s.daten==vorher and SpeicherGleich(s)


def test_wiederholungsbelohnung_pro_sitzung_und_profil(tmp_path):
    s=Speicherung(tmp_path/"spielstand.json");s.profil_laden("Aoi")
    s.level_abgeschlossen(1,405,3);assert s.level_abgeschlossen(1,405,3)==20
    s.profil_laden("Yuki");s.level_abgeschlossen(1,405,3);assert s.level_abgeschlossen(1,405,3)==20
    s.profil_laden("Aoi");assert s.level_abgeschlossen(1,405,3)==0
    s.profil_laden("yuki");assert s.level_abgeschlossen(1,405,3)==0


def test_beschaedigte_hauptdatei_wiederherstellung_erhaelt_profile(tmp_path):
    p=tmp_path/"spielstand.json";s=Speicherung(p);s.profil_laden("Aoi")
    s.transaktion(lambda d:d.update(muenzen=12));s.profil_laden("Yuki")
    s.transaktion(lambda d:d.update(muenzen=42));s.profil_laden("Aoi")
    # Die Sicherung enthält Yuki aktiv und Aoi im inaktiven Profilbereich.
    p.write_text("{defekt",encoding="utf-8")
    r=Speicherung(p)
    assert r.warnung=="save_recovered" and set(r.profil_namen())=={"Aoi","Yuki"}
    assert r.profil_laden("Aoi") and r.daten["muenzen"]==12
    assert r.profil_laden("Yuki") and r.daten["muenzen"]==42
    assert SpeicherGleich(r)


def test_inventory_astralsegen_kauf_verbrauch_limit_und_dauerhaftigkeit(tmp_path):
    assert "astralsegen" in POWERUPS and standard_spielstand()["inventar"]["astralsegen"]==0
    s=Speicherung(tmp_path/"spielstand.json");s.profil_laden("Aoi")
    assert not s.kaufen("astralsegen",100)
    s.transaktion(lambda d:d.update(muenzen=1000))
    for _ in range(9):assert s.kaufen("astralsegen",10)
    assert not s.kaufen("astralsegen",10)
    assert s.verbrauche("astralsegen") and s.daten["inventar"]["astralsegen"]==8
    s.profil_laden("Yuki");assert s.daten["inventar"]["astralsegen"]==0 and not s.verbrauche("astralsegen")
    s.profil_laden("Aoi");assert s.daten["inventar"]["astralsegen"]==8 and s.daten["muenzen"]==910
    assert SpeicherGleich(s)



def test_stimmvarianten_validieren_und_atomar_speichern(tmp_path):
    p=tmp_path/"spielstand.json";alt=standard_spielstand()
    alt["einstellungen"].update(stimme_0="../falsche_datei",stimme_2="b")
    p.write_text(json.dumps(alt),encoding="utf-8")
    s=Speicherung(p)
    assert s.daten["einstellungen"]["stimme_0"]=="standard"
    assert s.daten["einstellungen"]["stimme_2"]=="b"
    vorher=deepcopy(s.daten);disk=p.read_bytes()
    for wert in (None,True,"falsch",[],{}):
        with pytest.raises(ValueError):s.speichere_einstellung("stimme_0",wert)
        assert s.daten==vorher and p.read_bytes()==disk
    s.speichere_einstellung("stimme_0","a")
    assert SpeicherGleich(s)
