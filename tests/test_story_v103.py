"""Abnahme des eigenständigen Story-Mimiksystems (Standardkleidung)."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path

import pygame
import pytest

from spiel.narrativ import (
    SIGNATUR_STIMMUNGEN, STIMMUNGSBILDER, lade_szenen,
    story_portraet_dateien, story_portraet_zeichnen,
)


AUSDRUECKE = ("sanft", "besorgt", "erstaunt", "entschlossen")
GRAFIKEN = Path(__file__).resolve().parents[1] / "medien" / "grafiken"


def test_alle_neuen_gesichtsausdruecke_sind_echte_eigenstaendige_bilder():
    hashes = set()
    for typ in range(7):
        for datei in (f"story_signatur_{typ}.jpg", *(f"story_ausdruck_{typ}_{a}.jpg" for a in AUSDRUECKE)):
            pfad = GRAFIKEN / datei
            assert pfad.is_file(), pfad
            hashes.add(sha256(pfad.read_bytes()).digest())
            bild = pygame.image.load(str(pfad))
            assert min(bild.get_size()) >= 256
    assert len(hashes) == 35


def test_regie_verwendet_alle_sechs_motive_pro_figur_und_nie_kostueme():
    bilder = defaultdict(set)
    for szene in lade_szenen()["szenen"]:
        for zeile in szene["zeilen"]:
            assert zeile["stimmung"] in STIMMUNGSBILDER
            dateien = story_portraet_dateien(zeile)
            # Das Ergebnis ist vollständig dialoggesteuert und stabil beim
            # Zurückblättern, Wiederholen und Umschalten der Sprache.
            assert dateien == story_portraet_dateien(dict(zeile, kostuem=True, kostuem_aktiv=True))
            assert all("bindung_" not in datei and "kostuem_" not in datei for datei in dateien)
            if zeile["typ"] is not None:
                bilder[zeile["typ"]].add(dateien[0])
            else:
                assert dateien == (f"boss_{zeile['boss']}.jpg",)
    assert set(bilder) == set(range(7))
    for typ in range(7):
        assert bilder[typ] == {f"figur_{typ}.jpg", f"story_signatur_{typ}.jpg", *(f"story_ausdruck_{typ}_{a}.jpg" for a in AUSDRUECKE)}


def test_signatur_ist_an_die_passende_stimmung_gebunden():
    for typ, stimmung in SIGNATUR_STIMMUNGEN.items():
        bild = f"story_signatur_{typ}.jpg"
        assert story_portraet_dateien({"typ": typ, "stimmung": stimmung})[0] == bild
        for andere in STIMMUNGSBILDER.keys() - {stimmung}:
            assert bild not in story_portraet_dateien({"typ": typ, "stimmung": andere})


@pytest.mark.parametrize("stimmung", ["unbekannt", None, [], {}, 23])
def test_story_lader_lehnt_ungueltige_mimikregie_ab(tmp_path, stimmung):
    daten = lade_szenen()
    daten["szenen"][0]["zeilen"][0]["stimmung"] = stimmung
    pfad = tmp_path / "szenen.json"
    pfad.write_text(json.dumps(daten), encoding="utf-8")
    with pytest.raises(ValueError, match="Dialogstimmung"):
        lade_szenen(pfad)


def test_story_lader_akzeptiert_alte_dialoge_ohne_mimikangabe(tmp_path):
    daten = lade_szenen()
    del daten["szenen"][0]["zeilen"][0]["stimmung"]
    pfad = tmp_path / "szenen.json"
    pfad.write_text(json.dumps(daten), encoding="utf-8")
    zeile = lade_szenen(pfad)["szenen"][0]["zeilen"][0]
    assert story_portraet_dateien(zeile) == ("figur_2.jpg",)


def test_standardportraet_als_sicherer_rueckfall_wenn_neue_kunst_fehlt():
    class ProbeDarstellung:
        def __init__(self):
            self.dateien = []

        def ausschnitt(self, flaeche, datei, rechteck):
            self.dateien.append(datei)
            return datei == "figur_2.jpg"

    d = ProbeDarstellung()
    assert story_portraet_zeichnen(d, None, None, {"typ": 2, "stimmung": "traurig"}) == "figur_2.jpg"
    assert d.dateien == ["story_ausdruck_2_besorgt.jpg", "figur_2.jpg"]
    d.dateien.clear()
    assert story_portraet_zeichnen(d, None, None, {"typ": 2, "stimmung": "entschlossen"}) == "figur_2.jpg"
    assert d.dateien == ["story_ausdruck_2_entschlossen.jpg", "aktion_2.jpg", "figur_2.jpg"]
