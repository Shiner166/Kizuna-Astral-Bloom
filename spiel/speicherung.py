"""Versionierter, atomarer lokaler Spielstand ohne Netzwerkzugriff."""

from contextlib import contextmanager
from copy import deepcopy
import hashlib
import json
import logging
import os
import re
from pathlib import Path
import tempfile
from typing import Any, Callable
from spiel.fortschritt import TAGESZIELE, tagesstand, leere_tagesmissionen
from spiel.spielmodi import (pruefe_atelier, standard_atelier, SAISONEN, FESTIVAL_REKORDE,
    FESTIVAL_PRAEMIEN, FESTIVAL_STUFEN, festival_marker, festival_fortschritt,
    festival_freigeschaltet, festival_rekord_schluessel)
from spiel.ausbau import (standard_stadt,standard_talente,validiere_stadt,validiere_talente,
    stadt_bauen,talent_lernen,ressourcen_belohnung,ressourcen_gutschreiben,kampagnenboni,
    GEBAEUDE, MAX_STUFE, RESSOURCEN, stadt_kosten)

from spiel.bindungen import (standard_bindungen, validiere_bindungen,
    begegnung_aenderbar, begegnung_abschliessen, kostuem_frei, kostuem_aktiv,
    aktives_kostuem, kostuem_verfuegbar)

from spiel.expeditionen import (standard_expeditionen, validiere_expeditionen,
    expedition_status, expedition_finden, expedition_bereit, expedition_voranschreiten,
    expedition_starten, expedition_abbrechen, expedition_abholen, Expeditionsfund)

LOGGER = logging.getLogger(__name__)
VERSION_SPIELSTAND = 1
POWERUPS = ("hammer", "zeitkristall", "sternenwirbel", "astralsegen")
_PROFIL_VERSION = 1
_GEMEINSAME_BESTENLISTEN = ("rangliste", "endlos_bestenliste")


def standard_spielstand() -> dict[str, Any]:
    """Erstellt einen neuen lokalen Spielstand mit dem Startguthaben."""
    return {
        "version": VERSION_SPIELSTAND,
        "sprache": "en",
        "spielername": "",
        "entwicklerprofil": False,
        "entwickler_designs": False,
        "entwickler_story": False,
        "rangliste": [],
        "avatar": 0,
        "kostueme": [],
        "bindungen": standard_bindungen(),
        "expeditionen": standard_expeditionen(),
        "zusatzrekorde": {},
        "endlos_bestenliste": [],
        "festival_belohnt": [],
        "festival_kostueme": {},
        "atelier": standard_atelier(),
        "figuren_xp": {str(i):0 for i in range(7)},
        "stadt": standard_stadt(),
        "talente": standard_talente(),
        "boss_tutorial_gesehen": False,
        "einstieg_abgeschlossen": False,
        "expedition_tutorial_gesehen": False,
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
            "stimme_0": "standard",
            "stimme_2": "standard",
            "vollbild": False,
            "reduzierte_bewegung": False,
            "haven_tageszeit": "auto",
            "haven_atmosphaere": True,
            "cinematic_ultimate": "voll",
            "aoi_kino_stil": "2_5d",
        },
    }


def gueltiger_name(name: object) -> bool:
    """Lokaler Anzeigename, kein Login und keine persönlichen Daten erforderlich."""
    return (isinstance(name, str) and 1 <= len(name.strip()) <= 20
            and all(c.isalnum() or c in " _-" for c in name.strip()))


def _profilschluessel(name: object) -> str:
    return name.strip().casefold() if gueltiger_name(name) else ""


def _profil_ohne_bestenlisten(daten: dict[str, Any]) -> dict[str, Any]:
    """Ein Profil enthält niemals eine eigene Kopie der gemeinsamen Rekorde."""
    return {k: deepcopy(v) for k, v in daten.items() if k not in _GEMEINSAME_BESTENLISTEN
            and k not in ("profile", "profil_version")}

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
        self._profil_wiederholungsbelohnungen: dict[str, set[int]] = {}
        # Die aktive Figur bleibt wie bisher in .daten; nur inaktive Profile
        # sind intern getrennt abgelegt und mit derselben Datei transaktional.
        self._profile: dict[str, dict[str, Any]] = {}
        self.letzte_ressourcen={}
        self._dateistand: bytes | None = None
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
        # Voice-Varianten sind eindeutige lokale Werte, keine Dateipfade.
        for stimme in ("stimme_0", "stimme_2"):
            if standard["einstellungen"][stimme] not in ("standard", "a", "b"):
                standard["einstellungen"][stimme] = "standard"
        if standard["einstellungen"]["cinematic_ultimate"] not in ("voll", "kurz", "sofort"):
            standard["einstellungen"]["cinematic_ultimate"] = "voll"
        if standard["einstellungen"]["haven_tageszeit"] not in ("auto", "tag", "abend", "nacht", "morgen"):
            standard["einstellungen"]["haven_tageszeit"] = "auto"
        if type(standard["einstellungen"]["haven_atmosphaere"]) is not bool:
            standard["einstellungen"]["haven_atmosphaere"] = True
        # 10.9: Die alte 2D-Optik ist entfallen. Feld für alte Saves erhalten.
        standard["einstellungen"]["aoi_kino_stil"] = "2_5d"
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
        # Absichtlich dauerhafte, unabhängige Entwickler-Kennzeichen.
        standard["entwicklerprofil"] = daten.get("entwicklerprofil") is True
        standard["entwickler_designs"] = (standard["entwicklerprofil"] and daten.get("entwickler_designs") is True)
        standard["entwickler_story"] = (standard["entwicklerprofil"] and daten.get("entwickler_story") is True)
        rangliste = daten.get("rangliste",[])
        if isinstance(rangliste,list):
            beste = {}
            for eintrag in rangliste[:1000]:
                if not isinstance(eintrag,dict):
                    continue
                name=eintrag.get("name")
                level=eintrag.get("level")
                punkte=eintrag.get("punkte")
                sterne=eintrag.get("sterne")
                if gueltiger_name(name) and type(level) is int and 1<=level<=20 and type(punkte) is int and punkte>=0 and type(sterne) is int and 0<=sterne<=3:
                    schluessel = (_profilschluessel(name), level)
                    alt = beste.get(schluessel)
                    if alt is None or (punkte, sterne) > (alt["punkte"], alt["sterne"]):
                        beste[schluessel] = {"name":name.strip(),"level":level,"punkte":punkte,"sterne":sterne}
            standard["rangliste"] = sorted(beste.values(),key=lambda e:(e["punkte"],e["sterne"]),reverse=True)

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
            standard["kostueme"]=sorted({typ for typ in kostueme if type(typ) is int and 0<=typ<7 and kostuem_verfuegbar(standard, typ, "fest")})
        # Optionaler neuer Bereich: bestehende Version-1-Speicherstände
        # bleiben lesbar und behalten alle Kampagnen- und Wirtschaftsstände.
        standard["bindungen"] = validiere_bindungen(daten.get("bindungen"))
        # Im Dev-Profil kann ein Bindungskostüm gewählt sein, ohne die
        # Begegnungs-Antworten oder die Bindungsstufe zu fälschen.
        bindungen_roh = daten.get("bindungen", {})
        if standard["entwickler_designs"] and isinstance(bindungen_roh, dict):
            for key, bindung in standard["bindungen"].items():
                roh = bindungen_roh.get(key)
                if isinstance(roh, dict):
                    bindung["kostuem"] = roh.get("kostuem") is True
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
            beste = {}
            for e in endlos[:1000]:
                if isinstance(e,dict) and gueltiger_name(e.get("name")) and type(e.get("punkte")) is int and 0<=e["punkte"]<=10**12:
                    schluessel = _profilschluessel(e["name"])
                    if schluessel not in beste or e["punkte"] > beste[schluessel]["punkte"]:
                        beste[schluessel] = {"name":e["name"].strip(),"punkte":e["punkte"]}
            standard["endlos_bestenliste"] = sorted(beste.values(),key=lambda e:e["punkte"],reverse=True)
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
        standard["expeditionen"] = validiere_expeditionen(daten.get("expeditionen"), standard["freigeschaltet"])
        # Nur bei alten Dateien ohne neues Flag ableiten. Ein frisches Profil
        # oder absichtlich noch nicht bestätigtes Tutorial bleibt offen.
        standard["einstieg_abgeschlossen"] = (daten.get("einstieg_abgeschlossen") is True
            if "einstieg_abgeschlossen" in daten else bool(standard["freigeschaltet"]>1
                or standard["abgeschlossen"] or standard["bestwerte"] or standard["sterne"]))
        standard["expedition_tutorial_gesehen"] = (daten.get("expedition_tutorial_gesehen") is True
            if "expedition_tutorial_gesehen" in daten else bool(standard["expeditionen"]["aktiv"]
                or standard["expeditionen"]["andenken"]))
        standard["muenzen"] = daten["muenzen"]
        return standard

    @classmethod
    def _validiere_datei(cls, roh: Any) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
        """Das alte Einzelprofil und neue Mehrprofil-Snapshots gleich lesen.

        Bei beschädigter Profilstruktur wird die gesamte Sicherung verwendet,
        statt unbemerkt ein einzelnes Profil beim nächsten Schreiben zu löschen.
        """
        aktiv = cls._validiere(roh)
        profile = {}
        if "profile" in roh or "profil_version" in roh:
            if roh.get("profil_version") != _PROFIL_VERSION or not isinstance(roh.get("profile"), dict):
                raise ValueError("Ungültiger lokaler Profilbereich.")
            for schluessel, wert in roh["profile"].items():
                profil = cls._validiere(wert)
                key = _profilschluessel(profil["spielername"])
                if not key or schluessel != key or key == _profilschluessel(aktiv["spielername"]) or key in profile:
                    raise ValueError("Ungültige oder doppelte lokale Profil-ID.")
                profile[key] = _profil_ohne_bestenlisten(profil)
        cls._entwickler_rekorde_entfernen(aktiv, profile)
        return aktiv, profile

    @property
    def _archivpfad(self) -> Path:
        # Alte Einzelprofil-Versionen kennen diese zusätzliche, unabhängige
        # Sicherung nicht und können sie beim Speichern nicht überschreiben.
        return self.pfad.with_suffix(".profile.json")

    def _fingerabdruck(self) -> bytes | None:
        try:
            return hashlib.sha256(self.pfad.read_bytes()).digest()
        except FileNotFoundError:
            return None

    @contextmanager
    def _schreibsperre(self):
        """Prozessübergreifende, nicht blockierende Sperre für den Commit.

        Das Betriebssystem gibt sie auch bei einem Absturz frei. Die kleine
        Lockdatei selbst bleibt bewusst bestehen (keine Lösch-/Öffnungsrace).
        Alte Programmversionen respektieren die Sperre nicht; der zusätzliche
        Fingerabdruck und das unabhängige Archiv schützen gegen deren Änderungen.
        """
        self.pfad.parent.mkdir(parents=True, exist_ok=True)
        with self.pfad.with_suffix(".lock").open("a+b") as sperre:
            if os.name == "nt":
                import msvcrt
                sperre.seek(0, os.SEEK_END)
                if sperre.tell() == 0:
                    sperre.write(b"0")
                    sperre.flush()
                sperre.seek(0)
                msvcrt.locking(sperre.fileno(), msvcrt.LK_NBLCK, 1)
                try:
                    yield
                finally:
                    sperre.seek(0)
                    msvcrt.locking(sperre.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(sperre.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                try:
                    yield
                finally:
                    fcntl.flock(sperre.fileno(), fcntl.LOCK_UN)

    @staticmethod
    def _entwickler_namen(aktiv, profile):
        return {_profilschluessel(p.get("spielername"))
                for p in (aktiv, *profile.values())
                if p.get("entwicklerprofil") is True and gueltiger_name(p.get("spielername"))}

    @classmethod
    def _entwickler_rekorde_entfernen(cls, aktiv, profile, weitere=()):
        """Beide regulären Bestenlisten bleiben frei von Entwicklerständen.

        Sicherungen können alte Ranglisteneinträge enthalten. Nach jeder
        Übernahme auch die ausgeschlossenen alten Namen prüfen.
        """
        ausgeschlossen = cls._entwickler_namen(aktiv, profile) | set(weitere)
        for k in _GEMEINSAME_BESTENLISTEN:
            aktiv[k] = [e for e in aktiv[k]
                        if _profilschluessel(e["name"]) not in ausgeschlossen]

    @staticmethod
    def _ergaenze_rekorde(ziel, quelle):
        """Fehlende gemeinsame Bestwerte aus gültigen Sicherungen übernehmen."""
        for k in _GEMEINSAME_BESTENLISTEN:
            kampagne = k == "rangliste"
            def ident(e):
                return (_profilschluessel(e["name"]), e["level"] if kampagne else 0)
            def wert(e):
                return (e["punkte"], e.get("sterne", 0))
            beste = {ident(e): e for e in ziel[k]}
            for e in quelle[k]:
                key = ident(e)
                if key not in beste or wert(e) > wert(beste[key]):
                    beste[key] = deepcopy(e)
            ziel[k] = sorted(beste.values(), key=wert, reverse=True)[:1000]

    def _lese_bestand(self):
        """Hauptdatei bevorzugen, fehlende Namen aus echten Snapshots retten.

        Währungen, Inventar und andere private Werte werden NICHT anhand
        vermuteten Fortschritts vermischt. Ein bereits vorhandener Name in
        der gültigen Hauptdatei bleibt immer maßgeblich; nur fehlende IDs
        stammen unverändert aus Sicherungen. Ranglisten sind separat global.
        """
        kandidaten = []
        fingerabdruck = None
        vorhanden = False
        for quelle in (self.pfad, self._archivpfad, self.pfad.with_suffix(".bak")):
            try:
                roh = quelle.read_bytes()
                vorhanden = True
                if quelle == self.pfad:
                    fingerabdruck = hashlib.sha256(roh).digest()
                daten, profile = self._validiere_datei(json.loads(roh.decode("utf-8-sig")))
                kandidaten.append((quelle, daten, profile))
            except FileNotFoundError:
                continue
            except (OSError, UnicodeError, json.JSONDecodeError, ValueError, TypeError) as fehler:
                vorhanden = True
                LOGGER.warning("Spielstandquelle %s unlesbar: %s", quelle, fehler)
        if not kandidaten:
            return standard_spielstand(), {}, ("save_corrupt" if vorhanden else None), fingerabdruck
        # Die Dev-Markierung kann nicht durch einen älteren Ranglisten-
        # Snapshot verlorengehen; private Fortschritte bleiben sonst unvermischt.
        entwickler_namen=set().union(*(self._entwickler_namen(d,p) for _,d,p in kandidaten))
        quelle, daten, profile = kandidaten[0]
        wiederhergestellt = quelle != self.pfad
        aktiv_key = _profilschluessel(daten["spielername"])
        for _, sicherung, weitere_profile in kandidaten[1:]:
            alt_key = _profilschluessel(sicherung["spielername"])
            if alt_key:
                weitere_profile[alt_key] = _profil_ohne_bestenlisten(sicherung)
            for key, profil in weitere_profile.items():
                if key != aktiv_key and key not in profile:
                    profile[key] = deepcopy(profil)
                    wiederhergestellt = True
            self._ergaenze_rekorde(daten, sicherung)
        for profil in (daten, *profile.values()):
            if _profilschluessel(profil["spielername"]) in entwickler_namen:
                profil["entwicklerprofil"] = True
        self._entwickler_rekorde_entfernen(daten, profile, entwickler_namen)
        if wiederhergestellt:
            LOGGER.warning("Spielstand/fehlende lokale Profile aus gültiger Sicherung wiederhergestellt.")
        return daten, profile, ("save_recovered" if wiederhergestellt else None), fingerabdruck

    def lade(self) -> None:
        self.daten, self._profile, self.warnung, self._dateistand = self._lese_bestand()

    def _dateidaten(self, aktiv: dict[str, Any], profile: dict[str, dict[str, Any]]) -> dict[str, Any]:
        # Die Top-Level-Felder sind weiterhin der aktuell ausgewählte
        # Spielstand. Ein JSON-Replace schreibt aktive Daten, alle inaktiven
        # Profile und beide gemeinsamen Bestenlisten in EINER Transaktion.
        return {**aktiv, "profil_version": _PROFIL_VERSION, "profile": profile}

    def _atomare_kopie(self, inhalt: bytes, ziel: Path) -> None:
        """Kopie mit vollständigem Flush vor der atomaren Veröffentlichung."""
        temp = None
        try:
            with tempfile.NamedTemporaryFile(dir=self.pfad.parent,
                                             prefix=".sicherung-", suffix=".tmp",
                                             delete=False) as datei:
                temp = Path(datei.name)
                datei.write(inhalt)
                datei.flush()
                os.fsync(datei.fileno())
            os.replace(temp, ziel)
        finally:
            if temp is not None:
                temp.unlink(missing_ok=True)

    def _commit(self, daten, erwarteter_stand):
        # Auch eine ältere, nicht sperrende Instanz darf nicht zwischen
        # Lesen und Veröffentlichen unbemerkt einen neuen Stand einschieben.
        self._commit_erwartung = erwarteter_stand
        try:
            self._schreibe(daten)
        finally:
            del self._commit_erwartung

    def _schreibe(self, daten: dict[str, Any]) -> None:
        self.pfad.parent.mkdir(parents=True, exist_ok=True)
        erwarteter_stand = getattr(self, "_commit_erwartung", self._dateistand)
        temp_pfad = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.pfad.parent,
                prefix=".spielstand-", suffix=".tmp", delete=False,
            ) as datei:
                temp_pfad = Path(datei.name)
                json.dump(daten, datei, ensure_ascii=False, indent=2)
                datei.flush()
                os.fsync(datei.fileno())
            # Nur eine tatsächlich gültige Hauptdatei darf die letzte gute
            # .bak ersetzen. Insbesondere keine beschädigten Bytes kopieren.
            try:
                bisherige_bytes = self.pfad.read_bytes()
            except FileNotFoundError:
                bisherige_bytes = None
            bisheriger_stand = (hashlib.sha256(bisherige_bytes).digest()
                                if bisherige_bytes is not None else None)
            if bisheriger_stand != erwarteter_stand:
                raise OSError("Spielstand wurde während des Speicherns geändert. Bitte Profil neu laden.")
            if bisherige_bytes is not None:
                try:
                    self._validiere_datei(json.loads(bisherige_bytes.decode("utf-8-sig")))
                except (UnicodeError, ValueError, TypeError):
                    LOGGER.warning("Defekte Hauptdatei wird nicht in die Sicherung kopiert.")
                else:
                    self._atomare_kopie(bisherige_bytes, self.pfad.with_suffix(".bak"))
            neue_bytes = temp_pfad.read_bytes()
            if self._fingerabdruck() != erwarteter_stand:
                raise OSError("Spielstand wurde während des Speicherns geändert. Bitte Profil neu laden.")
            neuer_stand = hashlib.sha256(neue_bytes).digest()
            os.replace(temp_pfad, self.pfad)
            self._dateistand = neuer_stand
            # Die Hauptdatei ist nun erfolgreich veröffentlicht. Auch die
            # unabhängige Kopie wird atomar geschrieben; ein Fehler dabei
            # bedeutet NICHT, dass der gerade erfolgte Commit gescheitert ist.
            try:
                self._atomare_kopie(neue_bytes, self._archivpfad)
            except OSError:
                LOGGER.exception("Zusätzliches Profilarchiv konnte nicht aktualisiert werden.")
        finally:
            if temp_pfad is not None:
                temp_pfad.unlink(missing_ok=True)

    def transaktion(self, aenderung: Callable[[dict[str, Any]], None]) -> None:
        """Speichert aktive Profildaten und gemeinsame Rekorde atomar.

        Ein alter Prozess darf seinen RAM-Stand nicht über neuere Profile
        schreiben. Nach einem Konflikt ist eine erneute Profilwahl möglich.
        """
        with self._schreibsperre():
            if self._fingerabdruck() != self._dateistand:
                raise OSError("Spielstand wurde von einer anderen Spielinstanz geändert. Bitte Profil neu laden.")
            neu = deepcopy(self.daten)
            aenderung(neu)
            self._entwickler_rekorde_entfernen(neu, self._profile)
            self._commit(self._dateidaten(neu, self._profile), self._dateistand)
            self.daten = neu
            self.warnung = None

    def profil_namen(self) -> tuple[str, ...]:
        """Anzeigenamen der lokalen Profile, nicht die Namen alter Ranglistenzeilen."""
        namen = [p["spielername"] for p in self._profile.values()]
        if gueltiger_name(self.daten["spielername"]):
            namen.append(self.daten["spielername"])
        return tuple(sorted(namen,key=str.casefold))

    def profil_vorhanden(self, name: str) -> bool:
        key = _profilschluessel(name)
        return bool(key and (key == _profilschluessel(self.daten["spielername"]) or key in self._profile))

    def profil_laden(self, name: str, sprache: str | None = None) -> bool:
        """Wechselt zu einem vorhandenen oder neuen lokalen Profil.

        Rückgabe True: Profil existierte, False: neu angelegt. Eine neue
        Namensvariante mit anderer Großschreibung ist dasselbe Profil.
        Gemeinsame Bestenlisten und Altprofil werden atomar erhalten.
        """
        if not gueltiger_name(name):
            raise ValueError("Ungültiger Spielername.")
        if sprache not in (None, "de", "en"):
            raise ValueError("Ungültige Profilsprache.")
        name = name.strip()
        ziel_key = _profilschluessel(name)
        sitzungs_key = _profilschluessel(self.daten["spielername"])
        with self._schreibsperre():
            # Beim bewussten Wechsel immer den neuesten Festplattenbestand
            # verwenden, falls inzwischen ein anderes Fenster gespeichert hat.
            # RAM erst nach erfolgreichem Commit wechseln.
            aktuelle_daten, aktuelle_profile = self.daten, self._profile
            erwarteter_stand = self._dateistand
            if self._fingerabdruck() != self._dateistand:
                aktuelle_daten, aktuelle_profile, warnung, erwarteter_stand = self._lese_bestand()
                if warnung == "save_corrupt":
                    raise OSError("Geänderter Spielstand ist nicht lesbar; bisheriges Profil bleibt erhalten.")
                if not _profilschluessel(aktuelle_daten["spielername"]) and not aktuelle_profile and sitzungs_key:
                    raise OSError("Der bisherige Spielstand wurde entfernt. Bitte Sicherung wiederherstellen.")
            alt_key = _profilschluessel(aktuelle_daten["spielername"])
            profile = deepcopy(aktuelle_profile)
            vorhanden = ziel_key == alt_key or ziel_key in profile
            if ziel_key == alt_key:
                neu = deepcopy(aktuelle_daten)
            elif ziel_key in profile:
                neu = profile.pop(ziel_key)
            elif not alt_key and not profile:
                # Frühe Versionen konnten unbenannte Fortschritte enthalten.
                neu = deepcopy(aktuelle_daten)
                if sprache is not None or neu["sprache"] not in ("en", "de"):
                    neu["sprache"] = sprache or "en"
            else:
                neu = standard_spielstand()
                neu["sprache"] = sprache or "en"
            if alt_key and alt_key != ziel_key:
                profile[alt_key] = _profil_ohne_bestenlisten(aktuelle_daten)
            neu["spielername"] = name
            for k in _GEMEINSAME_BESTENLISTEN:
                neu[k] = deepcopy(aktuelle_daten[k])
                for eintrag in neu[k]:
                    if _profilschluessel(eintrag.get("name")) == ziel_key:
                        eintrag["name"] = name
            self._entwickler_rekorde_entfernen(neu, profile)
            self._commit(self._dateidaten(neu, profile), erwarteter_stand)
            self._profile = profile
            self.daten = neu
            self.warnung = None
        alt_key = sitzungs_key
        if alt_key != ziel_key:
            if alt_key:
                self._profil_wiederholungsbelohnungen[alt_key] = set(self._wiederholungsbelohnungen)
                self._wiederholungsbelohnungen = set(self._profil_wiederholungsbelohnungen.get(ziel_key, ()))
            else:
                self._wiederholungsbelohnungen = set(self._wiederholungsbelohnungen)
            self.letzte_ressourcen = {}
        return vorhanden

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
        if schluessel in ("stimme_0", "stimme_2") and wert not in ("standard", "a", "b"):
            raise ValueError(f"Ungültige Stimmvariante: {wert!r}")
        if schluessel == "cinematic_ultimate" and wert not in ("voll", "kurz", "sofort"):
            raise ValueError(f"Ungültiger Kinomodus: {wert!r}")
        if schluessel == "haven_tageszeit" and wert not in ("auto", "tag", "abend", "nacht", "morgen"):
            raise ValueError(f"Ungültige Haven-Tageszeit: {wert!r}")
        if schluessel == "haven_atmosphaere" and type(wert) is not bool:
            raise ValueError(f"Ungültige Haven-Atmosphäre: {wert!r}")
        if schluessel == "aoi_kino_stil" and wert != "2_5d":
            raise ValueError(f"Ungültiger Aoi-Kinostil: {wert!r}")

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
        self.profil_laden(name)

    def entwickler_aktion(self, aktion: str) -> bool:
        """Optionale, dauerhafte Testfreigaben im aktiven lokalen Profil.

        Keine vorgetäuschten Siege, XP, gelesenen Story-Szenen, Bindungen
        oder Festivals. Die Level-Freigabe öffnet zusätzlich das Story-Archiv
        und die narrativen Erinnerungen über ein eigenes Kennzeichen.
        Die Ansicht schützt versehentliche Aufrufe mit Passwort
        und Bestätigung. Das Profil wird bei Teständerungen permanent aus
        den öffentlichen lokalen Bestenlisten entfernt.
        """
        if aktion not in ("designs", "material", "ausbau", "level"):
            raise ValueError("Unbekannte Entwickleraktion.")
        if not gueltiger_name(self.daten.get("spielername")):
            return False

        def aenderung(daten):
            daten["entwicklerprofil"] = True
            if aktion == "designs":
                daten["entwickler_designs"] = True
            elif aktion == "level":
                daten["freigeschaltet"] = max(20, daten["freigeschaltet"])
                # Auch alle Erzählsequenzen testen, ohne einen einzigen
                # Kampagnensieg oder bereits gelesene Dialoge zu behaupten.
                daten["entwickler_story"] = True
            else:
                stadt = daten["stadt"]
                bedarf = dict.fromkeys(RESSOURCEN, 0)
                for gebaeude in GEBAEUDE:
                    for stufe in range(stadt["gebaeude"][gebaeude], MAX_STUFE):
                        for res, anzahl in stadt_kosten(gebaeude, stufe).items():
                            bedarf[res] += anzahl
                # Keine Material-Vervielfachung beim wiederholten Drücken:
                # vorhandenes Material deckt den Bedarf zuerst ab.
                for res, anzahl in bedarf.items():
                    stadt["ressourcen"][res] = max(stadt["ressourcen"][res], anzahl)
                if aktion == "ausbau":
                    # Originale Kosten und Rathausregel nutzen. Rathaus steht
                    # als erstes in der fest definierten GEBAEUDE-Reihenfolge.
                    for gebaeude in GEBAEUDE:
                        while stadt["gebaeude"][gebaeude] < MAX_STUFE:
                            if not stadt_bauen(stadt, gebaeude):
                                raise ValueError("Entwicklerausbau fehlgeschlagen.")
        self.transaktion(aenderung)
        return True

    def avatar_waehlen(self, typ: int) -> None:
        if type(typ) is not int or not 0<=typ<7:
            raise ValueError("Ungültiger Avatar.")
        self.transaktion(lambda daten:daten.update(avatar=typ))

    def level_abgeschlossen(self, nummer: int, punkte: int, sterne: int,
                            figuren: dict[int,int] | None = None, kraefte: int = 0) -> int:
        """Schaltet Folgestufen frei und vergibt Erst- oder Sitzungsbelohnungen."""
        if not 1 <= nummer <= 20 or punkte < 0 or not 0 <= sterne <= 3:
            raise ValueError("Ungueltige Levelabschlussdaten.")
        # Nur ein echter freigeschalteter Kampagnensieg mit mindestens einem
        # Stern zählt. Die Anwendung ruft den Abschluss pro Partie einmal auf.
        expedition_sieg = (type(nummer) is int and nummer <= self.daten["freigeschaltet"]
                           and type(sterne) is int and 1 <= sterne <= 3)
        wiederholt = nummer in self.daten["abgeschlossen"]
        belohnung = 20 if wiederholt else 100
        if wiederholt and nummer in self._wiederholungsbelohnungen:
            belohnung = 0

        bonus=kampagnenboni(self.daten)
        belohnung=belohnung*(100+bonus["muenzen"])//100
        ressourcen=ressourcen_belohnung(nummer,sterne,wiederholt,bonus["ressourcen"])

        def aenderung(daten: dict[str, Any]) -> None:
            nonlocal belohnung
            if expedition_sieg:
                expedition_voranschreiten(daten)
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
            if gueltiger_name(name) and not daten["entwicklerprofil"]:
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

    def expedition_starten(self, typ: int, route: str) -> bool:
        """Belegt höchstens einen freien Auftrag pro Gefährte; atomar gespeichert."""
        if expedition_status(self.daten, typ, route) != "starten":
            return False
        self.transaktion(lambda d: expedition_starten(d, typ, route))
        return True

    def expedition_abbrechen(self, typ: int) -> bool:
        """Entfernt einen Auftrag ohne Ressourcen oder Andenken gutzuschreiben."""
        if expedition_finden(self.daten, typ) is None:
            return False
        self.transaktion(lambda d: expedition_abbrechen(d, typ))
        return True

    def expedition_abholen(self, typ: int) -> Expeditionsfund | None:
        """Gutschrift, Andenken und Entfernen des Auftrags sind eine Transaktion."""
        if not expedition_bereit(self.daten, typ):
            return None
        fund = None
        def aenderung(daten):
            nonlocal fund
            fund = expedition_abholen(daten, typ)
        self.transaktion(aenderung)
        return fund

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

    def einstieg_abschliessen(self) -> None:
        if not self.daten["einstieg_abgeschlossen"]:
            self.transaktion(lambda d:d.update(einstieg_abgeschlossen=True))

    def expedition_tutorial_abschliessen(self) -> None:
        if not self.daten["expedition_tutorial_gesehen"]:
            self.transaktion(lambda d:d.update(expedition_tutorial_gesehen=True))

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
            if schluessel=="endlos" and gueltiger_name(daten["spielername"]) and not daten["entwicklerprofil"]:
                name=daten["spielername"]
                e=next((x for x in daten["endlos_bestenliste"] if x["name"].casefold()==name.casefold()),None)
                wert=min(10**12,max(0,int(punkte)))
                if e is None:daten["endlos_bestenliste"].append({"name":name,"punkte":wert})
                elif wert>e["punkte"]:e.update(name=name,punkte=wert)
                daten["endlos_bestenliste"].sort(key=lambda x:x["punkte"],reverse=True)
                daten["endlos_bestenliste"]=daten["endlos_bestenliste"][:1000]
            # Auch ein erneuter gültiger Festivalsieg mit schon erhaltener
            # Einmalprämie zählt zur Expeditionsdauer, nicht aber andere Modi.
            if gewonnen is True and stufe is not None:
                expedition_voranschreiten(daten)
            if gewonnen and stufe is not None and stufe == festival_fortschritt(daten,saison)+1:
                daten["festival_belohnt"].append(festival_marker(saison,stufe))
                bonus=FESTIVAL_PRAEMIEN[stufe-1];daten["muenzen"]+=bonus
        self.transaktion(aenderung)
        return bonus
