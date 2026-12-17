"""Versionierter, atomarer lokaler Spielstand ohne Netzwerkzugriff."""

from copy import deepcopy
import json
import logging
import os
from pathlib import Path
import shutil
import tempfile
from typing import Any, Callable

LOGGER = logging.getLogger(__name__)
VERSION_SPIELSTAND = 1
POWERUPS = ("hammer", "zeitkristall", "sternenwirbel")


def standard_spielstand() -> dict[str, Any]:
    """Erstellt einen neuen lokalen Spielstand mit dem Startguthaben."""
    return {
        "version": VERSION_SPIELSTAND,
        "sprache": "en",
        "spielername": "",
        "rangliste": [],
        "freigeschaltet": 1,
        "sterne": {},
        "bestwerte": {},
        "muenzen": 150,
        "inventar": {name: 0 for name in POWERUPS},
        "abgeschlossen": [],
        "einstellungen": {
            "musik": 0.38,
            "effekte": 0.55,
            "stummschaltung": False,
            "stimmen": True,
            "vollbild": False,
            "reduzierte_bewegung": False,
        },
    }


def gueltiger_name(name: object) -> bool:
    """Lokaler Anzeigename, kein Login und keine persönlichen Daten erforderlich."""
    return isinstance(name,str) and 1 <= len(name.strip()) <= 20 and all(c.isalnum() or c in " _-" for c in name)

def _benutzerpfad() -> Path:
    """Waehlt ein benutzerspezifisches, nicht versioniertes Speicherverzeichnis."""
    basis = os.environ.get("LOCALAPPDATA")
    if basis:
        return Path(basis) / "KizunaAstralBloom" / "spielstand.json"
    return Path.home() / ".local" / "share" / "KizunaAstralBloom" / "spielstand.json"


class Speicherung:
    """Liest und schreibt den Profilzustand transaktionssicher."""

    def __init__(self, pfad: Path | None = None) -> None:
        self.pfad = pfad or _benutzerpfad()
        self.daten = standard_spielstand()
        self.warnung: str | None = None
        self._wiederholungsbelohnungen: set[int] = set()
        self.lade()

    @staticmethod
    def _validiere(daten: Any) -> dict[str, Any]:
        if not isinstance(daten, dict) or daten.get("version") != VERSION_SPIELSTAND:
            raise ValueError("Unbekannte oder ungueltige Spielstandversion.")
        standard = standard_spielstand()
        for schluessel in ("freigeschaltet", "muenzen"):
            wert = daten.get(schluessel)
            if not isinstance(wert, int) or wert < 0:
                raise ValueError(f"Ungueltiger Spielstandwert: {schluessel}")
        if not 1 <= daten["freigeschaltet"] <= 21:
            raise ValueError("Ungueltiger Freischaltfortschritt.")
        if not isinstance(daten.get("inventar"), dict):
            raise ValueError("Inventar fehlt oder ist ungueltig.")
        for name in POWERUPS:
            anzahl = daten["inventar"].get(name, 0)
            if not isinstance(anzahl, int) or not 0 <= anzahl <= 9:
                raise ValueError(f"Ungueltiger Inventarbestand: {name}")
            standard["inventar"][name] = anzahl
        for schluessel in ("sterne", "bestwerte", "einstellungen"):
            if not isinstance(daten.get(schluessel, standard[schluessel]), dict):
                raise ValueError(f"Ungueltiger Spielstandbereich: {schluessel}")
            standard[schluessel].update(daten.get(schluessel, {}))
        for schluessel in ("abgeschlossen",):
            werte = daten.get(schluessel, [])
            if not isinstance(werte, list) or any(
                not isinstance(wert, int) or not 1 <= wert <= 20 for wert in werte
            ):
                raise ValueError(f"Ungueltiger Spielstandbereich: {schluessel}")
            standard[schluessel] = sorted(set(werte))
        sprache = daten.get("sprache")
        if sprache not in (None, "de", "en"):
            raise ValueError("Ungueltige Sprache im Spielstand.")
        standard["sprache"] = sprache
        name = daten.get("spielername","")
        standard["spielername"] = name.strip() if gueltiger_name(name) else ""
        rangliste = daten.get("rangliste",[])
        if isinstance(rangliste,list):
            for eintrag in rangliste[:1000]:
                if not isinstance(eintrag,dict):
                    continue
                name=eintrag.get("name")
                level=eintrag.get("level")
                punkte=eintrag.get("punkte")
                sterne=eintrag.get("sterne")
                if gueltiger_name(name) and type(level) is int and 1<=level<=20 and type(punkte) is int and punkte>=0 and type(sterne) is int and 0<=sterne<=3:
                    standard["rangliste"].append({"name":name.strip(),"level":level,"punkte":punkte,"sterne":sterne})

        standard["freigeschaltet"] = daten["freigeschaltet"]
        standard["muenzen"] = daten["muenzen"]
        return standard

    def lade(self) -> None:
        if not self.pfad.exists():
            return
        for quelle in (self.pfad, self.pfad.with_suffix(".bak")):
            try:
                daten = json.loads(quelle.read_text(encoding="utf-8"))
                self.daten = self._validiere(daten)
                if quelle != self.pfad:
                    self.warnung = "save_recovered"
                    LOGGER.warning("Spielstand aus Sicherung wiederhergestellt.")
                return
            except FileNotFoundError:
                continue
            except (OSError, json.JSONDecodeError, ValueError) as fehler:
                LOGGER.warning("Spielstandquelle %s unlesbar: %s", quelle, fehler)
        self.warnung = "save_corrupt"

    def _schreibe(self, daten: dict[str, Any]) -> None:
        self.pfad.parent.mkdir(parents=True, exist_ok=True)
        temp_pfad: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.pfad.parent,
                prefix=".spielstand-",
                suffix=".tmp",
                delete=False,
            ) as datei:
                temp_pfad = Path(datei.name)
                json.dump(daten, datei, ensure_ascii=False, indent=2)
                datei.flush()
                os.fsync(datei.fileno())
            if self.pfad.exists():
                shutil.copy2(self.pfad, self.pfad.with_suffix(".bak"))
            os.replace(temp_pfad, self.pfad)
        except OSError:
            if temp_pfad is not None and temp_pfad.exists():
                temp_pfad.unlink()
            raise

    def transaktion(self, aenderung: Callable[[dict[str, Any]], None]) -> None:
        """Schreibt eine Aenderung erst nach erfolgreicher atomarer Persistenz fest."""
        neu = deepcopy(self.daten)
        aenderung(neu)
        self._schreibe(neu)
        self.daten = neu
        self.warnung = None

    def kaufen(self, produkt: str, preis: int) -> bool:
        """Kauft ein Power-up oder meldet fehlendes Guthaben/Inventar als False."""
        if produkt not in POWERUPS or preis < 0:
            raise ValueError("Unbekanntes Produkt oder ungueltiger Preis.")
        if (
            self.daten["muenzen"] < preis
            or self.daten["inventar"][produkt] >= 9
        ):
            return False

        def aenderung(daten: dict[str, Any]) -> None:
            daten["muenzen"] -= preis
            daten["inventar"][produkt] += 1

        self.transaktion(aenderung)
        return True

    def verbrauche(self, produkt: str) -> bool:
        """Verbraucht erst nach erfolgreichem Speichern genau eine Ladung."""
        if produkt not in POWERUPS:
            raise ValueError(f"Unbekanntes Power-up: {produkt}")
        if self.daten["inventar"][produkt] <= 0:
            return False

        def aenderung(daten: dict[str, Any]) -> None:
            daten["inventar"][produkt] -= 1

        self.transaktion(aenderung)
        return True

    def speichere_einstellung(self, schluessel: str, wert: Any) -> None:
        if schluessel not in self.daten["einstellungen"]:
            raise ValueError(f"Unbekannte Einstellung: {schluessel}")

        def aenderung(daten: dict[str, Any]) -> None:
            daten["einstellungen"][schluessel] = wert

        self.transaktion(aenderung)

    def speichere_sprache(self, sprache: str) -> None:
        if sprache not in ("de", "en"):
            raise ValueError(f"Unbekannte Sprache: {sprache}")

        def aenderung(daten: dict[str, Any]) -> None:
            daten["sprache"] = sprache

        self.transaktion(aenderung)

    def speichere_spielername(self, name: str) -> None:
        if not gueltiger_name(name):
            raise ValueError("Ungültiger Spielername.")
        self.transaktion(lambda daten: daten.update({"spielername":name.strip()}))

    def level_abgeschlossen(self, nummer: int, punkte: int, sterne: int) -> int:
        """Schaltet Folgestufen frei und vergibt Erst- oder Sitzungsbelohnungen."""
        if not 1 <= nummer <= 20 or punkte < 0 or not 0 <= sterne <= 3:
            raise ValueError("Ungueltige Levelabschlussdaten.")
        wiederholt = nummer in self.daten["abgeschlossen"]
        belohnung = 20 if wiederholt else 100
        if wiederholt and nummer in self._wiederholungsbelohnungen:
            belohnung = 0

        def aenderung(daten: dict[str, Any]) -> None:
            daten["abgeschlossen"] = sorted(set(daten["abgeschlossen"]) | {nummer})
            daten["freigeschaltet"] = max(
                daten["freigeschaltet"], min(21, nummer + 1)
            )
            daten["sterne"][str(nummer)] = max(
                sterne, daten["sterne"].get(str(nummer), 0)
            )
            daten["bestwerte"][str(nummer)] = max(
                punkte, daten["bestwerte"].get(str(nummer), 0)
            )
            daten["muenzen"] += belohnung
            name=daten["spielername"]
            if gueltiger_name(name):
                eintraege=daten["rangliste"]
                alt=next((e for e in eintraege if e["name"].casefold()==name.casefold() and e["level"]==nummer),None)
                if alt is None:
                    eintraege.append({"name":name,"level":nummer,"punkte":punkte,"sterne":sterne})
                elif punkte>=alt["punkte"]:
                    alt.update(name=name,punkte=punkte,sterne=max(sterne,alt["sterne"]))
                eintraege.sort(key=lambda e:(e["punkte"],e["sterne"]),reverse=True)
                daten["rangliste"]=eintraege[:1000]

        self.transaktion(aenderung)
        if wiederholt:
            self._wiederholungsbelohnungen.add(nummer)
        return belohnung
