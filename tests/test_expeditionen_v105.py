"""Expeditionen: echte Siege, sichere Transaktionen, eindeutige Andenken und UI."""
from copy import deepcopy
import json
import os

import pytest

from spiel.ausbau import RESSOURCEN_LIMIT
from spiel.expeditionen import (ANDENKEN, AFFINITAETEN, ROUTEN,
    MAX_EXPEDITIONEN, aktive_expeditionen, andenken_fortschritt,
    expedition_belohnung, expedition_bereit, expedition_finden,
    gesammelte_andenken, standard_expeditionen, validiere_expeditionen)
from spiel.speicherung import Speicherung, standard_spielstand
from spiel.spielmodi import festival_rekord_schluessel


def test_altspielstand_und_beschaedigte_expeditionen(tmp_path):
    p=tmp_path/"save.json"
    alt=standard_spielstand();alt.pop("expeditionen");alt["muenzen"]=123
    p.write_text(json.dumps(alt),encoding="utf-8")
    s=Speicherung(p)
    assert s.daten["expeditionen"]==standard_expeditionen()
    assert s.daten["muenzen"]==123
    assert standard_spielstand()["muenzen"]==0
    alt["expeditionen"]={"aktiv":[{"held":True,"route":"bluetenpfad","siege":1},
        {"held":2,"route":"bluetenpfad","siege":2},
        {"held":2,"route":"bluetenpfad","siege":1},
        {"held":4,"route":"wolkenpass","siege":0},
        {"held":0,"route":"bluetenpfad","siege":3},
        {"held":5,"route":"bluetenpfad","siege":0},
        {"held":3,"route":"bluetenpfad","siege":0}],
        "andenken":[ANDENKEN[0].id,ANDENKEN[0].id,"unknown",{},1]}
    p.write_text(json.dumps(alt),encoding="utf-8")
    s=Speicherung(p)
    assert s.daten["expeditionen"]["aktiv"]==[
        {"held":2,"route":"bluetenpfad","siege":2},
        {"held":5,"route":"bluetenpfad","siege":0}]
    assert s.daten["expeditionen"]["andenken"]==[ANDENKEN[0].id]
    assert s.daten["muenzen"]==123


def test_max_zwei_helden_und_ungueltige_routen(tmp_path):
    s=Speicherung(tmp_path/"save.json")
    assert not s.expedition_starten(2,"waldhain")  # Region noch gesperrt.
    assert not s.expedition_starten(4,"bluetenpfad")  # Ren erst ab Level 4.
    assert not s.expedition_starten(5,"bluetenpfad")  # Kai erst ab Level 5.
    assert not s.expedition_starten(6,"bluetenpfad")
    for typ,route in [(True,"bluetenpfad"),(7,"bluetenpfad"),(0,[]),(0,"invalid")]:
        assert not s.expedition_starten(typ,route)
    assert not s.pfad.exists()
    assert s.expedition_starten(2,"bluetenpfad")
    assert not s.expedition_starten(2,"bluetenpfad")
    assert s.expedition_starten(0,"bluetenpfad")
    assert not s.expedition_starten(1,"bluetenpfad")
    assert len(aktive_expeditionen(s.daten))==MAX_EXPEDITIONEN
    assert s.daten["stadt"]["ressourcen"]==dict.fromkeys(("holz","kristall","essenz"),0)
    assert s.daten["muenzen"]==0
    assert s.expedition_abholen(0) is None
    assert SpeichernGleich(s)


def SpeichernGleich(s):
    return Speicherung(s.pfad).daten==s.daten


def test_fortschritt_nur_kampagne_und_festival_siege(tmp_path):
    s=Speicherung(tmp_path/"save.json")
    s.expedition_starten(2,"bluetenpfad");s.expedition_starten(0,"bluetenpfad")
    def siege():return [e["siege"] for e in aktive_expeditionen(s.daten)]
    s.zusatz_abschluss("endlos",99999,True)
    s.zusatz_abschluss("atelier",99999,True)
    saison="sakura"; erster=festival_rekord_schluessel(saison,1)
    s.zusatz_abschluss(erster,9999,False,saison)
    s.zusatz_abschluss(festival_rekord_schluessel(saison,2),9999,True,saison) # gesperrte Etappe
    s.akademie_abschliessen("dreier");s.story_abschliessen("sample")
    assert siege()==[0,0]
    s.level_abgeschlossen(1,405,3)
    assert siege()==[1,1]
    s=Speicherung(s.pfad)  # Kein Echtzeitfortschritt oder erneutes Laden als Sieg.
    assert siege()==[1,1]
    s.zusatz_abschluss(erster,9999,True,saison)
    assert siege()==[2,2]
    s.level_abgeschlossen(1,405,3)
    assert siege()==[2,2]
    # Dasselbe Fest erneut (keine neue Einmalprämie) zählt zu einer neuen Reise.
    assert s.expedition_abbrechen(0)
    assert s.expedition_starten(1,"bluetenpfad")
    assert s.zusatz_abschluss(erster,9999,True,saison)==0
    assert expedition_finden(s.daten,1)["siege"]==1
    assert s.level_abgeschlossen(1,405,3)>=0
    assert expedition_bereit(s.daten,1)
    assert SpeichernGleich(s)


def test_fund_ressourcen_andenken_einmal_und_rollback(tmp_path,monkeypatch):
    s=Speicherung(tmp_path/"save.json")
    s.expedition_starten(2,"bluetenpfad")
    s.level_abgeschlossen(1,405,3);s.level_abgeschlossen(1,405,3)
    vorher=deepcopy(s.daten);write=s._schreibe
    def fehler(*args):raise OSError("disk full")
    monkeypatch.setattr(s,"_schreibe",fehler)
    with pytest.raises(OSError):s.expedition_abholen(2)
    with pytest.raises(OSError):s.expedition_abbrechen(2)
    assert s.daten==vorher and SpeichernGleich(s)
    monkeypatch.setattr(s,"_schreibe",write)
    fund=s.expedition_abholen(2)
    assert fund.andenken==ANDENKEN[2] and fund.geschichte==ANDENKEN[2].geschichte
    assert fund.ressourcen==expedition_belohnung(2,"bluetenpfad")
    assert all(s.daten["stadt"]["ressourcen"][k]-vorher["stadt"]["ressourcen"][k]==v for k,v in fund.ressourcen.items())
    assert s.daten["muenzen"]==vorher["muenzen"] and s.daten["rangliste"]==vorher["rangliste"]
    assert s.expedition_abholen(2) is None
    assert andenken_fortschritt(s.daten)==1 and gesammelte_andenken(s.daten)==(ANDENKEN[2],)
    s.expedition_starten(2,"bluetenpfad");s.level_abgeschlossen(1,405,3);s.level_abgeschlossen(1,405,3)
    s.transaktion(lambda d:d["stadt"]["ressourcen"].update(holz=RESSOURCEN_LIMIT-2))
    erneuter=s.expedition_abholen(2)
    assert erneuter.andenken is None and erneuter.ressourcen["holz"]==2
    assert s.daten["stadt"]["ressourcen"]["holz"]==RESSOURCEN_LIMIT
    assert andenken_fortschritt(s.daten)==1 and SpeichernGleich(s)


def test_dispatch_und_sieg_schreibfehler_atomar(tmp_path,monkeypatch):
    s=Speicherung(tmp_path/"save.json")
    write=s._schreibe
    def fehler(*args):raise OSError("disk full")
    monkeypatch.setattr(s,"_schreibe",fehler)
    vorher=deepcopy(s.daten)
    with pytest.raises(OSError):s.expedition_starten(2,"bluetenpfad")
    assert s.daten==vorher and not s.pfad.exists()
    monkeypatch.setattr(s,"_schreibe",write);s.expedition_starten(2,"bluetenpfad")
    vorher=deepcopy(s.daten);monkeypatch.setattr(s,"_schreibe",fehler)
    with pytest.raises(OSError):s.level_abgeschlossen(1,405,3)
    with pytest.raises(OSError):s.zusatz_abschluss(festival_rekord_schluessel("sakura",1),9876,True,"sakura")
    assert s.daten==vorher and SpeichernGleich(s)


def test_alle_sieben_andenken_und_reiseberichte(tmp_path):
    s=Speicherung(tmp_path/"save.json")
    s.transaktion(lambda d:d.update(freigeschaltet=21))
    for a in ANDENKEN:
        assert AFFINITAETEN[a.held]==a.route
        assert s.expedition_starten(a.held,a.route)
        n=next(r.siege for r in ROUTEN if r.id==a.route)
        for _ in range(n):s.level_abgeschlossen(1,405,3)
        s=Speicherung(s.pfad)
        assert s.expedition_abholen(a.held).andenken==a
    assert andenken_fortschritt(s.daten)==7
    assert gesammelte_andenken(s.daten)==ANDENKEN
    assert len({a.id for a in ANDENKEN})==7


def test_nicht_affine_reise_und_abbruch(tmp_path):
    s=Speicherung(tmp_path/"save.json")
    s.expedition_starten(0,"bluetenpfad")
    s.level_abgeschlossen(1,405,3)
    vorher=deepcopy(s.daten);assert s.expedition_abbrechen(0)
    assert not s.expedition_abbrechen(0)
    assert s.daten["stadt"]==vorher["stadt"] and s.daten["muenzen"]==vorher["muenzen"]
    assert andenken_fortschritt(s.daten)==0
    assert s.expedition_starten(0,"bluetenpfad")
    s.level_abgeschlossen(1,405,3);s.level_abgeschlossen(1,405,3)
    fund=s.expedition_abholen(0)
    assert fund.andenken is None and all("Aoi" in x for x in fund.geschichte)


def test_ui_dispatch_progress_claim_album(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    import pygame
    from spiel.anwendung import Anwendung
    from spiel.expeditionsoberflaeche import (expedition_oeffnen, expedition_klick,
        expedition_taste, zeichne_expeditionen, EXP_HELDEN, EXP_START, EXP_ABHOLEN,
        EXP_DIALOG_OK, EXP_ALBUM, EXP_ZURUECK, EXP_ABBRECHEN, EXP_DIALOG_NEIN, EXP_TUTORIAL_OK)
    a=Anwendung()
    try:
        expedition_oeffnen(a,"stadt")
        assert a.expedition_tutorial
        expedition_klick(a,EXP_TUTORIAL_OK.center)
        expedition_klick(a,EXP_HELDEN[2].center)
        expedition_klick(a,EXP_START.center)
        assert expedition_finden(a.speicherung.daten,2)
        expedition_klick(a,EXP_ABBRECHEN[0].center)
        assert a.expedition_dialog[0]=="abbruch"
        expedition_klick(a,EXP_DIALOG_NEIN.center)
        assert expedition_finden(a.speicherung.daten,2)
        a.speicherung.level_abgeschlossen(1,405,3);a.speicherung.level_abgeschlossen(1,405,3)
        expedition_klick(a,EXP_ABHOLEN[0].center)
        assert a.expedition_dialog[0]=="fund" and andenken_fortschritt(a.speicherung.daten)==1
        for lang in ("en","de"):
            a._sprache_wechseln(lang);zeichne_expeditionen(a)
        expedition_klick(a,EXP_DIALOG_OK.center);expedition_klick(a,EXP_ALBUM.center)
        assert a.expedition_album
        for lang in ("en","de"):
            a._sprache_wechseln(lang);zeichne_expeditionen(a)
        expedition_taste(a,pygame.K_ESCAPE)
        assert not a.expedition_album
        expedition_klick(a,EXP_ZURUECK.center)
        assert a.screen=="stadt"
    finally:
        pygame.quit()


def test_aufnahme_eines_echten_sieges_nur_einmal_pro_partie(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    import pygame
    from spiel.anwendung import Anwendung
    a=Anwendung()
    try:
        a.name_eingabe="ExpeditionTester";a._profil_bestaetigen()
        a.speicherung.einstieg_abschliessen()  # Tatsächliche Kampagnenpartie, nicht Einführung.
        assert a.speicherung.expedition_starten(2,"bluetenpfad")
        for fortschritt in (1,2):
            a._starte_level(1)
            if a.screen=="narrativ":a.narrativ.schliessen()
            a.tutorial_sichtbar=a.boss_tutorial_sichtbar=a.kapitel_intro=False
            a._bosskino_zuruecksetzen()
            # Die echte Engine spielt legale Kombinationen bis zum regulären
            # Abschluss. Keine manipulierten Siegesflaggen oder Punktwerte.
            for _ in range(40):
                if a.spiel.beendet:break
                assert a.spiel.zug(*a.spiel.legale_zuege()[0])
            assert a.spiel.beendet and a.spiel.gewonnen
            a._verarbeite_abschluss()
            if a.screen=="narrativ":a.narrativ.schliessen()
            assert expedition_finden(a.speicherung.daten,2)["siege"]==fortschritt
            vorher=deepcopy(a.speicherung.daten)
            for _ in range(3):a._verarbeite_abschluss()
            assert a.speicherung.daten==vorher
        assert expedition_bereit(a.speicherung.daten,2)
    finally:pygame.quit()
