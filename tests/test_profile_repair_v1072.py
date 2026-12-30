"""Mehrprofilwechsel mit echten Dateien und getrennten Spielprozessen."""
from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from spiel.speicherung import Speicherung, standard_spielstand


def _privat(daten):
    return {k: v for k, v in daten.items()
            if k not in ("spielername", "rangliste", "endlos_bestenliste")}


def _altstand(name, punkte, muenzen, level=2):
    stand = standard_spielstand()
    stand.update(spielername=name, muenzen=muenzen, freigeschaltet=level,
                 abgeschlossen=list(range(1, level)), sterne={"1":3},
                 bestwerte={"1":punkte}, einstieg_abgeschlossen=True)
    stand["rangliste"] = [{"name":name, "level":1, "punkte":punkte, "sterne":3}]
    stand["endlos_bestenliste"] = [{"name":name, "punkte":punkte*2}]
    return stand


def test_veralteter_prozess_kann_anderen_spielstand_nicht_loeschen(tmp_path):
    p = tmp_path / "spielstand.json"
    a = Speicherung(p)
    a.profil_laden("Daniel")
    a.level_abgeschlossen(1, 770, 3)
    daniel = _privat(deepcopy(a.daten))
    b = Speicherung(p)
    b.profil_laden("Hana")
    b.level_abgeschlossen(1, 935, 3)
    hana = _privat(deepcopy(b.daten))
    vorher = p.read_bytes()
    # Genau dieser Schreibzugriff einer veralteten Instanz hat in 10.7
    # das komplette Hana-Profil entfernt.
    with pytest.raises(OSError, match="Spielinstanz"):
        a.speichere_einstellung("musik", .15)
    assert p.read_bytes() == vorher and _privat(a.daten) == daniel
    assert a.profil_laden(" dAnIeL ") and _privat(a.daten) == daniel
    assert a.profil_laden("Hana") and _privat(a.daten) == hana
    assert {e["name"].casefold() for e in a.daten["rangliste"]} == {"daniel","hana"}


def test_gleiche_datei_hat_prozesssperre_und_neuwahl_ist_moeglich(tmp_path):
    p = tmp_path / "spielstand.json"
    a = Speicherung(p)
    a.profil_laden("Aoi")
    b = Speicherung(p)
    with a._schreibsperre():
        with pytest.raises(OSError):
            b.profil_laden("Ren")
        assert b.daten["spielername"] == "Aoi"
    assert not b.profil_laden("Ren")
    assert a.profil_laden("Ren")
    assert a.profil_namen() == ("Aoi", "Ren")


def test_aelterer_einzelprofil_writer_und_unabhaengige_sicherung(tmp_path):
    p = tmp_path / "spielstand.json"
    s = Speicherung(p)
    s.profil_laden("Daniel")
    s.einstieg_abschliessen()
    s.level_abgeschlossen(1,750,3,{0:45})
    s.level_abgeschlossen(2,880,3,{1:19})
    daniel = _privat(deepcopy(s.daten))
    s.profil_laden("Hana")
    s.einstieg_abschliessen()
    s.level_abgeschlossen(1,900,3)
    s.zusatz_abschluss("endlos",1300,True)
    archiv = s._archivpfad.read_bytes()
    # V10.5 speichert dieselbe Hauptdatei, aber keinerlei inaktive Profile.
    # Zwei ältere Schreibvorgänge können auch .bak vollständig verdrängen.
    alt = _altstand("Hana", 900, 2)
    for datei in (p, p.with_suffix(".bak")):
        datei.write_text(json.dumps(alt), encoding="utf-8")
    assert s._archivpfad.read_bytes() == archiv
    r = Speicherung(p)
    assert r.warnung == "save_recovered" and set(r.profil_namen()) == {"Daniel","Hana"}
    # Kanonische gültige Hauptdatei bleibt für vorhandenen Namen maßgeblich:
    # Die reduzierten Münzen werden nicht durch ein höheres Archiv überschrieben.
    assert r.daten["muenzen"] == 2
    assert r.profil_laden("DANIEL") and _privat(r.daten) == daniel
    assert {e["name"].casefold() for e in r.daten["rangliste"]} == {"daniel","hana"}
    assert r.profil_laden("Hana") and r.daten["muenzen"] == 2
    assert Speicherung(p).daten == r.daten


def test_v107_alte_hauptdatei_gueltig_fehlendes_profil_nur_in_bak(tmp_path):
    p = tmp_path / "spielstand.json"
    daniel = _altstand("Daniel",800,172,3)
    hana = _altstand("Hana",900,95)
    backup = dict(hana)
    backup["rangliste"] = hana["rangliste"] + daniel["rangliste"]
    backup["endlos_bestenliste"] = hana["endlos_bestenliste"] + daniel["endlos_bestenliste"]
    backup["profil_version"] = 1
    backup["profile"] = {"daniel": {k:v for k,v in daniel.items()
                                  if k not in ("rangliste","endlos_bestenliste")}}
    p.write_text(json.dumps(hana),encoding="utf-8")
    p.with_suffix(".bak").write_text(json.dumps(backup),encoding="utf-8")
    s=Speicherung(p)
    assert s.warnung=="save_recovered" and s.profil_vorhanden("Daniel")
    assert s.profil_laden(" daniel ") and s.daten["freigeschaltet"]==3 and s.daten["muenzen"]==172
    assert s.profil_laden("HANA") and s.daten["muenzen"]==95
    assert set(Speicherung(p).profil_namen())=={"daniel","HANA"}


def test_defekte_hauptdatei_nutzt_juengstes_archiv_ohne_fortschrittsverlust(tmp_path):
    p=tmp_path/"spielstand.json"
    s=Speicherung(p);s.profil_laden("Aoi")
    s.level_abgeschlossen(1,700,3)
    s.profil_laden("Ren")
    s.level_abgeschlossen(1,980,3)
    s.level_abgeschlossen(2,1200,3)
    vorher=deepcopy(s.daten)
    p.write_text("{defekt",encoding="utf-8")
    r=Speicherung(p)
    assert r.warnung=="save_recovered" and r.daten==vorher
    assert r.profil_laden("Aoi") and r.daten["freigeschaltet"]==2
    assert r.profil_laden("Ren") and r.daten["freigeschaltet"]==3


# Tatsächliche Anwendung mit Namensdialog, realem Speicherort und
# Levelabschluss-Transaktion in drei getrennten Python-Prozessen.
_APP_CODE = r"""
import json,sys,pygame
from spiel.anwendung import Anwendung
a=Anwendung()
try:
    a._startbild_aktualisieren(2.0)
    pygame.event.clear()
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_a,mod=pygame.KMOD_CTRL))
    pygame.event.post(pygame.event.Event(pygame.TEXTINPUT,text=sys.argv[1]))
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_RETURN,mod=0))
    a._ereignisse_verarbeiten()
    assert a.screen=="menue",a.screen
    vorher=a.speicherung.daten
    if sys.argv[2] == "win":
        a.speicherung.einstieg_abschliessen()
        a._starte_level(1)
        if a.screen=="narrativ":a.narrativ.schliessen()
        a.tutorial_sichtbar=a.boss_tutorial_sichtbar=a.kapitel_intro=False
        a.spiel.punkte=a.spiel.level.sterne[-1]+100+int(sys.argv[3])
        a.spiel._pruefe_abschluss()
        a._update()  # reguläre automatische Abschlussverarbeitung
        if a.screen=="narrativ":a.narrativ.schliessen()
        assert a.spiel.gewonnen and a.abschluss_verarbeitet and a.ergebnis_fortschritt.gespeichert
    danach=a.speicherung.daten
    print(json.dumps({"vorher":vorher,"danach":danach,"pfad":str(a.speicherung.pfad),
                      "namen":list(a.speicherung.profil_namen()),"level_fokus":a.level_fokus}))
finally:
    pygame.quit()
"""


def test_drei_anwendungsstarts_zwei_installationsordner_und_echte_siege(tmp_path):
    projekt=Path(__file__).resolve().parents[1]
    lokal=tmp_path/"AppData"/"Local"
    install=[]
    for name in ("Kizuna-Neu-A","Kizuna-Neu-B"):
        ordner=tmp_path/name;ordner.mkdir()
        # Zwei getrennte echte Code-/Datenbäume. Die großen Illustrationen und
        # Stimmen sind für das Testen der Speicheridentität nicht zu duplizieren.
        shutil.copytree(projekt/"spiel",ordner/"spiel",ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(projekt/"daten",ordner/"daten")
        try:
            (ordner/"medien").symlink_to(projekt/"medien",target_is_directory=True)
        except OSError:
            # Auch ohne Symbolic-Link-Rechte muss der Profiltest funktionieren.
            pass
        install.append(ordner)
    env=dict(os.environ,LOCALAPPDATA=str(lokal),SDL_VIDEODRIVER="dummy",SDL_AUDIODRIVER="dummy",
             PYGAME_HIDE_SUPPORT_PROMPT="1",PYTHONPATH="")
    def starten(version,name,modus="read",diff=0):
        proc=subprocess.run([sys.executable,"-c",_APP_CODE,name,modus,str(diff)],
                            cwd=version,env=env,capture_output=True,text=True,timeout=60)
        assert proc.returncode==0,proc.stdout+proc.stderr
        return json.loads(proc.stdout.strip().splitlines()[-1])
    a=starten(install[0],"Daniel","win",0)
    b=starten(install[1],"Hana","win",50)
    assert a["vorher"]["freigeschaltet"]==b["vorher"]["freigeschaltet"]==1
    assert a["danach"]["freigeschaltet"]==b["danach"]["freigeschaltet"]==2
    c=starten(install[1],"  DANIEL  ")
    assert c["level_fokus"]==1 and _privat(c["danach"])==_privat(a["danach"])
    d=starten(install[0],"hana")
    assert _privat(d["danach"])==_privat(b["danach"])
    assert a["pfad"]==b["pfad"]==c["pfad"]==d["pfad"]==str(lokal/"KizunaAstralBloom"/"spielstand.json")
    assert len(d["danach"]["rangliste"])==2 and set(x.casefold() for x in d["namen"])=={"daniel","hana"}


def test_in_app_namensauswahl_und_seiten_ohne_neues_profil(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    monkeypatch.setenv("SDL_VIDEODRIVER","dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER","dummy")
    import pygame
    from spiel.anwendung import Anwendung,PROFIL_NAMEN,PROFIL_OK,PROFIL_VOR,PROFIL_ZURUECK,PROFIL_NEUER_NAME
    a=Anwendung()
    try:
        a._startbild_aktualisieren(2.0)
        a.name_eingabe="Daniel Badura"
        a._profil_bestaetigen()
        a.speicherung.level_abgeschlossen(1,850,3)
        daniel=_privat(deepcopy(a.speicherung.daten))
        for name in ("Fiona","Hana","Yuki"):
            a._profil_oeffnen();a._mausklick(PROFIL_NEUER_NAME.center)
            assert a.name_eingabe==""
            a.name_eingabe=name;a._profil_bestaetigen()
            assert a.speicherung.daten["muenzen"]==0
        a._profil_oeffnen()
        for lang in ("de","en"):
            a._sprache_wechseln(lang);a._rendern()
        a._mausklick(PROFIL_VOR.center)
        assert a._profil_namen_seite()[0]==("Yuki",)
        a._mausklick(PROFIL_ZURUECK.center)
        a._mausklick(PROFIL_NAMEN[0].center)
        assert a.name_eingabe=="Daniel Badura" and a.screen=="profil"
        a._mausklick(PROFIL_OK.center)
        assert a.screen=="menue" and a.level_fokus==1 and _privat(a.speicherung.daten)==daniel
        assert set(a.speicherung.profil_namen())=={"Daniel Badura","Fiona","Hana","Yuki"}
    finally:
        pygame.quit()
