"""Versionierter, atomarer lokaler Spielstand ohne Netzwerkzugriff."""

from copy import deepcopy
import json
import logging
import os
import re
from pathlib import Path
import shutil
import tempfile
from typing import Any, Callable
from spiel.fortschritt import TAGESZIELE, tagesstand, leere_tagesmissionen
from spiel.spielmodi import (pruefe_atelier, standard_atelier, SAISONEN, FESTIVAL_REKORDE,
    FESTIVAL_PRAEMIEN, FESTIVAL_STUFEN, festival_marker, festival_fortschritt,
    festival_freigeschaltet, festival_rekord_schluessel)
from spiel.ausbau import (standard_stadt,standard_talente,validiere_stadt,validiere_talente,
    stadt_bauen,talent_lernen,ressourcen_belohnung,ressourcen_gutschreiben,kampagnenboni)

from spiel.bindungen import (standard_bindungen, validiere_bindungen,
    begegnung_aenderbar, begegnung_abschliessen, kostuem_frei, kostuem_aktiv,
    aktives_kostuem, kostuem_verfuegbar)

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
        "avatar": 0,
        "kostueme": [],
        "bindungen": standard_bindungen(),
        "zusatzrekorde": {},
        "endlos_bestenliste": [],
        "festival_belohnt": [],
        "festival_kostueme": {},
        "atelier": standard_atelier(),
        "figuren_xp": {str(i):0 for i in range(7)},
        "stadt": standard_stadt(),
        "talente": standard_talente(),
        "boss_tutorial_gesehen": False,
        "story_gesehen": [],
        "akademie_abgeschlossen": [],
        "akademie_version": 2,
        "tagesmissionen": leere_tagesmissionen(),
        "freigeschaltet": 1,
        "sterne": {},
        "bestwerte": {},
        "muenzen": 0,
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

def _gueltige_fortschritts_id(wert: object) -> bool:
    return isinstance(wert,str) and re.fullmatch(r"[a-zA-Z0-9._+\-]{1,100}",wert) is not None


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
        self.letzte_ressourcen={}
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

        avatar=daten.get("avatar",0)
        standard["avatar"]=avatar if type(avatar) is int and 0<=avatar<7 else 0
        xp=daten.get("figuren_xp",{})
        if isinstance(xp,dict):
            for i in range(7):
                wert=xp.get(str(i),0)
                if type(wert) is int and 0<=wert<=10_000_000:
                    standard["figuren_xp"][str(i)]=wert
        standard["stadt"]=validiere_stadt(daten.get("stadt"))
        if "stadt" not in daten:
            # Einmalige faire Gutschrift der bereits erreichten Kampagnenlevel.
            for nummer in standard["abgeschlossen"]:
                sterne=daten.get("sterne",{}).get(str(nummer),1)
                sterne=sterne if type(sterne) is int and 0<=sterne<=3 else 1
                ressourcen_gutschreiben(standard["stadt"],ressourcen_belohnung(nummer,sterne))
        standard["talente"]=validiere_talente(daten.get("talente"),standard["figuren_xp"])
        standard["boss_tutorial_gesehen"]=daten.get("boss_tutorial_gesehen") is True
        # Neue Fortschrittsfelder sind optional für alle alten Version-1-Profile.
        for key in ("story_gesehen","akademie_abgeschlossen"):
            werte=daten.get(key,[])
            if isinstance(werte,list):
                standard[key]=sorted({v for v in werte[:512] if _gueltige_fortschritts_id(v)})
        # Version 9.0 hatte Erzeugung und Aktivierung als eigene Übungen.
        # Meisterschaft im kombinierten Kurs erst übernehmen, wenn beide alt sind.
        if daten.get("akademie_version") != 2:
            alt = set(standard["akademie_abgeschlossen"])
            for kraft in ("linie_h", "linie_v", "aura", "explosion", "diagonal", "kreuz", "nova"):
                erzeugung, aktivierung = f"erzeugen_{kraft}", f"aktivieren_{kraft}"
                if erzeugung in alt and aktivierung not in alt:
                    alt.discard(erzeugung)
                alt.discard(aktivierung)
            standard["akademie_abgeschlossen"] = sorted(alt)
        mission=daten.get("tagesmissionen",{})
        if isinstance(mission,dict) and isinstance(mission.get("tag"),str):
            standard["tagesmissionen"]["tag"]=mission["tag"]
            for k,_,_ in TAGESZIELE:
                wert=mission.get(k,0)
                if type(wert) is int and 0<=wert<=100000:
                    standard["tagesmissionen"][k]=wert
            belohnt=mission.get("belohnt",[])
            if isinstance(belohnt,list):
                standard["tagesmissionen"]["belohnt"]=[k for k,_,_ in TAGESZIELE if k in belohnt]

        kostueme=daten.get("kostueme",[])
        if isinstance(kostueme,list):
            standard["kostueme"]=sorted({typ for typ in kostueme if type(typ) is int and 0<=typ<7 and standard["figuren_xp"][str(typ)]>=90})
        # Optionaler neuer Bereich: bestehende Version-1-Speicherstände
        # bleiben lesbar und behalten alle Kampagnen- und Wirtschaftsstände.
        standard["bindungen"] = validiere_bindungen(daten.get("bindungen"))
        # Falls ein beschädigtes Profil beide Outfits aktiviert, gilt das
        # gültige Bindungsoutfit. Die Freischaltung des Festkostüms bleibt XP-basiert.
        standard["kostueme"] = [typ for typ in standard["kostueme"]
                               if not kostuem_aktiv(standard, typ)]
        rekorde=daten.get("zusatzrekorde",{})
        if isinstance(rekorde,dict):
            keys=("endlos","atelier",*FESTIVAL_REKORDE)
            standard["zusatzrekorde"]={k:v for k,v in rekorde.items() if k in keys and type(v) is int and 0<=v<=10**12}
        endlos=daten.get("endlos_bestenliste",[])
        if isinstance(endlos,list):
            namen=set()
            for e in endlos[:1000]:
                if isinstance(e,dict) and gueltiger_name(e.get("name")) and type(e.get("punkte")) is int and 0<=e["punkte"]<=10**12 and e["name"].casefold() not in namen:
                    standard["endlos_bestenliste"].append({"name":e["name"],"punkte":e["punkte"]})
                    namen.add(e["name"].casefold())
        belohnt=daten.get("festival_belohnt",[])
        # Nur zusammenhängende gültige Etappen übernehmen. Alte Marker der
        # vier Einzelherausforderungen gelten unverändert als erste Etappe.
        if isinstance(belohnt,list):
            standard["festival_belohnt"]=[festival_marker(s,n) for s in SAISONEN
                for n in range(1,festival_fortschritt(daten,s)+1)]
        saisonal=daten.get("festival_kostueme",{})
        if isinstance(saisonal,dict):
            for typ in range(7):
                variante=saisonal.get(str(typ))
                if isinstance(variante,str) and variante.startswith("festival_") and kostuem_verfuegbar(standard,typ,variante):
                    standard["festival_kostueme"][str(typ)]=variante
                    standard["kostueme"]=[t for t in standard["kostueme"] if t!=typ]
                    standard["bindungen"][str(typ)]["kostuem"]=False
        standard["atelier"]=pruefe_atelier(daten.get("atelier"))
        # Fehlerhafte Einzelwerte dürfen nicht zu einem Absturz im Weltkarten-HUD führen.
        standard["sterne"]={k:v for k,v in standard["sterne"].items() if k in {str(n) for n in range(1,21)} and type(v) is int and 0<=v<=3}
        standard["bestwerte"]={k:v for k,v in standard["bestwerte"].items() if k in {str(n) for n in range(1,21)} and type(v) is int and v>=0}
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

    def avatar_waehlen(self, typ: int) -> None:
        if type(typ) is not int or not 0<=typ<7:
            raise ValueError("Ungültiger Avatar.")
        self.transaktion(lambda daten:daten.update(avatar=typ))

    def level_abgeschlossen(self, nummer: int, punkte: int, sterne: int,
                            figuren: dict[int,int] | None = None, kraefte: int = 0) -> int:
        """Schaltet Folgestufen frei und vergibt Erst- oder Sitzungsbelohnungen."""
        if not 1 <= nummer <= 20 or punkte < 0 or not 0 <= sterne <= 3:
            raise ValueError("Ungueltige Levelabschlussdaten.")
        wiederholt = nummer in self.daten["abgeschlossen"]
        belohnung = 20 if wiederholt else 100
        if wiederholt and nummer in self._wiederholungsbelohnungen:
            belohnung = 0

        bonus=kampagnenboni(self.daten)
        belohnung=belohnung*(100+bonus["muenzen"])//100
        ressourcen=ressourcen_belohnung(nummer,sterne,wiederholt,bonus["ressourcen"])

        def aenderung(daten: dict[str, Any]) -> None:
            nonlocal belohnung
            ressourcen_gutschreiben(daten["stadt"],ressourcen)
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
            # XP für tatsächlich kombinierte Porträts; der alte Spielstand bleibt kompatibel.
            if isinstance(figuren,dict):
                for typ,menge in figuren.items():
                    if type(typ) is int and 0<=typ<7 and type(menge) is int and menge>0:
                        key=str(typ)
                        daten["figuren_xp"][key]=min(10_000_000,daten["figuren_xp"][key]+menge*(100+bonus["xp"])//100)
            # Tagesziele erhalten ausschließlich nach abgeschlossenen Leveln Fortschritt.
            mission=dict(tagesstand(daten))
            mission["siege"]+=1
            mission["sterne"]+=sterne
            mission["kraefte"]+=max(0,kraefte) if type(kraefte) is int else 0
            mission["belohnt"]=list(mission["belohnt"])
            for ziel,schwelle,tagesbonus in TAGESZIELE:
                if mission[ziel]>=schwelle and ziel not in mission["belohnt"]:
                    mission["belohnt"].append(ziel)
                    belohnung+=tagesbonus
            daten["tagesmissionen"]=mission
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
        self.letzte_ressourcen=ressourcen
        if wiederholt:
            self._wiederholungsbelohnungen.add(nummer)
        return belohnung

    def baue_gebaeude(self,gebaeude):
        """Validiert und speichert Kauf und Ressourcenabzug atomar."""
        from spiel.ausbau import bau_status
        if bau_status(self.daten["stadt"],gebaeude) not in ("stadt.bauen","stadt.ausbauen"):return False
        self.transaktion(lambda d: stadt_bauen(d["stadt"],gebaeude))
        return True

    def lerne_talent(self,typ,talent):
        from spiel.ausbau import talent_status
        if talent_status(self.daten,typ,talent)!="talent.lernen":return False
        self.transaktion(lambda d: talent_lernen(d,typ,talent))
        return True

    def _fortschritt_merken(self, bereich: str, ident: str) -> None:
        """Nur die isolierte Story-/Trainingsliste verändern, keine Ökonomie."""
        if not _gueltige_fortschritts_id(ident):
            raise ValueError("Ungültige Fortschritts-ID")
        if ident in self.daten[bereich] or len(self.daten[bereich])>=512:
            return
        self.transaktion(lambda daten: daten[bereich].append(ident))

    def story_abschliessen(self, ident: str) -> None:
        self._fortschritt_merken("story_gesehen",ident)

    def akademie_abschliessen(self, ident: str) -> None:
        self._fortschritt_merken("akademie_abgeschlossen",ident)

    def boss_tutorial_abschliessen(self):
        self.transaktion(lambda d:d.update(boss_tutorial_gesehen=True))

    def kostuem_waehlen(self, typ: int, variante: str) -> bool:
        """Legt genau ein freigeschaltetes Kostüm atomar an.

        Freischaltungen und aktives Kostüm benutzen das bestehende Speicherformat.
        Eine erneute Wahl desselben Outfits erzeugt keinen weiteren Schreibvorgang.
        """
        if not kostuem_verfuegbar(self.daten, typ, variante):
            return False
        if aktives_kostuem(self.daten, typ) == variante:
            return True
        def aenderung(daten):
            liste = set(daten["kostueme"])
            liste.discard(typ)
            if variante == "fest":
                liste.add(typ)
            daten["kostueme"] = sorted(liste)
            daten["bindungen"][str(typ)]["kostuem"] = variante == "bindung"
            saisonal = daten.setdefault("festival_kostueme", {})
            saisonal.pop(str(typ), None)
            if variante.startswith("festival_"):
                saisonal[str(typ)] = variante
        self.transaktion(aenderung)
        return True

    def kostuem_wechseln(self, typ: int) -> bool:
        if not kostuem_verfuegbar(self.daten, typ, "fest"):
            return False
        return self.kostuem_waehlen(typ, "standard" if aktives_kostuem(self.daten, typ) == "fest" else "fest")

    def bindung_abschliessen(self, typ: int, index: int, antwort: int) -> bool:
        """Speichert genau eine verfügbare Szene bzw. eine bewusste Pfadwahl.

        Wiederholungen gewähren keinen Fortschritt und verbrauchen niemals
        Währungen, Stadtressourcen, Kampagnen-XP oder Spielzüge.
        """
        if not begegnung_aenderbar(self.daten, typ, index, antwort):
            return False
        self.transaktion(lambda d: begegnung_abschliessen(d, typ, index, antwort))
        return True

    def bindung_kostuem_wechseln(self, typ: int) -> bool:
        """Schaltet das Bindungskostüm atomar nur nach Freischaltung um."""
        if not kostuem_frei(self.daten, typ):
            return False
        return self.kostuem_waehlen(typ, "standard" if kostuem_aktiv(self.daten, typ) else "bindung")

    def atelier_speichern(self, konfiguration):
        sauber=pruefe_atelier(konfiguration)
        self.transaktion(lambda d:d.update(atelier=sauber))

    def zusatz_abschluss(self, schluessel, punkte, gewonnen, saison="") -> int:
        """Eigene Rekorde; einmalige Etappenprämien, keinerlei Kampagnenfortschritt."""
        if schluessel not in ("endlos","atelier",*FESTIVAL_REKORDE):
            raise ValueError("Ungültiger Rekord")
        stufe = next((n for n in range(1,FESTIVAL_STUFEN+1)
                     if saison in SAISONEN and schluessel==festival_rekord_schluessel(saison,n)),None)
        # Aus gesperrten Etappen dürfen weder Rekorde noch Prämien stammen.
        if schluessel in FESTIVAL_REKORDE and (stufe is None or not festival_freigeschaltet(self.daten,saison,stufe)):
            return 0
        bonus=0
        def aenderung(daten):
            nonlocal bonus
            daten["zusatzrekorde"][schluessel]=max(min(10**12,max(0,int(punkte))),daten["zusatzrekorde"].get(schluessel,0))
            if schluessel=="endlos" and gueltiger_name(daten["spielername"]):
                name=daten["spielername"]
                e=next((x for x in daten["endlos_bestenliste"] if x["name"].casefold()==name.casefold()),None)
                wert=min(10**12,max(0,int(punkte)))
                if e is None:daten["endlos_bestenliste"].append({"name":name,"punkte":wert})
                elif wert>e["punkte"]:e.update(name=name,punkte=wert)
                daten["endlos_bestenliste"].sort(key=lambda x:x["punkte"],reverse=True)
                daten["endlos_bestenliste"]=daten["endlos_bestenliste"][:1000]
            if gewonnen and stufe is not None and stufe == festival_fortschritt(daten,saison)+1:
                daten["festival_belohnt"].append(festival_marker(saison,stufe))
                bonus=FESTIVAL_PRAEMIEN[stufe-1];daten["muenzen"]+=bonus
        self.transaktion(aenderung)
        return bonus
