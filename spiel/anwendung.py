"""Pygame-Einstieg, Menues und Eingabe fuer Kizuna: Astral Bloom."""

import logging
from logging.handlers import RotatingFileHandler
import math
import os
from pathlib import Path
import pygame

from spiel.audio import Audio, STARTWELT
from spiel.weltoberflaeche import (MENUE_TASTEN, LEVEL_TASTEN, SAMMEL_TASTEN, SAMMLUNG_AVATAR, ZURUECK, INTRO_OK, MUSIK_TASTE, MUSIK_ZEILEN, MUSIK_WELTEN, WELTTHEMEN, zeichne_soundtrack, zeichne_hauptmenue, zeichne_weltkarte, zeichne_sammlung, zeichne_missionen, zeichne_intro)
from spiel.effekte import Bildschirmeffekte, PRIORITAET, spezialteilnehmer
from spiel.animationen import Animationsschritt, stand, hindernisse_kopieren
from spiel.konfiguration import FORTSETZEN_AKTIV
from spiel.darstellung import (
    BREITE,
    CYAN,
    DUNKEL,
    FARBEN_FIGUREN,
    GOLD,
    HOEHE,
    NACHT,
    TUERKIS,
    WEISS,
    Darstellung,
)
from spiel.level import Level, lade_kampagne
from spiel.spielmodi import zusatzlevel, rekord_schluessel, standard_atelier, SAISONEN
from spiel.atelieroberflaeche import (MODUS_TASTEN,FEST_TASTEN,TEAM_TASTE,ATELIER_BRETT,ATELIER_OPTIONS,
    ATELIER_WERTE,ATELIER_SAVE,ATELIER_TEST,ATELIER_CLEAR,STORY_TASTE,STORY_OK,KOSTUEM_TASTE,ENDLOS_WELT,ENDLOS_LISTE,
    zeichne_modi,zeichne_feste,zeichne_atelier,zeichne_teams,zeichne_story,zeichne_endlosliste)
from copy import deepcopy
from spiel.ressourcen import pfad_zu_ressource
from spiel.speicherung import POWERUPS, Speicherung, gueltiger_name
from spiel.sprache import Sprache
from spiel.narrativ import NarrativOberflaeche
from spiel.spielfeld import SPIELFELD_GROESSE
from spiel.spielzustand import Spielzustand
from spiel.ausbau import kampagnenboni, GEBAEUDE, TALENTE, bau_status, talent_status
from spiel.ausbauoberflaeche import (STADT_FELDER,STADT_BAU,TALENT_TASTE,TALENT_KARTEN,TALENT_LINKS,TALENT_RECHTS,BT_SKIP,BT_NEXT,BT_WAHL,BT_AKADEMIE,STADT_BEGEGNUNGEN,zeichne_stadt,zeichne_talente,zeichne_boss_tutorial,zeichne_cutins,ressourcenleiste,CUTIN_DAUER)

LOGGER = logging.getLogger(__name__)
TILE = 64
STANDARD_FENSTER = (1536, 864)
SPRACHE_TASTE = pygame.Rect(1110, 30, 124, 42)
PROFIL_TASTE = pygame.Rect(765, 30, 320, 42)
PROFIL_OK = pygame.Rect(450, 450, 380, 60)
LEVEL_ABSCHLUSS = pygame.Rect(820, 478, 385, 44)
PAUSEN_TASTEN = tuple(pygame.Rect(452, 205+i*65, 376, 51) for i in range(6))
TUTORIAL_SKIP = pygame.Rect(255, 515, 240, 58)
TUTORIAL_AKADEMIE = pygame.Rect(515, 515, 250, 58)
TUTORIAL_OK = pygame.Rect(785, 515, 240, 58)
BRETT_X = 255
BRETT_Y = 108
POWERUP_PREISE = {"hammer": 50, "zeitkristall": 90, "sternenwirbel": 120}
POWERUP_NAMEN = {
    "hammer": "shop.hammer",
    "zeitkristall": "shop.zeitkristall",
    "sternenwirbel": "shop.wirbel",
}
POWERUP_WIRKUNGEN = {
    "hammer": "shop.hammer_wirkung",
    "zeitkristall": "shop.zeit_wirkung",
    "sternenwirbel": "shop.wirbel_wirkung",
}


class Anwendung:
    """Einzelne, zeitbasierte Pygame-Hauptschleife mit skalierbarer Zeichenflaeche."""

    def __init__(self) -> None:
        pygame.mixer.pre_init(44100,-16,2,512)
        pygame.init()
        pygame.display.set_caption("KIZUNA: Astral Bloom – Living Haven, Atlas & Heroes")
        self.speicherung = Speicherung()
        self.vollbild = bool(self.speicherung.daten["einstellungen"]["vollbild"])
        self.fenster = pygame.display.set_mode(
            (0, 0), pygame.FULLSCREEN
        ) if self.vollbild else pygame.display.set_mode(
            self._standard_fenstergroesse(), pygame.RESIZABLE
        )
        self.zeichenflaeche = pygame.Surface((BREITE, HOEHE))
        self.clock = pygame.time.Clock()
        self.darstellung = Darstellung()
        self.bildschirmeffekte = Bildschirmeffekte()
        self.sprache = Sprache(self.speicherung.daten["sprache"] or "en")
        self.audio = Audio()
        self.audio_einstellungen_aktualisieren()
        self.level_liste = lade_kampagne(
            pfad_zu_ressource("daten", "level", "level.json")
        )
        self.screen = "profil"
        self.narrativ = NarrativOberflaeche(self)
        self.akademie = None
        self.name_eingabe = self.speicherung.daten.get("spielername","")
        self.name_fehler = False
        pygame.key.start_text_input()
        self.popup_schritt = None
        self.popup_zeit = 0.0
        self.boss_info=None
        self.boss_info_zeit=0.0
        self.ergebnis_zeit = 0.0
        self.sterne_gezeigt = 0
        self.abbruch_ziel = "beenden"
        self.animationsschritte: list[Animationsschritt] = []
        self.animationszeit = 0.0
        self.letzter_bildschirm = self.screen
        self.uebergangszeit = 0.0
        self.klickpartikel: list[tuple[int,int,float]] = []
        self.aktiv = True
        self.zeit = 0.0
        self.delta = 0.0
        self.fps = 0
        self.fokus = 0
        self.level_fokus = 0
        self.sammlung_fokus = self.speicherung.daten["avatar"]
        self.musik_vorschau = 0
        self.atelier_daten=deepcopy(self.speicherung.daten["atelier"])
        self.modus_fokus=0
        self.endlos_welt=4
        self.reaktion_typ=0
        self.fest_fokus=0
        self.team_zeit=0.0
        self.team_name=""
        self.kapitel_intro = False
        self.gesehene_kapitel = set()
        self.gesehene_hueter=set()
        self.stadt_fokus=0
        self.talent_fokus=0
        self.boss_tutorial_sichtbar=False
        self.boss_tutorial_seite=0
        self.boss_quiz=0
        self.cutin_zeit=0.
        self._animationschritt_gestartet = False
        self._wandel_ausstehend = False
        self.cutin_typ=0
        self.cutin_art="linie_h"
        self.cutin_teilnehmer: tuple[tuple[int,str], ...] = ()
        self.cutin_team = ""
        self.wandel_zeit=0.
        self.ressourcen_belohnung={}
        self.stimmenprobe=0
        self.settings_fokus = 0
        self.level_nummer = 1
        self.spiel: Spielzustand | None = None
        self.auswahl: tuple[int, int] | None = None
        self.hammer_zielauswahl = False
        self.tutorial_sichtbar = False
        self.tutorial_gesehen = False
        self.abschluss_verarbeitet = False
        self.abschluss_belohnung = 0
        self.shop_rueckkehr = "menue"
        self.kauf_auswahl: str | None = None
        self.shop_auswahl = 0
        self.shop_licht = 0.0
        self.shopkeeper_text = "laden.gruss"
        self.status_schluessel: str | None = None
        self.status_werte: dict[str, object] = {}
        self.status_zeit = 0.0
        self.hinweis_zug: tuple[tuple[int, int], tuple[int, int]] | None = None
        self.inaktivitaet = 0.0
        self.letzter_treffer_timer = 0.0
        self.punkte_von = 0
        self.punkte_bis = 0
        self.punkte_animation = 1.0
        self.abbruch_bestaetigen = False
        self.vorheriger_bildschirm = "menue"
        self.maus = (0, 0)
        self.wisch_start: tuple[int,int] | None = None
        if self.speicherung.warnung == "save_recovered":
            self.meldung("status.speicher_repariert")
        elif self.speicherung.warnung == "save_corrupt":
            self.meldung("status.speicher_beschaedigt")

    @staticmethod
    def _standard_fenstergroesse() -> tuple[int,int]:
        """20 Prozent größeres 16:9-Fenster, an den verfügbaren Bildschirm angepasst."""
        try:
            monitor_breite,monitor_hoehe=pygame.display.get_desktop_sizes()[0]
        except (pygame.error,IndexError):
            return STANDARD_FENSTER
        faktor=min(1., max(320,monitor_breite-50)/STANDARD_FENSTER[0],
                   max(240,monitor_hoehe-110)/STANDARD_FENSTER[1])
        return (round(STANDARD_FENSTER[0]*faktor),round(STANDARD_FENSTER[1]*faktor))

    def audio_einstellungen_aktualisieren(self) -> None:
        einstellungen = self.speicherung.daten["einstellungen"]
        self.audio.setze_lautstaerken(
            float(einstellungen["musik"]),
            float(einstellungen["effekte"]),
            bool(einstellungen["stummschaltung"]),
            bool(einstellungen.get("stimmen",True)),
        )

    @property
    def bossarena(self):
        return bool(self.spiel and self.spiel.hueter_max)

    @property
    def brett_x(self):
        return 43 if self.bossarena else BRETT_X

    @property
    def brett_y(self):
        return 120 if self.bossarena else BRETT_Y

    @property
    def abschluss_rechteck(self):
        return pygame.Rect(862,632,372,45) if self.bossarena else LEVEL_ABSCHLUSS

    @property
    def reduziert(self) -> bool:
        return bool(
            self.speicherung.daten["einstellungen"]["reduzierte_bewegung"]
        )

    def uebersetzung(self, schluessel: str, **werte: object) -> str:
        return self.sprache.text(schluessel, **werte)

    def meldung(self, schluessel: str, **werte: object) -> None:
        self.status_schluessel = schluessel
        self.status_werte = werte
        self.status_zeit = 4.0

    def _speichere_einstellung(self, schluessel: str, wert: object) -> None:
        try:
            self.speicherung.speichere_einstellung(schluessel, wert)
        except OSError:
            LOGGER.exception("Einstellung %s konnte nicht gespeichert werden.", schluessel)
            self.meldung("status.speicherfehler")
        self.audio_einstellungen_aktualisieren()

    def _sprache_wechseln(self, sprache: str) -> None:
        self.sprache.setze(sprache)
        try:
            self.speicherung.speichere_sprache(sprache)
        except OSError:
            LOGGER.exception("Sprache konnte nicht gespeichert werden.")
            self.meldung("status.speicherfehler")

    def _profil_bestaetigen(self) -> None:
        if not gueltiger_name(self.name_eingabe):
            self.name_fehler=True
            return
        try:
            self.speicherung.speichere_spielername(self.name_eingabe)
        except OSError:
            self.meldung("status.speicherfehler")
            return
        pygame.key.stop_text_input()
        self.name_fehler=False
        self.screen="menue"

    def _profil_oeffnen(self) -> None:
        self.name_eingabe=self.speicherung.daten.get("spielername","")
        self.name_fehler=False
        self.screen="profil"
        pygame.key.start_text_input()

    def _sprache_taste(self) -> None:
        self.darstellung.taste(self.zeichenflaeche,SPRACHE_TASTE,"",self._hover(SPRACHE_TASTE))
        self.darstellung.flagge(self.zeichenflaeche,pygame.Rect(SPRACHE_TASTE.x+13,SPRACHE_TASTE.y+11,31,20),self.sprache.sprache)
        self.darstellung.text(self.zeichenflaeche,self.sprache.sprache.upper(),(SPRACHE_TASTE.x+83,SPRACHE_TASTE.centery),18,WEISS,True)

    def _abbruch_bestaetigt(self) -> None:
        self.abbruch_bestaetigen=False
        self.audio.stimmen_zuruecksetzen()
        if self.abbruch_ziel=="menue":
            self._animationsfolge_zuruecksetzen()
            self.popup_schritt=None
            self.bildschirmeffekte.zuruecksetzen()
            self.spiel=None
            self.kapitel_intro=False
            self.boss_tutorial_sichtbar=False
            self.tutorial_sichtbar=False
            self.hammer_zielauswahl=False
            self.screen="menue"
            self.fokus=0
        else:
            self.aktiv=False
        self.abbruch_ziel="beenden"

    def _level_abschliessen(self):
        if self.spiel and not self.animation_laeuft and not self.boss_tutorial_sichtbar and not self.kapitel_intro and self.spiel.abschliessen():
            self._verarbeite_abschluss()

    def _level(self, nummer: int) -> Level:
        return self.level_liste[nummer - 1]

    def _starzahl(self, level: Level, punkte: int) -> int:
        return sum(punkte >= schwelle for schwelle in level.sterne)

    def _starte_level(self, nummer: int) -> None:
        if not 1 <= nummer <= 20:
            raise ValueError(f"Ungueltige Levelnummer: {nummer}")
        if nummer > self.speicherung.daten["freigeschaltet"]:
            self.meldung("level.gesperrt")
            return
        self._starte_konfiguration(self._level(nummer))

    def _starte_konfiguration(self, level: Level) -> None:
        self.audio.stimmen_zuruecksetzen()
        self.audio.stimmen_kontext("spiel")
        self._animationsfolge_zuruecksetzen()
        self.bildschirmeffekte.zuruecksetzen()
        self.team_zeit=0.0
        self.team_name=""
        self.popup_schritt = None
        self.popup_zeit = 0.0
        self.boss_info=None
        self.boss_info_zeit=0.0
        self.animationszeit = 0.0
        nummer=level.nummer
        self.level_nummer = nummer
        self.spiel = Spielzustand(level,boni=kampagnenboni(self.speicherung.daten))
        self.ressourcen_belohnung={}
        self.boss_tutorial_sichtbar=level.modus=="kampagne" and nummer==4 and not self.speicherung.daten["boss_tutorial_gesehen"]
        self.boss_tutorial_seite=self.boss_quiz=0
        if level.modus=="endlos": self.spiel.ziel_erreicht=True
        self.audio.setze_welt("boss" if self.spiel.hueter_max else self.spiel.level.hintergrund)
        # Die neuen Story-Szenen liegen außerhalb des laufenden Spielfelds.
        # Der alte Kapitelhinweis dient nur als Ersatz bei fehlenden Story-Daten.
        self.kapitel_intro=False
        if level.modus=="kampagne" and not self.narrativ.szenen:
            kapitel=(nummer-1)//4
            self.kapitel_intro = nummer in (5,9,13,17) and kapitel not in self.gesehene_kapitel and nummer not in self.speicherung.daten["abgeschlossen"]
            if self.kapitel_intro:self.gesehene_kapitel.add(kapitel)
            if self.spiel.hueter_max and nummer not in self.gesehene_hueter:
                self.kapitel_intro=True
                self.gesehene_hueter.add(nummer)
        self.punkte_von = 0
        self.punkte_bis = 0
        self.punkte_animation = 1.0
        self.auswahl = None
        self.hammer_zielauswahl = False
        if hasattr(self, "_keyboard_first"):
            del self._keyboard_first
        self.abschluss_verarbeitet = False
        self.abschluss_belohnung = 0
        self.inaktivitaet = 0.0
        self.hinweis_zug = None
        self.screen = "spiel"
        self.tutorial_sichtbar = level.tutorial
        self.tutorial_gesehen = False
        if self.tutorial_sichtbar:
            legale_zuege = self.spiel.legale_zuege()
            self.hinweis_zug = legale_zuege[0] if legale_zuege else None
        if level.modus=="kampagne":
            self.narrativ.oeffne_fuer(nummer,"vor","spiel")

    def _verarbeite_abschluss(self) -> None:
        if (
            self.spiel is None
            or self.animation_laeuft
            or not self.spiel.beendet
            or self.abschluss_verarbeitet
            or self.boss_info_zeit > 0
            or (self.bildschirmeffekte.aktiv and not self.reduziert)
        ):
            return
        self.abschluss_verarbeitet = True
        if self.spiel.level.modus!="kampagne":
            try:
                self.abschluss_belohnung=self.speicherung.zusatz_abschluss(rekord_schluessel(self.spiel.level),self.spiel.punkte,self.spiel.gewonnen,self.spiel.level.saison)
            except OSError:
                self.meldung("status.speicherfehler")
            self.audio.spiele("sieg" if self.spiel.gewonnen else "niederlage")
            if self.spiel.gewonnen:self.audio.stimme("sieg")
        elif self.spiel.gewonnen:
            sterne = self._starzahl(self.spiel.level, self.spiel.punkte)
            try:
                self.abschluss_belohnung = self.speicherung.level_abgeschlossen(
                    self.level_nummer, self.spiel.punkte, sterne,
                    self.spiel.figuren_treffer, self.spiel.kraefte_aktiviert
                )
                self.ressourcen_belohnung=dict(self.speicherung.letzte_ressourcen)
            except OSError:
                LOGGER.exception("Levelabschluss konnte nicht gespeichert werden.")
                self.meldung("status.speicherfehler")
        else:
            self.audio.spiele("niederlage")
        self.ergebnis_zeit = 0.0
        self.sterne_gezeigt = 0
        self.screen = "ergebnis"
        if self.spiel.level.modus=="kampagne" and self.spiel.gewonnen:
            if not self.narrativ.oeffne_fuer(self.level_nummer,"nach","ergebnis"):
                self.audio.spiele("sieg")
                self.audio.stimme("sieg")

    def _setze_treffer_effekt(self) -> None:
        self.letzter_treffer_timer = 0.4
        self.audio.spiele("treffer")
        if self.spiel is not None and self.spiel.kaskaden > 1:
            self.audio.spiele("spezial")

    def _werte_punkte_animation(self, vorherige_punkte: int) -> None:
        if self.spiel is None:
            return
        self.punkte_von = vorherige_punkte
        self.punkte_bis = self.spiel.punkte
        self.punkte_animation = 0.0

    @property
    def animation_laeuft(self) -> bool:
        """Auch die Vor- und Nachspiele eines Treffers sperren Spielaktionen."""
        ereignis = self.bildschirmeffekte.ereignis
        auslaufende_kraft = not self.reduziert and ereignis is not None and ereignis.art != "kombo"
        return bool(self.animationsschritte or self.cutin_zeit > 0
                    or self.wandel_zeit > 0 or self._wandel_ausstehend or auslaufende_kraft)

    def _animationsfolge_zuruecksetzen(self) -> None:
        self.animationsschritte.clear()
        self.animationszeit = 0.0
        self._animationschritt_gestartet = False
        self._wandel_ausstehend = False
        self.cutin_zeit = self.wandel_zeit = 0.0
        self.cutin_teilnehmer = ()
        self.cutin_team = ""

    def _spezialmotiv(self, schritt: Animationsschritt) -> tuple[str, int]:
        """Wählt dieselbe wichtigste Kraft wie die Bildschirm-VFX."""
        spezial = schritt.spezial_aktiv or schritt.spezial_neu
        position = max(spezial, key=lambda p: PRIORITAET.get(spezial[p], -1))
        typ = next((f.typ for f in schritt.figuren if f.ziel == position), self.reaktion_typ)
        return spezial[position], typ

    @staticmethod
    def _stimme_fuer_treffer(schritt: Animationsschritt) -> str | None:
        """Pro Welle höchstens einen Ruf mit eindeutiger Priorität wählen."""
        if schritt.team:
            return "combo4"
        if schritt.kaskade >= 2:
            return f"combo{min(4, schritt.kaskade)}"
        if schritt.spezial_aktiv or schritt.spezial_neu:
            return "spezial"
        if schritt.kombinationen > 1:
            return "combo2"
        return None

    def _treffer_feedback(self, schritt: Animationsschritt) -> None:
        """Bretttreffer, Spezialeffekt und Klang starten gemeinsam nach dem Cut-in."""
        self.popup_schritt = schritt
        self.popup_zeit = 1.0
        spezial = schritt.spezial_aktiv or schritt.spezial_neu
        ereignis = self.bildschirmeffekte.ereignis
        # Eine gewöhnliche Folgekaskade soll eine noch sichtbare Spezialkraft
        # nicht vorzeitig durch ein neues Bildschirmereignis ersetzen.
        if self.reduziert or spezial or not ereignis or ereignis.art == "kombo":
            self.bildschirmeffekte.starte(schritt, self.reduziert)
        if spezial:
            art, self.reaktion_typ = self._spezialmotiv(schritt)
        elif schritt.kaskade>1 or schritt.kombinationen>1:
            figur=next((f for f in schritt.figuren if f.ziel in schritt.treffer),None)
            if figur:self.reaktion_typ=figur.typ
        if schritt.team:
            self.team_name=schritt.team
            self.team_zeit=1.65
            self.audio.spiele("combo4")
        if spezial:
            self.audio.spiele("magie_"+art)
        if schritt.kaskade>=2:
            komboton = f"combo{min(4,schritt.kaskade)}"
            self.audio.spiele(komboton)
        elif not spezial and schritt.kombinationen>1:
            self.audio.spiele("combo2")
        elif not spezial:
            self.audio.spiele("treffer")
        # Eine Trefferwelle erzeugt genau eine passende Sprachanforderung.
        # Team-Kräfte behalten Vorrang; die Audio-Warteschlange spielt
        # nachfolgende Kaskaden aus, ohne den aktuellen Ruf zu unterbrechen.
        stimme = self._stimme_fuer_treffer(schritt)
        if stimme:
            self.audio.stimme(stimme)

    def _boss_feedback(self, schritt):
        self.boss_info=schritt
        self.boss_info_zeit=1.2
        self.audio.spiele("boss_abwehr" if schritt.boss_abwehr else "boss_angriff")

    def _beginne_animationsschritt(self) -> bool:
        """Bereitet genau einen Schnappschuss vor, ohne einen Treffer vorwegzunehmen."""
        if not self.animationsschritte:
            return False
        schritt = self.animationsschritte[0]
        spezial = schritt.art == "treffer" and (schritt.spezial_aktiv or schritt.spezial_neu)
        # Die nächste filmische Szene darf den vorherigen Effekt nicht verdecken.
        if (spezial or schritt.art == "bossangriff") and self.bildschirmeffekte.aktiv:
            return False
        self._animationschritt_gestartet = True
        if spezial:
            self.cutin_art, self.cutin_typ = self._spezialmotiv(schritt)
            self.cutin_teilnehmer = spezialteilnehmer(schritt)
            self.cutin_team = schritt.team
            self.cutin_zeit = CUTIN_DAUER
            self.popup_zeit = self.team_zeit = 0.0
            self.letzter_treffer_timer = 0.0
        elif schritt.art == "treffer":
            self._treffer_feedback(schritt)
        elif schritt.art == "bossangriff":
            self._boss_feedback(schritt)
        return True

    def _start_animation(self) -> None:
        """Spielt die vom Modell erfassten Schritte ab; Spiellogik bleibt unverändert."""
        self._animationsfolge_zuruecksetzen()
        if self.spiel is None:
            return
        self.animationsschritte = list(self.spiel.animationsschritte)
        if self.reduziert:
            self._ueberspringe_animationen()
        else:
            self._beginne_animationsschritt()

    def _ueberspringe_animationen(self) -> None:
        """Reduzierte Bewegung: direkt zum finalen Brett mit knappem Feedback."""
        rest = self.animationsschritte
        if self._animationschritt_gestartet and not self.cutin_zeit:
            rest = rest[1:]
        treffer = [s for s in rest if s.art == "treffer"]
        angriffe = [s for s in rest if s.art == "bossangriff"]
        self._animationsfolge_zuruecksetzen()
        self.bildschirmeffekte.zuruecksetzen()
        if treffer:
            # Visuell überspringen, akustisch aber alle Kaskaden aussprechen.
            # Der letzte Treffer behält sein normales reduziertes Feedback.
            for schritt in treffer[:-1]:
                stimme = self._stimme_fuer_treffer(schritt)
                if stimme:
                    self.audio.stimme(stimme)
            self._treffer_feedback(treffer[-1])
            # Im bewegungsarmen Modus bleibt das bewusst aktivierte Paar
            # als ruhiger Hinweis sichtbar, auch nach einer Folgekaskade.
            doppel = next((s for s in treffer if len(s.kombipartner) == 2), None)
            if doppel is None:
                doppel = next((s for s in treffer if len(spezialteilnehmer(s)) == 2), None)
            if doppel is not None:
                self.popup_schritt = doppel
                self.popup_zeit = 1.65
        if angriffe:
            self._boss_feedback(angriffe[-1])

    def _verstreiche_feedback_zeit(self, dauer: float) -> None:
        """Verbraucht nur die tatsächlich verstrichene Zeit, nie das ganze Frame-Delta doppelt."""
        self.popup_zeit = max(0.0, self.popup_zeit - dauer)
        self.team_zeit = max(0.0, self.team_zeit - dauer)
        self.boss_info_zeit = max(0.0, self.boss_info_zeit - dauer)
        self.bildschirmeffekte.update(dauer, self.reduziert)
        # Die Punkte-Interpolation verbraucht nur die Zeit außerhalb der
        # filmischen Szenen, und startet nicht schon während des Tauschs.
        if (not self.reduziert and not self.cutin_zeit and not self.wandel_zeit
                and (not self.animationsschritte or
                     (self._animationschritt_gestartet and self.animationsschritte[0].art != "tausch"))):
            self.punkte_animation = min(1.0, self.punkte_animation + dauer * 2.8)

    def _verarbeite_animationen(self, delta: float) -> None:
        """Zeitbasierte Warteschlange: Cut-in → Treffer → Fall → ggf. Bosswandel.

        Jeder Abschnitt erhält nur sein eigenes Zeitbudget. Der Überhang beim
        Wechsel einer Szene wird an den folgenden Abschnitt weitergegeben.
        """
        rest = max(0.0, delta)
        if self.reduziert:
            self._ueberspringe_animationen()
            self._verstreiche_feedback_zeit(rest)
            return
        while True:
            if self.cutin_zeit > 0:
                dauer = min(rest, self.cutin_zeit)
                self._verstreiche_feedback_zeit(dauer)
                self.cutin_zeit = max(0.0, self.cutin_zeit - dauer)
                rest = max(0.0, rest - dauer)
                if self.cutin_zeit > 0:
                    return
                # Exakt hier wird der zuvor eingefrorene Treffer freigegeben.
                if self.animationsschritte and self._animationschritt_gestartet:
                    self._treffer_feedback(self.animationsschritte[0])
            elif self.wandel_zeit > 0:
                dauer = min(rest, self.wandel_zeit)
                self._verstreiche_feedback_zeit(dauer)
                self.wandel_zeit = max(0.0, self.wandel_zeit - dauer)
                rest = max(0.0, rest - dauer)
                if self.wandel_zeit > 0:
                    return

            schritt = self.animationsschritte[0] if self.animationsschritte else None
            # Beim Phasenwechsel erst den vorherigen Treffer samt Fall und
            # Bildschirm-VFX zu Ende spielen, dann die Verwandlung zeigen.
            if self._wandel_ausstehend and (schritt is None or schritt.art != "fall"):
                if not self.bildschirmeffekte.aktiv:
                    self._wandel_ausstehend = False
                    self.wandel_zeit = 1.35
                    self.popup_zeit = self.team_zeit = 0.0
                    self.audio.spiele("boss_angriff")
                    continue
                gestartet = False
            elif schritt is None:
                self._verstreiche_feedback_zeit(rest)
                return
            elif not self._animationschritt_gestartet:
                gestartet = self._beginne_animationsschritt()
                if gestartet and self.cutin_zeit > 0:
                    continue
            else:
                gestartet = True

            if not gestartet:
                # Der vorherige VFX darf noch auslaufen; das nächste Brett
                # bleibt dabei auf seinem Start-Schnappschuss stehen.
                ereignis = self.bildschirmeffekte.ereignis
                dauer = min(rest, max(0.0, ereignis.dauer - ereignis.zeit))
                self._verstreiche_feedback_zeit(dauer)
                rest = max(0.0, rest - dauer)
                if self.bildschirmeffekte.aktiv:
                    return
                continue

            dauer = min(rest, max(0.0, schritt.dauer - self.animationszeit))
            self._verstreiche_feedback_zeit(dauer)
            self.animationszeit += dauer
            rest = max(0.0, rest - dauer)
            if self.animationszeit < schritt.dauer:
                return
            self.animationsschritte.pop(0)
            self.animationszeit = 0.0
            self._animationschritt_gestartet = False
            if schritt.boss_wandel:
                self._wandel_ausstehend = True

    def _spielzug(self, erste: tuple[int, int], zweite: tuple[int, int]) -> None:
        if self.spiel is None or self.tutorial_sichtbar or self.boss_tutorial_sichtbar or self.kapitel_intro or self.hammer_zielauswahl or self.animation_laeuft:
            return
        if {erste,zweite}&self.spiel.hueter_felder:
            self.meldung("boss.fluch_hilfe")
            self.auswahl=None
            return
        vorherige_punkte = self.spiel.punkte
        gueltig = self.spiel.zug(erste, zweite)
        self._start_animation()
        if gueltig:
            self._werte_punkte_animation(vorherige_punkte)
            if not self.animationsschritte and not self.reduziert:
                self._setze_treffer_effekt()
            if self.spiel.automatisch_gemischt:
                self.meldung("spiel.gemischt")
            self.audio.spiele("tausch")
            self.auswahl = None
            self.inaktivitaet = 0.0
            self.hinweis_zug = None
            self._verarbeite_abschluss()
        else:
            self.auswahl = zweite
            self.audio.spiele("auswahl")

    def _klicke_spielfeld(self, maus: tuple[int, int]) -> None:
        if self.spiel is None or self.animation_laeuft or self.boss_tutorial_sichtbar:
            return
        x, y = maus
        spalte = (x - self.brett_x) // TILE
        zeile = (y - self.brett_y) // TILE
        if not (
            self.brett_x <= x < self.brett_x + TILE * 8
            and self.brett_y <= y < self.brett_y + TILE * 8
        ):
            return
        if hasattr(self, "_keyboard_first"):
            del self._keyboard_first
        position = (int(zeile), int(spalte))
        if position in self.spiel.hueter_felder and not self.hammer_zielauswahl:
            self.auswahl=None
            self.meldung("boss.fluch_hilfe")
            return
        if self.spiel.feld.hindernisse[zeile][spalte]:
            self.meldung("spiel.kristall_klick")
            self.auswahl=None
            return
        if self.hammer_zielauswahl:
            zeile, spalte = position
            if (
                self.spiel.feld.hindernisse[zeile][spalte]
                or self.spiel.feld.figuren[zeile][spalte] is None
            ):
                return
            try:
                if self.speicherung.verbrauche("hammer"):
                    vorherige_punkte = self.spiel.punkte
                    if self.spiel.hammerschlag(position):
                        self._start_animation()
                        self._werte_punkte_animation(vorherige_punkte)
                        self.hammer_zielauswahl = False
                        self.hinweis_zug = None
                        self.inaktivitaet = 0.0
                        self.auswahl = None
                        if not self.animation_laeuft and not self.reduziert:
                            self._setze_treffer_effekt()
                        self._verarbeite_abschluss()
                else:
                    self.meldung("spiel.powerup_fehlend")
                    self.hammer_zielauswahl = False
            except OSError:
                LOGGER.exception("Hammerladung konnte nicht gespeichert werden.")
                self.meldung("status.speicherfehler")
                self.hammer_zielauswahl = False
            return
        if self.auswahl is None:
            self.auswahl = position
            return
        if self.auswahl == position:
            self.auswahl = None
            return
        if self.spiel.feld.benachbart(self.auswahl, position):
            self._spielzug(self.auswahl, position)
        else:
            self.auswahl = position
        self.inaktivitaet = 0.0
        self.hinweis_zug = None

    def _wischzug(self, start:tuple[int,int], ende:tuple[int,int]) -> None:
        """Mausziehen / Touch-Wischgeste tauscht nur eine Nachbarfigur."""
        if (self.screen!="spiel" or self.spiel is None or self.animation_laeuft or self.abbruch_bestaetigen
            or self.tutorial_sichtbar or self.boss_tutorial_sichtbar or self.kapitel_intro or self.hammer_zielauswahl):
            return
        dx,dy=ende[0]-start[0],ende[1]-start[1]
        if max(abs(dx),abs(dy))<TILE*.35:
            return
        z,s=(start[1]-self.brett_y)//TILE,(start[0]-self.brett_x)//TILE
        if self.auswahl != (z,s):
            return
        ziel=(z,s+(1 if dx>0 else -1)) if abs(dx)>=abs(dy) else (z+(1 if dy>0 else -1),s)
        if all(0<=wert<8 for wert in ziel):
            self._spielzug((z,s),ziel)

    def _powerup_aktivieren(self, produkt: str) -> None:
        if self.boss_tutorial_sichtbar or self.animation_laeuft:return
        if self.spiel and self.spiel.level.modus in ("atelier","endlos"):
            self.meldung("modus.keine_powerups");return
        if self.spiel is None or self.spiel.beendet:
            self.meldung("spiel.keine_aktion")
            return
        if self.speicherung.daten["inventar"][produkt] <= 0:
            self.meldung("spiel.powerup_fehlend")
            return
        if produkt == "hammer":
            self.hammer_zielauswahl = True
            self.meldung("spiel.hammer_ziel")
            return
        if produkt == "zeitkristall":
            if self.spiel.zuege >= 99:
                self.meldung("spiel.keine_aktion")
                return
            try:
                if self.speicherung.verbrauche(produkt):
                    self.spiel.zeitkristall()
                else:
                    self.meldung("spiel.powerup_fehlend")
            except OSError:
                LOGGER.exception("Zeitkristall konnte nicht gespeichert werden.")
                self.meldung("status.speicherfehler")
            return
        if produkt == "sternenwirbel":
            probe = self.spiel.feld
            ausgangsfiguren = [
                reihe.copy() for reihe in probe.figuren
            ]
            if not probe.mische():
                self.meldung("spiel.keine_aktion")
                return
            gemischt = [reihe.copy() for reihe in probe.figuren]
            probe.figuren = ausgangsfiguren
            try:
                if self.speicherung.verbrauche(produkt):
                    probe.figuren = gemischt
                    # Der alte Lern-/Hilfszug gehört zum Brett vor der Mischung.
                    self.hinweis_zug = None
                    self.inaktivitaet = 0.0
                    self.auswahl = None
                    self.hammer_zielauswahl = False
                    if hasattr(self, "_keyboard_first"):
                        del self._keyboard_first
                    self.spiel.animationsschritte = [Animationsschritt("mischen", .32, stand(probe), hindernisse=hindernisse_kopieren(probe))]
                    self._start_animation()
                    self.meldung("spiel.gemischt")
                else:
                    self.meldung("spiel.powerup_fehlend")
            except OSError:
                probe.figuren = ausgangsfiguren
                LOGGER.exception("Sternenwirbel konnte nicht gespeichert werden.")
                self.meldung("status.speicherfehler")

    def _oeffne_shop(self) -> None:
        if self.screen not in ("menue", "level", "pause"):
            return
        self.shop_rueckkehr = self.screen
        self.screen = "shop"
        self.kauf_auswahl = None
        self.shopkeeper_text = "laden.gruss"

    def _kauf_bestaetigen(self) -> None:
        produkt = self.kauf_auswahl
        if produkt is None:
            return
        preis = POWERUP_PREISE[produkt]
        if self.speicherung.daten["muenzen"] < preis:
            self.shopkeeper_text = "laden.fehler"
            self.meldung("shop.zu_wenig")
            self.kauf_auswahl = None
            return
        if self.speicherung.daten["inventar"][produkt] >= 9:
            self.shopkeeper_text = "laden.fehler"
            self.meldung("shop.inventar_voll")
            self.kauf_auswahl = None
            return
        try:
            gekauft = self.speicherung.kaufen(produkt, preis)
        except OSError:
            LOGGER.exception("Kauf fuer %s konnte nicht gespeichert werden.", produkt)
            self.meldung("status.speicherfehler")
            self.kauf_auswahl = None
            return
        if gekauft:
            self.shop_licht = 0.55
            self.shopkeeper_text = "laden.kauf"
            self.meldung(
                "shop.erfolg", produkt=self.uebersetzung(POWERUP_NAMEN[produkt])
            )
            self.audio.spiele("sieg")
        self.kauf_auswahl = None

    def _umschalten_vollbild(self) -> None:
        self.vollbild = not self.vollbild
        if self.vollbild:
            self.fenster = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.fenster = pygame.display.set_mode(
                self._standard_fenstergroesse(), pygame.RESIZABLE
            )
        self._speichere_einstellung("vollbild", self.vollbild)

    def _fenster_zu_logisch(self, position: tuple[int, int]) -> tuple[int, int]:
        fenster_breite, fenster_hoehe = self.fenster.get_size()
        skalierung = min(fenster_breite / BREITE, fenster_hoehe / HOEHE)
        ziel_breite = BREITE * skalierung
        ziel_hoehe = HOEHE * skalierung
        rand_x = (fenster_breite - ziel_breite) / 2
        rand_y = (fenster_hoehe - ziel_hoehe) / 2
        return (
            int((position[0] - rand_x) / skalierung),
            int((position[1] - rand_y) / skalierung),
        )

    @staticmethod
    def _taste_bei(maus: tuple[int, int], rechteck: pygame.Rect) -> bool:
        return rechteck.collidepoint(maus)

    def _hover(self, rechteck: pygame.Rect) -> bool:
        return rechteck.collidepoint(self.maus)

    def _ereignisse_verarbeiten(self) -> None:
        for ereignis in pygame.event.get():
            if ereignis.type == pygame.QUIT:
                if self.screen in ("spiel", "pause"):
                    self.abbruch_ziel = "beenden"
                    self.abbruch_bestaetigen = True
                else:
                    self.aktiv = False
            elif ereignis.type == pygame.VIDEORESIZE and not self.vollbild:
                self.fenster = pygame.display.set_mode(
                    (max(800, ereignis.w), max(540, ereignis.h)),
                    pygame.RESIZABLE,
                )
            elif ereignis.type == pygame.MOUSEMOTION:
                self.maus = self._fenster_zu_logisch(ereignis.pos)
            elif ereignis.type == pygame.MOUSEBUTTONDOWN and ereignis.button == 1:
                self.maus = self._fenster_zu_logisch(ereignis.pos)
                self.wisch_start=None
                # Ein normaler Klick bleibt möglich; Ziehen wählt direkt das Nachbarfeld.
                frei=(self.screen=="spiel" and self.spiel is not None and not self.animation_laeuft
                      and not self.tutorial_sichtbar and not self.boss_tutorial_sichtbar and not self.kapitel_intro and not self.hammer_zielauswahl
                      and not self.abbruch_bestaetigen)
                self._mausklick(self.maus)
                if frei and self.screen=="spiel" and not self.animation_laeuft and self.auswahl is not None:
                    if pygame.Rect(self.brett_x,self.brett_y,TILE*8,TILE*8).collidepoint(self.maus):
                        self.wisch_start=self.maus
            elif ereignis.type == pygame.MOUSEBUTTONUP and ereignis.button == 1:
                if self.wisch_start is not None:
                    self._wischzug(self.wisch_start,self._fenster_zu_logisch(ereignis.pos))
                self.wisch_start=None
            elif ereignis.type == pygame.MOUSEWHEEL:
                if self.screen=="akademie" and self.akademie is not None:self.akademie.scrollen(ereignis.y)
                elif self.screen in ("storyarchiv","begegnungen"):self.narrativ.scrollen(ereignis.y)
            elif ereignis.type == pygame.TEXTINPUT and self.screen == "profil":
                text = "".join(c for c in ereignis.text if c.isalnum() or c in " _-")
                self.name_eingabe = (self.name_eingabe + text)[:20]
                self.name_fehler=False
            elif ereignis.type == pygame.KEYDOWN:
                if self.screen=="profil" and ereignis.key==pygame.K_a and ereignis.mod & pygame.KMOD_CTRL:
                    self.name_eingabe=""
                else:
                    self._tastendruck(ereignis.key)

    def _tastendruck(self, taste: int) -> None:
        if taste == pygame.K_F11:
            self._umschalten_vollbild()
            return
        if self.kauf_auswahl is not None:
            if taste in (pygame.K_ESCAPE, pygame.K_n):
                self.kauf_auswahl = None
            elif taste in (pygame.K_RETURN, pygame.K_y):
                self._kauf_bestaetigen()
            return
        if self.abbruch_bestaetigen:
            if taste in (pygame.K_y, pygame.K_RETURN):
                self._abbruch_bestaetigt()
            elif taste in (pygame.K_n, pygame.K_ESCAPE):
                self.abbruch_bestaetigen = False
                self.abbruch_ziel="beenden"
            return
        if self.screen=="akademie" and self.akademie is not None:
            self.akademie.taste(taste)
            return
        if self.screen in ("narrativ","storyarchiv","begegnungen"):
            self.narrativ.taste(taste)
            return
        if self.screen=="profil":
            if taste in (pygame.K_RETURN,pygame.K_KP_ENTER):
                self._profil_bestaetigen()
            elif taste==pygame.K_BACKSPACE:
                self.name_eingabe=self.name_eingabe[:-1]
                self.name_fehler=False
            elif taste==pygame.K_TAB:
                self._sprache_wechseln("en" if self.sprache.sprache=="de" else "de")
            return
        if self.screen=="spiel" and self.kapitel_intro:
            if taste in (pygame.K_ESCAPE,pygame.K_RETURN,pygame.K_SPACE):
                self.kapitel_intro=False
            return
        if self.screen=="spiel" and self.boss_tutorial_sichtbar:
            if taste==pygame.K_a:self._akademie_oeffnen("boss","spiel")
            elif taste==pygame.K_ESCAPE:self._boss_training_fertig()
            elif taste in (pygame.K_RETURN,pygame.K_SPACE):self._boss_training_weiter()
            elif self.boss_tutorial_seite==1 and taste in (pygame.K_1,pygame.K_2):self.boss_quiz=1 if taste==pygame.K_1 else -1
            return
        if taste == pygame.K_ESCAPE:
            if self.tutorial_sichtbar:
                self.tutorial_sichtbar = False
            elif self.hammer_zielauswahl:
                self.hammer_zielauswahl = False
                self.meldung("spiel.hammer_abbruch")
            elif self.screen == "spiel":
                self.screen = "pause"
            elif self.screen == "pause":
                self.screen = "spiel"
            elif self.screen == "shop":
                self.screen = self.shop_rueckkehr
            elif self.screen == "soundtrack":
                self.screen = "level"
            elif self.screen in ("festival","atelier","teams","endlosliste"):
                self.screen="modi"
            elif self.screen in ("story","talente"):
                self.screen="sammlung"
            elif self.screen=="stadt":self.screen="menue"
            elif self.screen=="modi":
                self.screen="menue"
            elif self.screen in ("level", "einstellungen", "bestenliste", "sammlung", "missionen"):
                self.screen = "menue"
            elif self.screen == "sprache":
                self._sprache_wechseln("en")
                self.screen = "menue"
            return

        if self.screen == "sprache":
            if taste in (pygame.K_LEFT, pygame.K_RIGHT):
                self._sprache_wechseln(
                    "en" if self.sprache.sprache == "de" else "de"
                )
            elif taste in (pygame.K_RETURN, pygame.K_SPACE):
                self.screen = "menue"
            return
        if self.screen == "menue":
            if taste in (pygame.K_UP, pygame.K_DOWN):
                anzahl = len(MENUE_TASTEN)
                self.fokus = (self.fokus + (1 if taste == pygame.K_DOWN else -1)) % anzahl
            elif taste in (pygame.K_RETURN, pygame.K_SPACE):
                self._menue_aktion(self.fokus)
            elif taste == pygame.K_TAB:
                self._sprache_wechseln(
                    "en" if self.sprache.sprache == "de" else "de"
                )
            elif taste==pygame.K_c:
                self._menue_aktion(9)
            elif taste==pygame.K_a:
                self._menue_aktion(10)
        elif self.screen == "level":
            if taste in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
                delta = {
                    pygame.K_LEFT: -1,
                    pygame.K_RIGHT: 1,
                    pygame.K_UP: -2,
                    pygame.K_DOWN: 2,
                }[taste]
                self.level_fokus = max(0, min(19, self.level_fokus + delta))
            elif taste in (pygame.K_RETURN, pygame.K_SPACE):
                self._level_oeffnen(self.level_fokus + 1)
            elif taste == pygame.K_TAB:
                self._oeffne_shop()
            elif taste == pygame.K_m:
                self.screen="soundtrack"
        elif self.screen=="modi":
            if taste in (pygame.K_LEFT,pygame.K_RIGHT):
                self.modus_fokus=(self.modus_fokus+(1 if taste==pygame.K_RIGHT else -1))%3
            elif taste in (pygame.K_RETURN,pygame.K_SPACE):
                self._modus_aktion(self.modus_fokus)
        elif self.screen=="festival":
            if taste in (pygame.K_LEFT,pygame.K_RIGHT):self.fest_fokus=(self.fest_fokus+(1 if taste==pygame.K_RIGHT else -1))%4
            elif taste in (pygame.K_RETURN,pygame.K_SPACE):self._starte_konfiguration(zusatzlevel("festival",saison=self.fest_fokus))
        elif self.screen=="atelier":
            if taste==pygame.K_s:self._atelier_speichern()
            elif taste==pygame.K_RETURN:self._atelier_test()
        elif self.screen=="story":
            if taste in (pygame.K_RETURN,pygame.K_SPACE):self.screen="sammlung"
        elif self.screen=="soundtrack":
            if taste in (pygame.K_UP,pygame.K_DOWN):
                self.musik_vorschau=(self.musik_vorschau+(1 if taste==pygame.K_DOWN else -1))%len(MUSIK_WELTEN)
        elif self.screen=="stadt":
            if taste==pygame.K_c:self.narrativ.begegnungen_oeffnen()
            elif taste in (pygame.K_LEFT,pygame.K_RIGHT,pygame.K_UP,pygame.K_DOWN):
                self.stadt_fokus=(self.stadt_fokus+{pygame.K_LEFT:-1,pygame.K_RIGHT:1,pygame.K_UP:-3,pygame.K_DOWN:3}[taste])%6
            elif taste in (pygame.K_RETURN,pygame.K_SPACE):self._stadt_bauen()
        elif self.screen=="talente":
            if taste in (pygame.K_LEFT,pygame.K_RIGHT):self.sammlung_fokus=(self.sammlung_fokus+(1 if taste==pygame.K_RIGHT else -1))%7
            elif taste in (pygame.K_UP,pygame.K_DOWN):self.talent_fokus=(self.talent_fokus+(1 if taste==pygame.K_DOWN else -1))%3
            elif taste in (pygame.K_RETURN,pygame.K_SPACE):self._talent_lernen()
        elif self.screen=="sammlung":
            if taste==pygame.K_t:self.screen="talente"
            elif taste==pygame.K_s:self.screen="story"
            elif taste==pygame.K_k:
                try:self.speicherung.kostuem_wechseln(self.sammlung_fokus)
                except OSError:self.meldung("status.speicherfehler")
            elif taste==pygame.K_TAB:
                self._sprache_wechseln("en" if self.sprache.sprache=="de" else "de")
            elif taste in (pygame.K_LEFT,pygame.K_RIGHT):
                self.sammlung_fokus=(self.sammlung_fokus+(1 if taste==pygame.K_RIGHT else -1))%7
            elif taste in (pygame.K_RETURN,pygame.K_SPACE):
                self._avatar_waehlen()
        elif self.screen == "spiel":
            if self.tutorial_sichtbar:
                if taste==pygame.K_a:self._akademie_oeffnen("grundlagen","spiel")
                elif taste in (pygame.K_RETURN, pygame.K_SPACE):
                    self.tutorial_sichtbar = False
                    self.tutorial_gesehen = True
                return
            if self.animation_laeuft:
                return
            if taste == pygame.K_f:
                self._level_abschliessen()
            elif taste in (pygame.K_1, pygame.K_2, pygame.K_3):
                produkt = POWERUPS[taste - pygame.K_1]
                self._powerup_aktivieren(produkt)
            elif taste in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                self._spielfeld_tastatur(taste)
            elif taste in (pygame.K_RETURN, pygame.K_SPACE):
                self._spielfeld_enter()
        elif self.screen == "pause":
            if taste in (pygame.K_UP, pygame.K_DOWN):
                self.fokus = (self.fokus + (1 if taste == pygame.K_DOWN else -1)) % len(PAUSEN_TASTEN)
            elif taste in (pygame.K_RETURN, pygame.K_SPACE):
                self._pausen_aktion(self.fokus)
        elif self.screen == "einstellungen":
            if taste in (pygame.K_UP, pygame.K_DOWN):
                self.settings_fokus = (
                    self.settings_fokus + (1 if taste == pygame.K_DOWN else -1)
                ) % 7
            elif taste in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_RETURN):
                self._einstellungs_aktion(self.settings_fokus, taste)
        elif self.screen == "shop":
            if taste in (pygame.K_LEFT, pygame.K_RIGHT):
                self.shop_auswahl = (self.shop_auswahl + (1 if taste == pygame.K_RIGHT else -1)) % 3
            elif taste in (pygame.K_RETURN, pygame.K_SPACE):
                produkt = POWERUPS[self.shop_auswahl]
                preis = POWERUP_PREISE[produkt]
                if (
                    self.speicherung.daten["muenzen"] >= preis
                    and self.speicherung.daten["inventar"][produkt] < 9
                ):
                    self.kauf_auswahl = produkt
                else:
                    self._kauf_bestaetigen_ohne_dialog(produkt)
        elif self.screen == "bestenliste":
            if taste in (pygame.K_RETURN, pygame.K_SPACE):
                self.screen = "menue"
        elif self.screen == "ergebnis":
            if taste in (pygame.K_RETURN, pygame.K_SPACE):
                self._ergebnis_aktion(0)

    def _spielfeld_tastatur(self, taste: int) -> None:
        if self.spiel is None or self.tutorial_sichtbar:
            return
        if self.auswahl is None:
            self.auswahl = (3, 3)
        zeile, spalte = self.auswahl
        delta = {
            pygame.K_UP: (-1, 0),
            pygame.K_DOWN: (1, 0),
            pygame.K_LEFT: (0, -1),
            pygame.K_RIGHT: (0, 1),
        }[taste]
        self.auswahl = (
            max(0, min(7, zeile + delta[0])),
            max(0, min(7, spalte + delta[1])),
        )

    def _spielfeld_enter(self) -> None:
        if self.spiel is None or self.auswahl is None:
            return
        if self.tutorial_sichtbar:
            self.tutorial_sichtbar = False
            return
        if self.hammer_zielauswahl:
            self._klicke_spielfeld(
                (
                    self.brett_x + self.auswahl[1] * TILE + TILE // 2,
                    self.brett_y + self.auswahl[0] * TILE + TILE // 2,
                )
            )
        elif self.auswahl is not None:
            if self.spiel and self.spiel.feld.hindernisse[self.auswahl[0]][self.auswahl[1]]:
                self.meldung("spiel.kristall_klick")
                if hasattr(self,"_keyboard_first"):del self._keyboard_first
                return
            if not hasattr(self, "_keyboard_first"):
                self._keyboard_first = self.auswahl
            else:
                erste = self._keyboard_first
                zweite = self.auswahl
                del self._keyboard_first
                self._spielzug(erste, zweite)

    def _mausklick(self, maus: tuple[int, int]) -> None:
        if not self.reduziert and 0 <= maus[0] < BREITE and 0 <= maus[1] < HOEHE:
            self.klickpartikel.append((maus[0], maus[1], self.zeit))
            self.klickpartikel = self.klickpartikel[-8:]
        if self.abbruch_bestaetigen:
            if self._taste_bei(maus, pygame.Rect(470, 410, 150, 52)):
                self._abbruch_bestaetigt()
            elif self._taste_bei(maus, pygame.Rect(650, 410, 150, 52)):
                self.abbruch_bestaetigen = False
                self.abbruch_ziel="beenden"
            return
        if self.kauf_auswahl is not None:
            if self._taste_bei(maus, pygame.Rect(438, 410, 195, 55)):
                self._kauf_bestaetigen()
            elif self._taste_bei(maus, pygame.Rect(647, 410, 195, 55)):
                self.kauf_auswahl = None
            return
        if self.screen=="akademie" and self.akademie is not None:
            self.akademie.klick(maus)
            return
        if self.screen in ("narrativ","storyarchiv","begegnungen"):
            self.narrativ.klick(maus)
            return
        if self.screen=="profil":
            if self._taste_bei(maus,PROFIL_OK):
                self._profil_bestaetigen()
            elif self._taste_bei(maus,SPRACHE_TASTE):
                self._sprache_wechseln("en" if self.sprache.sprache=="de" else "de")
            return
        if self.screen == "sprache":
            if self._taste_bei(maus, pygame.Rect(360, 376, 230, 72)):
                self._sprache_wechseln("de")
                self.screen = "menue"
            elif self._taste_bei(maus, pygame.Rect(690, 376, 230, 72)):
                self._sprache_wechseln("en")
                self.screen = "menue"
        elif self.screen == "menue":
            # Die Startzentrale nutzt das gleiche Profil und die gleiche Stadtökonomie.
            from spiel.havenoberflaeche import HAVEN_PROFIL_TASTE, HAVEN_GEBAEUDE_TASTEN, HAVEN_HELDEN_TASTEN, HAVEN_EXTRA
            if self._taste_bei(maus, HAVEN_PROFIL_TASTE):
                self._profil_oeffnen()
                return
            if self._taste_bei(maus, SPRACHE_TASTE):
                self._sprache_wechseln("en" if self.sprache.sprache=="de" else "de")
                return
            for i, rechteck in enumerate(HAVEN_GEBAEUDE_TASTEN):
                if rechteck.collidepoint(maus):
                    self.stadt_fokus = i
                    self._menue_aktion(9)
                    return
            for rechteck, typ in HAVEN_HELDEN_TASTEN:
                if rechteck.collidepoint(maus):
                    self._menue_aktion(2)
                    self.sammlung_fokus = typ
                    return
            for rechteck, index in HAVEN_EXTRA:
                if rechteck.collidepoint(maus):
                    self._menue_aktion(index)
                    return
            for index,rechteck in enumerate(MENUE_TASTEN):
                if rechteck.collidepoint(maus):
                    self._menue_aktion(index)
                    return
        elif self.screen == "level":
            from spiel.atlasoberflaeche import ATLAS_SPIEL, ATLAS_SHOP, ATLAS_ZURUECK, ATLAS_EXTRA
            if self._taste_bei(maus, SPRACHE_TASTE):
                self._sprache_wechseln("en" if self.sprache.sprache=="de" else "de")
                return
            # Ein Klick wählt ein Level zum Lesen der echten Ziele aus; erst Spielen startet.
            for index,rechteck in enumerate(LEVEL_TASTEN):
                if rechteck.collidepoint(maus):
                    self.level_fokus=index
                    return
            if ATLAS_SPIEL.collidepoint(maus):
                self._level_oeffnen(self.level_fokus+1)
            elif MUSIK_TASTE.collidepoint(maus):
                self.screen="soundtrack"
            elif ATLAS_SHOP.collidepoint(maus):
                self._oeffne_shop()
            elif ATLAS_ZURUECK.collidepoint(maus):
                self.screen = "menue"
            else:
                for rechteck,index in ATLAS_EXTRA:
                    if rechteck.collidepoint(maus):
                        self._menue_aktion(index)
                        return
        elif self.screen=="soundtrack":
            if ZURUECK.collidepoint(maus): self.screen="level"
            else:
                for i,rect in enumerate(MUSIK_ZEILEN):
                    if rect.collidepoint(maus):
                        self.musik_vorschau=i
                        break
        elif self.screen=="modi":
            if ZURUECK.collidepoint(maus):self.screen="menue"
            elif TEAM_TASTE.collidepoint(maus):self.screen="teams"
            elif ENDLOS_LISTE.collidepoint(maus):self.screen="endlosliste"
            elif ENDLOS_WELT.collidepoint(maus):self.endlos_welt=(self.endlos_welt+1)%5
            else:
                for i,r in enumerate(MODUS_TASTEN):
                    if r.collidepoint(maus):self._modus_aktion(i);break
        elif self.screen=="festival":
            if ZURUECK.collidepoint(maus):self.screen="modi"
            else:
                for i,r in enumerate(FEST_TASTEN):
                    if r.collidepoint(maus):self.fest_fokus=i;self._starte_konfiguration(zusatzlevel("festival",saison=i));break
        elif self.screen=="atelier":
            self._atelier_klick(maus)
        elif self.screen in ("teams","endlosliste"):
            if ZURUECK.collidepoint(maus):self.screen="modi"
        elif self.screen=="story":
            if STORY_OK.collidepoint(maus):self.screen="sammlung"
        elif self.screen=="stadt":
            if ZURUECK.collidepoint(maus):self.screen="menue"
            elif STADT_BEGEGNUNGEN.collidepoint(maus):self.narrativ.begegnungen_oeffnen()
            elif STADT_BAU.collidepoint(maus):self._stadt_bauen()
            else:
                for i,rect in enumerate(STADT_FELDER):
                    if rect.collidepoint(maus):self.stadt_fokus=i;break
        elif self.screen=="talente":
            if ZURUECK.collidepoint(maus):self.screen="sammlung"
            elif TALENT_LINKS.collidepoint(maus):self.sammlung_fokus=(self.sammlung_fokus-1)%7
            elif TALENT_RECHTS.collidepoint(maus):self.sammlung_fokus=(self.sammlung_fokus+1)%7
            else:
                for i,rect in enumerate(TALENT_KARTEN):
                    if rect.collidepoint(maus):
                        self.talent_fokus=i
                        if maus[1]>=rect.bottom-52:self._talent_lernen()
                        break
        elif self.screen=="sammlung":
            if self._taste_bei(maus, SPRACHE_TASTE):
                self._sprache_wechseln("en" if self.sprache.sprache=="de" else "de")
                return
            from spiel import heldenoberflaeche
            for rechteck,index in getattr(heldenoberflaeche,"HELDEN_EXTRA",()):
                if rechteck.collidepoint(maus):
                    self._menue_aktion(index)
                    return
            if TALENT_TASTE.collidepoint(maus):self.screen="talente"
            elif STORY_TASTE.collidepoint(maus):self.screen="story"
            elif KOSTUEM_TASTE.collidepoint(maus):
                try:self.speicherung.kostuem_wechseln(self.sammlung_fokus)
                except OSError:self.meldung("status.speicherfehler")
            elif ZURUECK.collidepoint(maus):
                self.screen="menue"
            elif SAMMLUNG_AVATAR.collidepoint(maus):
                self._avatar_waehlen()
            else:
                for i,rect in enumerate(SAMMEL_TASTEN):
                    if rect.collidepoint(maus):
                        self.sammlung_fokus=i
                        break
        elif self.screen=="missionen":
            if ZURUECK.collidepoint(maus):self.screen="menue"
        elif self.screen == "spiel":
            if self.kapitel_intro:
                if INTRO_OK.collidepoint(maus):self.kapitel_intro=False
                return
            if self.boss_tutorial_sichtbar:
                if BT_AKADEMIE.collidepoint(maus):self._akademie_oeffnen("boss","spiel")
                elif BT_SKIP.collidepoint(maus):self._boss_training_fertig()
                elif BT_NEXT.collidepoint(maus):self._boss_training_weiter()
                elif self.boss_tutorial_seite==1:
                    for i,rect in enumerate(BT_WAHL):
                        if rect.collidepoint(maus):self.boss_quiz=1 if i==0 else -1
                return
            if self.tutorial_sichtbar:
                if TUTORIAL_AKADEMIE.collidepoint(maus):
                    self._akademie_oeffnen("grundlagen","spiel")
                    return
                if (
                    self._taste_bei(maus, TUTORIAL_SKIP)
                    or self._taste_bei(maus, TUTORIAL_OK)
                ):
                    self.tutorial_sichtbar = False
                    self.tutorial_gesehen = True
                return
            if self._taste_bei(maus, pygame.Rect(1112, 28, 122, 48)):
                self.screen = "pause"
                return
            if self.abschluss_rechteck.collidepoint(maus) and self.spiel and self.spiel.ziel_erreicht:
                self._level_abschliessen()
                return
            for index, produkt in enumerate(POWERUPS):
                rechteck = pygame.Rect(802 + index * 137, 550 if self.bossarena else 576, 128, 62)
                if rechteck.collidepoint(maus):
                    self._powerup_aktivieren(produkt)
                    return
            self._klicke_spielfeld(maus)
        elif self.screen == "pause":
            self._pausen_klick(maus)
        elif self.screen == "shop":
            self._shop_klick(maus)
        elif self.screen == "einstellungen":
            self._einstellungen_klick(maus)
        elif self.screen == "bestenliste":
            if self._taste_bei(maus, pygame.Rect(1020, 640, 200, 48)):
                self.screen = "menue"
        elif self.screen == "ergebnis":
            self._ergebnis_klick(maus)

    def _stadt_bauen(self):
        k=GEBAEUDE[self.stadt_fokus]
        status=bau_status(self.speicherung.daten["stadt"],k)
        if status not in ("stadt.bauen","stadt.ausbauen"):
            self.meldung(status);return
        try:
            if self.speicherung.baue_gebaeude(k):
                self.meldung("stadt.erfolg");self.audio.spiele("stern")
        except OSError:self.meldung("status.speicherfehler")

    def _talent_lernen(self):
        k=TALENTE[self.talent_fokus]
        status=talent_status(self.speicherung.daten,self.sammlung_fokus,k)
        if status!="talent.lernen":self.meldung(status);return
        try:
            if self.speicherung.lerne_talent(self.sammlung_fokus,k):
                self.meldung("talent.erfolg");self.audio.spiele("stern")
        except OSError:self.meldung("status.speicherfehler")

    def _boss_training_fertig(self):
        self.boss_tutorial_sichtbar=False
        try:self.speicherung.boss_tutorial_abschliessen()
        except OSError:self.meldung("status.speicherfehler")

    def _boss_training_weiter(self):
        if self.boss_tutorial_seite==1 and self.boss_quiz!=1:return
        if self.boss_tutorial_seite==2:self._boss_training_fertig()
        else:self.boss_tutorial_seite+=1

    def _avatar_waehlen(self) -> None:
        try:
            self.speicherung.avatar_waehlen(self.sammlung_fokus)
            self.audio.spiele("auswahl")
        except OSError:
            self.meldung("status.speicherfehler")

    def _akademie_oeffnen(self, gruppe=None, rueckkehr="menue"):
        """Akademie arbeitet mit eigenen Modell- und Animationseigenschaften."""
        if self.akademie is None:
            from spiel.akademieoberflaeche import AkademieOberflaeche
            self.akademie=AkademieOberflaeche(self)
        self.audio.stimmen_zuruecksetzen()
        self.akademie.oeffnen(gruppe=gruppe,rueckkehr=rueckkehr)

    def _menue_aktion(self, index: int) -> None:
        if index == 0:
            self._starte_level(min(20,self.speicherung.daten["freigeschaltet"]))
        elif index == 1:
            self.level_fokus=min(19,self.speicherung.daten["freigeschaltet"]-1)
            self.screen="level"
        elif index == 2:
            self.sammlung_fokus=self.speicherung.daten["avatar"]
            self.screen="sammlung"
        elif index == 3:
            self.screen="missionen"
        elif index == 4:
            self._oeffne_shop()
        elif index == 5:
            self.screen="bestenliste"
        elif index == 6:
            self.screen="einstellungen"
        elif index == 7:
            self.screen="modi"
        elif index == 9:
            self.screen="stadt"
        elif index == 10:
            self._akademie_oeffnen()
        elif index == 11:
            self.narrativ.archiv_oeffnen()
        elif index == 8:
            self.abbruch_ziel="beenden"
            self.abbruch_bestaetigen=True

    def _modus_aktion(self,index):
        if index==0:self._starte_konfiguration(zusatzlevel("endlos",welt=self.endlos_welt))
        elif index==1:self.screen="festival"
        elif index==2:self.screen="atelier"

    def _atelier_speichern(self):
        try:
            self.speicherung.atelier_speichern(self.atelier_daten)
            self.meldung("atelier.gespeichert")
        except OSError:self.meldung("status.speicherfehler")

    def _atelier_test(self):
        # Bei einer problematischen benutzerdefinierten Vorlage zurück zum Atelier.
        try:self._starte_konfiguration(zusatzlevel("atelier",atelier=self.atelier_daten))
        except (RuntimeError,ValueError):
            self.spiel=None;self.screen="atelier";self.meldung("atelier.ungueltig")

    def _atelier_klick(self,maus):
        if ZURUECK.collidepoint(maus):self.screen="modi";return
        if ATELIER_SAVE.collidepoint(maus):self._atelier_speichern();return
        if ATELIER_TEST.collidepoint(maus):self._atelier_test();return
        if ATELIER_CLEAR.collidepoint(maus):self.atelier_daten["kristalle"]=[];return
        if ATELIER_BRETT.collidepoint(maus):
            z=(maus[1]-ATELIER_BRETT.y)//60;s=(maus[0]-ATELIER_BRETT.x)//60
            k=self.atelier_daten["kristalle"]
            aktuell=next((x for x in k if x[:2]==[z,s]),None)
            if aktuell is None and len(k)<12:k.append([z,s,1])
            elif aktuell is not None:
                if aktuell[2]==1:aktuell[2]=2
                else:k.remove(aktuell)
            return
        for i,r in enumerate(ATELIER_OPTIONS):
            if r.collidepoint(maus):
                if maus[0]<r.x+65:delta=-1
                elif maus[0]>r.right-65:delta=1
                else:return
                key=ATELIER_WERTE[i];aktuell=self.atelier_daten[key]
                if key=="welt":self.atelier_daten[key]=(aktuell+delta)%5
                elif key=="zuege":self.atelier_daten[key]=max(12,min(60,aktuell+delta*3))
                else:self.atelier_daten[key]=max(300,min(6000,aktuell+delta*100))
                return

    def _fortsetzen(self) -> None:
        raise NotImplementedError(
            "Die Fortsetzung eines laufenden Levels ist noch nicht implementiert."
        )

    def _level_oeffnen(self, nummer: int) -> None:
        if nummer <= self.speicherung.daten["freigeschaltet"]:
            self._starte_level(nummer)
        else:
            self.meldung("level.gesperrt")

    def _pausen_aktion(self, index: int) -> None:
        if index == 0:
            self.screen = "spiel"
        elif index == 1:
            self._oeffne_shop()
        elif index == 2:
            if self.spiel and self.spiel.level.modus!="kampagne":self._starte_konfiguration(self.spiel.level)
            else:self._starte_level(self.level_nummer)
        elif index == 3:
            self.screen = self._zusatz_rueckkehr() if self.spiel and self.spiel.level.modus!="kampagne" else "level"
        elif index == 4:
            self.abbruch_ziel="menue"
            self.abbruch_bestaetigen=True
        elif index == 5:
            self.abbruch_ziel="beenden"
            self.abbruch_bestaetigen=True

    def _pausen_klick(self, maus: tuple[int, int]) -> None:
        for index,rechteck in enumerate(PAUSEN_TASTEN):
            if rechteck.collidepoint(maus):
                self._pausen_aktion(index)
                return

    def _kauf_bestaetigen_ohne_dialog(self, produkt: str) -> None:
        self.kauf_auswahl = produkt
        self._kauf_bestaetigen()

    def _shop_klick(self, maus: tuple[int, int]) -> None:
        if self.kauf_auswahl is not None:
            if pygame.Rect(438, 410, 195, 55).collidepoint(maus):
                self._kauf_bestaetigen()
            elif pygame.Rect(647, 410, 195, 55).collidepoint(maus):
                self.kauf_auswahl = None
            return
        for index, produkt in enumerate(POWERUPS):
            x = 45 + index * 292
            if pygame.Rect(x + 24, 478, 222, 52).collidepoint(maus):
                self.shop_auswahl = index
                if (
                    self.speicherung.daten["muenzen"] < POWERUP_PREISE[produkt]
                    or self.speicherung.daten["inventar"][produkt] >= 9
                ):
                    self._kauf_bestaetigen_ohne_dialog(produkt)
                else:
                    self.kauf_auswahl = produkt
                return
        if pygame.Rect(1080, 632, 155, 50).collidepoint(maus):
            self.screen = self.shop_rueckkehr

    def _einstellungs_aktion(self, index: int, taste: int) -> None:
        rechts = taste == pygame.K_RIGHT
        werte = self.speicherung.daten["einstellungen"]
        if index == 0:
            self._sprache_wechseln(
                "en" if self.sprache.sprache == "de" else "de"
            )
        elif index == 1:
            delta = 0.05 if rechts else -0.05
            self._speichere_einstellung(
                "musik", round(max(0.0, min(1.0, werte["musik"] + delta)), 2)
            )
        elif index == 2:
            delta = 0.05 if rechts else -0.05
            self._speichere_einstellung(
                "effekte",
                round(max(0.0, min(1.0, werte["effekte"] + delta)), 2),
            )
        elif index == 3:
            self._speichere_einstellung("stummschaltung", not werte["stummschaltung"])
        elif index == 4:
            self._umschalten_vollbild()
        elif index == 5:
            self._speichere_einstellung(
                "reduzierte_bewegung", not werte["reduzierte_bewegung"]
            )

        elif index == 6:
            self._speichere_einstellung("stimmen", not werte.get("stimmen",True))

    def _einstellungen_klick(self, maus: tuple[int, int]) -> None:
        for index in range(7):
            rechteck = pygame.Rect(140, 146 + index * 66, 790, 54)
            if rechteck.collidepoint(maus):
                self._einstellungs_aktion(index, pygame.K_RIGHT)
                return
        if pygame.Rect(935, 226, 150, 26).collidepoint(maus):
            wert = (maus[0] - 935) / 150
            self._speichere_einstellung("musik", round(max(0, min(1, wert)), 2))
        elif pygame.Rect(935, 292, 150, 26).collidepoint(maus):
            wert = (maus[0] - 935) / 150
            self._speichere_einstellung("effekte", round(max(0, min(1, wert)), 2))
        elif pygame.Rect(950, 510, 250, 48).collidepoint(maus):
            self.audio.stimmen_kontext("vorschau")
            self.audio.stimme(("combo2","combo3","combo4","spezial","sieg")[self.stimmenprobe],vorschau=True)
            self.stimmenprobe=(self.stimmenprobe+1)%5
        elif pygame.Rect(1030, 632, 205, 48).collidepoint(maus):
            self.screen = "menue"

    def _zusatz_rueckkehr(self):
        return {"endlos":"modi","festival":"festival","atelier":"atelier"}.get(self.spiel.level.modus,"level") if self.spiel else "level"

    def _ergebnis_aktion(self, index: int) -> None:
        if self.spiel is None:
            self.screen = "menue"
            return
        if self.spiel.level.modus!="kampagne":
            self._starte_konfiguration(self.spiel.level)
        elif not self.spiel.gewonnen:
            self._starte_level(self.level_nummer)
        elif self.level_nummer >= 20:
            self.screen = "menue"
        else:
            self._starte_level(self.level_nummer + 1)

    def _ergebnis_klick(self, maus: tuple[int, int]) -> None:
        if pygame.Rect(420, 510, 210, 54).collidepoint(maus):
            self._ergebnis_aktion(0)
        elif pygame.Rect(650, 510, 210, 54).collidepoint(maus):
            self.screen = self._zusatz_rueckkehr()

    def _update(self) -> None:
        self.zeit += self.delta
        in_welt=self.screen in ("spiel","pause","ergebnis") or (self.screen=="shop" and self.shop_rueckkehr=="pause")
        musik_welt = MUSIK_WELTEN[self.musik_vorschau] if self.screen=="soundtrack" else ("boss" if self.spiel.hueter_max else self.spiel.level.hintergrund) if self.spiel and in_welt else STARTWELT
        if self.screen=="narrativ":musik_welt=self.narrativ.musik_welt
        elif self.screen in ("storyarchiv","begegnungen"):musik_welt="story_romantik"
        elif self.screen=="akademie":musik_welt="akademie"
        self.audio.setze_welt(musik_welt)
        # Musik läuft wie zuvor. Der Sprachkanal folgt hingegen dem Spiel:
        # beim Pausieren anhalten, in Menüs keine alten Kaskaden ausgeben.
        stimmenkontext = "spiel" if in_welt or self.screen=="akademie" else "vorschau" if self.screen == "einstellungen" else "aus"
        stimmenpause = self.abbruch_bestaetigen or self.screen == "pause" or (self.screen == "shop" and self.shop_rueckkehr == "pause")
        self.audio.stimmen_kontext(stimmenkontext, pausiert=stimmenpause)
        self.audio.update(self.delta)
        if self.screen=="akademie" and self.akademie is not None:self.akademie.update(self.delta)
        elif self.screen=="narrativ":self.narrativ.update(self.delta)
        self.klickpartikel = [p for p in self.klickpartikel if self.zeit-p[2] < .32]
        if self.screen != self.letzter_bildschirm:
            self.letzter_bildschirm = self.screen
            self.uebergangszeit = 0.22
        self.uebergangszeit = max(0.0, self.uebergangszeit - self.delta)
        if self.screen == "spiel" and not self.abbruch_bestaetigen:
            self._verarbeite_animationen(self.delta)
            if self.spiel and self.spiel.beendet and not self.animation_laeuft:
                self._verarbeite_abschluss()
        if self.screen=="ergebnis":
            self.ergebnis_zeit+=self.delta
            verdient=self._starzahl(self.spiel.level,self.spiel.punkte) if self.spiel and self.spiel.gewonnen else 0
            sichtbar=verdient if self.reduziert else min(verdient,max(0,int((self.ergebnis_zeit-.10)/.35)+1) if self.ergebnis_zeit>=.10 else 0)
            if sichtbar>self.sterne_gezeigt:
                self.audio.spiele("stern")
                self.sterne_gezeigt=sichtbar
        self.status_zeit = max(0.0, self.status_zeit - self.delta)
        self.shop_licht = max(0.0, self.shop_licht - self.delta)
        self.letzter_treffer_timer = max(0.0, self.letzter_treffer_timer - self.delta)
        if self.reduziert:
            self.punkte_animation = 1.0
        if self.screen == "spiel" and self.spiel is not None and not self.tutorial_sichtbar and not self.boss_tutorial_sichtbar and not self.kapitel_intro and not self.animation_laeuft:
            self.inaktivitaet += self.delta
            if self.inaktivitaet >= 8.0 and self.hinweis_zug is None:
                zuege = self.spiel.legale_zuege()
                if zuege:
                    self.hinweis_zug = zuege[0]
        if self.abbruch_bestaetigen:
            return

    def _zeichne_kopfzeile(self, titel: str, untertitel: str | None = None) -> None:
        self.darstellung.text(self.zeichenflaeche, titel, (52, 36), 35, WEISS)
        if untertitel:
            self.darstellung.text(
                self.zeichenflaeche, untertitel, (55, 82), 18, (173, 218, 237)
            )

    def _zeichne_menue(self) -> None:
        zeichne_hauptmenue(self)

    def _zeichne_profil(self) -> None:
        self.darstellung.hintergrund(self.zeichenflaeche,self.zeit,self.reduziert,"kosmos")
        self.darstellung.bild(self.zeichenflaeche,"kizuna_cover.png",pygame.Rect(440,12,400,170))
        self.darstellung.panel(self.zeichenflaeche,pygame.Rect(260,198,760,363),(10,32,63),CYAN,23)
        self.darstellung.text(self.zeichenflaeche,self.uebersetzung("profil.titel"),(640,245),31,GOLD,True)
        self.darstellung.text(self.zeichenflaeche,self.uebersetzung("profil.untertitel"),(640,291),19,WEISS,True)
        feld=pygame.Rect(385,326,510,63)
        self.darstellung.panel(self.zeichenflaeche,feld,(5,18,42),GOLD if self.name_fehler else CYAN,12)
        inhalt=self.name_eingabe
        if not inhalt:
            inhalt=self.uebersetzung("profil.eingabe")
        groesse=25
        while groesse>12 and self.darstellung.schrift(groesse).size(inhalt)[0]>466:
            groesse-=1
        rechteck=self.darstellung.text(self.zeichenflaeche,inhalt,(406,342),groesse,WEISS if self.name_eingabe else (130,158,188))
        if not self.reduziert and int(self.zeit*2)%2==0:
            x=min(feld.right-12,rechteck.right+4) if self.name_eingabe else feld.x+12
            pygame.draw.line(self.zeichenflaeche,CYAN,(x,feld.y+13),(x,feld.bottom-13),2)
        meldung="profil.fehler" if self.name_fehler else "profil.hinweis"
        self.darstellung.text(self.zeichenflaeche,self.uebersetzung(meldung),(640,418),17,GOLD if self.name_fehler else (167,207,230),True)
        self.darstellung.taste(self.zeichenflaeche,PROFIL_OK,self.uebersetzung("profil.weiter"),True,not gueltiger_name(self.name_eingabe),groesse=22)
        self._sprache_taste()
        if self.status_zeit>0 and self.status_schluessel:
            self.darstellung.text(self.zeichenflaeche,self.uebersetzung(self.status_schluessel,**self.status_werte),(640,594),17,GOLD,True)

    def _zeichne_sprachauswahl(self) -> None:
        self.darstellung.hintergrund(self.zeichenflaeche, self.zeit, self.reduziert)
        self.darstellung.panel(
            self.zeichenflaeche, pygame.Rect(270, 205, 740, 330)
        )
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung("spiel.titel"),
            (640, 270),
            43,
            WEISS,
            True,
        )
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung("menue.auswahl_sprache"),
            (640, 330),
            24,
            CYAN,
            True,
        )
        for sprache, x in (("de", 360), ("en", 690)):
            rechteck = pygame.Rect(x, 376, 230, 72)
            self.darstellung.taste(
                self.zeichenflaeche,
                rechteck,
                self.uebersetzung(f"sprache.{sprache}"),
                aktiv=self._hover(rechteck),
                groesse=22,
            )

    def _zeichne_levelauswahl(self) -> None:
        zeichne_weltkarte(self)

    def _zeichne_spielfeld(self) -> None:
        if self.spiel is None:
            return
        if self.bossarena:
            from spiel.bossarena import zeichne_bossarena
            zeichne_bossarena(self)
            return
        level = self.spiel.level
        self.darstellung.hintergrund(
            self.zeichenflaeche,
            self.zeit,
            self.reduziert,
            thema=level.hintergrund,
            saison=level.saison,
        )
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung("spiel.level", nummer=level.nummer) if level.modus=="kampagne" else self.uebersetzung(level.kapitel),
            (48, 34),
            30,
            WEISS,
        )
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung(level.kapitel) if level.modus=="kampagne" else self.uebersetzung("modus.lokal"),
            (50, 75),
            18,
            CYAN,
        )
        self.darstellung.panel(
            self.zeichenflaeche, pygame.Rect(36, 132, 192, 528)
        )
        reaktion=self.popup_zeit>0 and self.popup_schritt and (self.popup_schritt.spezial_aktiv or self.popup_schritt.spezial_neu or self.popup_schritt.kaskade>1 or self.popup_schritt.kombinationen>1)
        typ = self.reaktion_typ if reaktion else (level.nummer + int(self.zeit // 8)) % 7
        if self.spiel.hueter_max:
            self.darstellung.bild(self.zeichenflaeche,f"hueter_{(level.nummer-1)//4}.jpg",pygame.Rect(76,144,112,112))
        elif reaktion and not self.reduziert:
            r=pygame.Rect(90,148,84,84)
            self.darstellung.bild(self.zeichenflaeche,f"kostuem_{typ}.jpg",r)
            pygame.draw.rect(self.zeichenflaeche,GOLD,r.inflate(6,6),2,border_radius=9)
            self.darstellung.stern(self.zeichenflaeche,(r.right+4,r.y+4),9,True)
        else:self.darstellung.portraet(
            self.zeichenflaeche,
            pygame.Rect(93, 151, 78, 78),
            typ,
            self.zeit,
            reduziert=self.reduziert,
        )
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung("welt.hueter") if self.spiel.hueter_max else self.uebersetzung(f"figur.{typ}"),
            (132, 265 if self.spiel.hueter_max else 245),
            19,
            FARBEN_FIGUREN[typ],
            zentriert=True,
        )
        self.darstellung.text_umgebrochen(
            self.zeichenflaeche,
            self.uebersetzung("hueter.schwach",name=self.uebersetzung(f"figur.{self.spiel.hueter_typ}")) if self.spiel.hueter_max else self.uebersetzung("spiel.kristall_hilfe") if level.hindernisziel else self.uebersetzung("spiel.hinweis"),
            (50, 287 if self.spiel.hueter_max else 274),
            max_breite=164,
            groesse=13 if self.spiel.hueter_max else 14,
            farbe=(188, 220, 237),
        )
        # Kompakte Legende: Die Spieler können jede Astralkraft am Symbol erkennen.
        self.darstellung.text(self.zeichenflaeche,self.uebersetzung("spiel.astralkraefte"),(132,380),16,GOLD,True)
        for i,(muster,spezial) in enumerate((
            ("4 H","linie_h"),("4 V","linie_v"),("2x2","diagonal"),
            ("5","aura"),("T/L","explosion"),("+","kreuz"),("6+","nova"),
        )):
            y=412+i*35
            self.darstellung.spezialsymbol(self.zeichenflaeche,(62,y),11,spezial)
            self.darstellung.text(self.zeichenflaeche,muster,(78,y-11),12,CYAN)
            self.darstellung.text(self.zeichenflaeche,self.uebersetzung("spezial."+spezial),(78,y+3),12,WEISS)
        self.darstellung.panel(
            self.zeichenflaeche, pygame.Rect(790, 108, 445, 436)
        )
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung("spiel.punkte"),
            (820, 136),
            17,
            (186, 218, 236),
        )
        self.darstellung.text(
            self.zeichenflaeche,
            str(
                round(
                    self.punkte_von
                    + (self.punkte_bis - self.punkte_von)
                    * min(1.0, self.punkte_animation)
                )
            ),
            (820, 164),
            34,
            GOLD,
        )
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung("modus.rekord",punkte=self.speicherung.daten["zusatzrekorde"].get("endlos",0)) if level.modus=="endlos" else self.uebersetzung("spiel.ziel", punkte=level.punkteziel),
            (1020, 173),
            16,
            WEISS,
        )
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung("modus.ohne_limit") if level.modus=="endlos" else self.uebersetzung("spiel.zuege", zuege=self.spiel.zuege),
            (820, 224),
            20,
            CYAN,
        )
        # Sanft interpolierter Fortschrittsbalken; Wertung bleibt im Spielzustand.
        punktestand_animiert = self.punkte_von+(self.punkte_bis-self.punkte_von)*self.punkte_animation
        anteil = min(1., punktestand_animiert / max(1, self.speicherung.daten["zusatzrekorde"].get("endlos",0) or 1000 if level.modus=="endlos" else level.punkteziel))
        balken = pygame.Rect(820, 202, 385, 9)
        pygame.draw.rect(self.zeichenflaeche,(53,74,113),balken,border_radius=5)
        if anteil > 0:
            pygame.draw.rect(self.zeichenflaeche,TUERKIS,pygame.Rect(balken.x,balken.y,max(1,int(balken.width*anteil)),balken.height),border_radius=5)
        if self.punkte_animation < 1 and self.punkte_bis > self.punkte_von and not self.reduziert:
            self.darstellung.text(self.zeichenflaeche,f"+{self.punkte_bis-self.punkte_von}",(1000,195-int(25*self.punkte_animation)),18,GOLD,True)
        if self.spiel.hueter_max:
            lp=self.spiel.hueter_lp
            hueter=self.uebersetzung(f"hueter.{(level.nummer-1)//4+1}")
            self.darstellung.text(self.zeichenflaeche,hueter+("  •  "+self.uebersetzung("hueter.schild") if self.spiel.hueter_schild else ""),(820,246),16,(255,188,222))
            self.darstellung.text(self.zeichenflaeche,f"{lp} / {self.spiel.hueter_max}",(1195,251),13,(255,170,213),True)
            # Ein leuchtendes Siegel kennzeichnet den Wächter des Kapitels.
            mitte=(735,57);farbe=(245,142,207)
            pygame.draw.circle(self.zeichenflaeche,farbe,mitte,23,2)
            winkel=0 if self.reduziert else self.zeit*.85
            punkte=[(round(mitte[0]+math.cos(winkel+i*math.tau/8)*17),round(mitte[1]+math.sin(winkel+i*math.tau/8)*17)) for i in range(8)]
            pygame.draw.polygon(self.zeichenflaeche,farbe,punkte,2)
            self.darstellung.stern(self.zeichenflaeche,mitte,11,lp<=0)
            self.darstellung.text(self.zeichenflaeche,self.uebersetzung("welt.hueter"),(771,49),18,farbe)
            self.darstellung.fortschrittsbalken(self.zeichenflaeche,pygame.Rect(820,275,385,8),lp/self.spiel.hueter_max,(239,110,175))
            if self.popup_schritt and self.popup_zeit>0 and self.popup_schritt.hueter_schaden:
                self.darstellung.text(self.zeichenflaeche,"-"+str(self.popup_schritt.hueter_schaden),(1167,219),18,GOLD,True)
                if not self.reduziert:
                    pygame.draw.rect(self.zeichenflaeche,(255,183,224),pygame.Rect(74,142,116,116),3)

        if level.sammelziele:
            ypos = 291 if self.spiel.hueter_max else 271
            for figuren_typ, menge in level.sammelziele.items():
                self.darstellung.text(
                    self.zeichenflaeche,
                    self.uebersetzung(
                        "spiel.sammeln",
                        name=self.uebersetzung(f"figur.{figuren_typ}"),
                        aktuell=self.spiel.gesammelt.get(figuren_typ, 0),
                        ziel=menge,
                    ),
                    (820, ypos),
                    16,
                    FARBEN_FIGUREN[figuren_typ],
                )
                ypos += 29
        if level.hindernisziel:
            self.darstellung.text(
                self.zeichenflaeche,
                self.uebersetzung(
                    "spiel.hindernisse",
                    aktuell=self.spiel.entfernte_hindernisse,
                    ziel=level.hindernisziel,
                ),
                (820, 318 if self.spiel.hueter_max and level.sammelziele else 291 if self.spiel.hueter_max else 310 if level.sammelziele else 271),
                16,
                (194, 225, 255),
            )
        # Alle drei Schwellen stehen während des gesamten Levels im HUD.
        self.darstellung.text(self.zeichenflaeche,self.uebersetzung("modus.meilensteine") if level.modus=="endlos" else self.uebersetzung("spiel.sternziele"),(820,344),17,CYAN)
        for i,schwelle in enumerate(level.sterne):
            x=864+i*135
            erreicht=self.spiel.ziel_erreicht and punktestand_animiert>=schwelle
            self.darstellung.stern(self.zeichenflaeche,(x,389),22,erreicht)
            self.darstellung.text(self.zeichenflaeche,str(schwelle),(x,424),18,GOLD if erreicht else WEISS,True)
        if self.spiel.ziel_erreicht and not self.spiel.beendet:
            self.darstellung.text(self.zeichenflaeche,self.uebersetzung("modus.endlos_hilfe_kurz") if level.modus=="endlos" else self.uebersetzung("spiel.ziel_erreicht"),(1012,454),15,CYAN,True)
            self.darstellung.taste(self.zeichenflaeche,LEVEL_ABSCHLUSS,self.uebersetzung("modus.endlos_ende") if level.modus=="endlos" else self.uebersetzung("spiel.abschliessen"),True,self.animation_laeuft,groesse=17)
        else:
            self.darstellung.text_umgebrochen(self.zeichenflaeche,self.uebersetzung("spiel.spezial_hilfe"),(820,464),380,15,(190,220,236))
        pause = pygame.Rect(1112, 28, 122, 48)
        self.darstellung.taste(
            self.zeichenflaeche,
            pause,
            self.uebersetzung("spiel.pause"),
            self._hover(pause),
            groesse=16,
        )
        self._zeichne_brett()
        for index, produkt in enumerate(POWERUPS if level.modus not in ("atelier","endlos") else ()):
            x = 802 + index * 137
            rechteck = pygame.Rect(x, 576, 128, 62)
            bestand = self.speicherung.daten["inventar"][produkt]
            aktiv = self._hover(rechteck) or (
                self.hammer_zielauswahl and produkt == "hammer"
            )
            self.darstellung.panel(
                self.zeichenflaeche,
                rechteck,
                (14, 64, 101),
                CYAN if aktiv else (61, 140, 175),
                12,
            )
            self.darstellung.powerup_symbol(
                self.zeichenflaeche,
                pygame.Rect(x + 8, 587, 38, 38),
                produkt,
            )
            self.darstellung.text(
                self.zeichenflaeche,
                self.uebersetzung(f"powerup.kurz.{produkt}"),
                (x + 50, 586),
                13,
                WEISS,
            )
            self.darstellung.text(
                self.zeichenflaeche,
                f"{index + 1}  x{bestand}",
                (x + 52, 609),
                14,
                GOLD,
            )
        if level.modus in ("atelier","endlos"):
            self.darstellung.text_umgebrochen(self.zeichenflaeche,self.uebersetzung("modus.keine_powerups"),(820,582),392,16,(183,222,239))
        self.darstellung.text(self.zeichenflaeche,self.uebersetzung("musik.titel",name=self.audio.musiktitel),(260,650),14,(183,222,239))
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung("spiel.fps", fps=int(self.fps)),
            (1180, 682),
            13,
            (147, 195, 219),
            True,
        )
        if self.status_schluessel and self.status_zeit > 0:
            self.darstellung.text(
                self.zeichenflaeche,
                self.uebersetzung(self.status_schluessel, **self.status_werte),
                (BREITE // 2, 684),
                17,
                GOLD,
                True,
            )
        self._zeichne_spieloverlays()

    def _zeichne_brett(self):
        pygame.draw.rect(
            self.zeichenflaeche,
            (8, 24, 52),
            pygame.Rect(self.brett_x - 9, self.brett_y - 9, TILE * 8 + 18, TILE * 8 + 18),
            border_radius=17,
        )
        schritt = self.animationsschritte[0] if self.animationsschritte else None
        hindernisse = schritt.hindernisse if schritt else self.spiel.feld.hindernisse
        for zeile in range(SPIELFELD_GROESSE):
            for spalte in range(SPIELFELD_GROESSE):
                position = (zeile, spalte)
                rechteck = pygame.Rect(
                    self.brett_x + spalte * TILE + 2,
                    self.brett_y + zeile * TILE + 2,
                    TILE - 4,
                    TILE - 4,
                )
                zelle = (19, 51, 91) if (zeile + spalte) % 2 else (24, 61, 102)
                pygame.draw.rect(
                    self.zeichenflaeche, zelle, rechteck, border_radius=10
                )
                figur = self.spiel.feld.figuren[zeile][spalte]
                if figur is not None and schritt is None:
                    inset = 5 if hindernisse[zeile][spalte] else 4
                    avatar = rechteck.inflate(-inset * 2, -inset * 2)
                    self.darstellung.portraet(
                        self.zeichenflaeche,
                        avatar,
                        figur.typ,
                        self.zeit,
                        ausgewaehlt=self.auswahl == position,
                        spezial=figur.spezial,
                        reduziert=self.reduziert,
                    )
                if hindernisse[zeile][spalte]:
                    self.darstellung.kristall(self.zeichenflaeche,rechteck,hindernisse[zeile][spalte],self.zeit,self.reduziert)
                if schritt is None and self.hinweis_zug and position in self.hinweis_zug:
                    pulse = 2 if self.reduziert else 2 + int((math.sin(self.zeit * 5) + 1) * 1.5)
                    pygame.draw.rect(
                        self.zeichenflaeche, GOLD, rechteck, pulse, border_radius=10
                    )
                if (
                    self.letzter_treffer_timer > 0
                    and not self.reduziert
                    and not self.cutin_zeit and not self.wandel_zeit
                    and self.spiel.letzte_treffer
                    and position in self.spiel.letzte_treffer
                ):
                    fortschritt = 1.0 - self.letzter_treffer_timer / 0.4
                    strahl = int(8 + fortschritt * 20)
                    pygame.draw.circle(
                        self.zeichenflaeche,
                        GOLD,
                        rechteck.center,
                        strahl,
                        2,
                    )
        if schritt:
            self._zeichne_bewegungen(schritt)
            for z in range(8):
                for sp in range(8):
                    if hindernisse[z][sp]:
                        r=pygame.Rect(self.brett_x+sp*TILE+2,self.brett_y+z*TILE+2,TILE-4,TILE-4)
                        self.darstellung.kristall(self.zeichenflaeche,r,hindernisse[z][sp],self.zeit,self.reduziert)

        # Verfluchte Felder haben eine violette Kontur statt leerer Platzhalter.
        if self.spiel.hueter_felder and (not schritt or schritt.art=="bossangriff"):
            for z,sp in self.spiel.hueter_felder:
                r=pygame.Rect(self.brett_x+sp*TILE+2,self.brett_y+z*TILE+2,TILE-4,TILE-4)
                c=(211,133,255)
                pygame.draw.rect(self.zeichenflaeche,c,r,4,border_radius=9)
                x,y=r.centerx,r.centery
                pygame.draw.rect(self.zeichenflaeche,(31,18,59),(x-12,y-4,24,17),border_radius=4)
                pygame.draw.arc(self.zeichenflaeche,c,(x-8,y-15,16,19),0,math.pi,3)
                pygame.draw.rect(self.zeichenflaeche,c,(x-12,y-4,24,17),2,border_radius=4)

    def _zeichne_spieloverlays(self):
        if self.screen == "spiel" and self.bildschirmeffekte.aktiv and not self.reduziert and not self.tutorial_sichtbar:
            self.bildschirmeffekte.zeichne(self.zeichenflaeche,self.darstellung,self.uebersetzung)
        elif self.popup_schritt is not None and self.popup_zeit>0:
            self._zeichne_popup()
        # Die neue VFX-Leiste enthält schon beide Teamfiguren. Den separaten
        # Hinweis nur ohne diese Leiste zeigen, damit nichts verdeckt wird.
        gemeinsamer_effekt = self.bildschirmeffekte.ereignis
        team_in_effekt = (not self.reduziert and gemeinsamer_effekt is not None
                         and gemeinsamer_effekt.team == self.team_name
                         and len(gemeinsamer_effekt.teilnehmer) == 2)
        team_in_popup = (self.popup_zeit > 0 and self.popup_schritt is not None
                         and self.popup_schritt.team == self.team_name
                         and len(spezialteilnehmer(self.popup_schritt)) == 2)
        if self.team_zeit>0 and self.team_name and self.screen=="spiel" and not (team_in_effekt or team_in_popup):
            r=pygame.Rect(280,24,490,70)
            self.darstellung.glas(self.zeichenflaeche,r,GOLD)
            from spiel.spielmodi import TEAMS
            paar=next((k for k,v in TEAMS.items() if v==self.team_name),None)
            if paar:
                self.darstellung.bild(self.zeichenflaeche,f"kostuem_{paar[0]}.jpg",pygame.Rect(r.x+8,r.y+8,54,54))
                self.darstellung.bild(self.zeichenflaeche,f"kostuem_{paar[1]}.jpg",pygame.Rect(r.right-62,r.y+8,54,54))
            self.darstellung.text(self.zeichenflaeche,"KIZUNA  •  "+self.uebersetzung("team."+self.team_name),r.center,19,GOLD,True)
            if not self.reduziert:
                for i in range(10):
                    x=round(640+math.cos(self.zeit*3+i*math.tau/10)*min(550,250+220*(1.65-self.team_zeit)))
                    y=round(355+math.sin(self.zeit*3+i*math.tau/10)*min(310,130+100*(1.65-self.team_zeit)))
                    self.darstellung.stern(self.zeichenflaeche,(x,y),8,True)
        if self.tutorial_sichtbar:
            self._zeichne_tutorial()
        if self.kapitel_intro and self.screen=="spiel":
            zeichne_intro(self)
        elif self.boss_tutorial_sichtbar and self.screen=="spiel":
            zeichne_boss_tutorial(self)
        elif not self.tutorial_sichtbar:
            zeichne_cutins(self)
        if self.hammer_zielauswahl:
            self.darstellung.text(
                self.zeichenflaeche,
                self.uebersetzung("spiel.hammer_ziel"),
                (BREITE // 2, 680),
                16,
                GOLD,
                True,
            )

    def _zeichne_popup(self):
        schritt=self.popup_schritt
        t=self.popup_zeit
        special=schritt.spezial_neu or schritt.spezial_aktiv
        paar=spezialteilnehmer(schritt)
        if len(paar)==2:
            # Barrierearme Alternative zur filmischen Doppelporträt-Sequenz.
            r=pygame.Rect(256,22,744,74)
            self.darstellung.panel(self.zeichenflaeche,r,(25,31,73),GOLD,17)
            for i,(typ,kraft) in enumerate(paar):
                bild=pygame.Rect(r.x+9+i*71,r.y+6,62,62)
                datei=f"figur_{typ}.jpg" if i==1 and typ==paar[0][0] else f"aktion_{typ}.jpg"
                if not self.darstellung.ausschnitt(self.zeichenflaeche,datei,bild):
                    self.darstellung.portraet(self.zeichenflaeche,bild,typ,reduziert=True)
                pygame.draw.rect(self.zeichenflaeche,FARBEN_FIGUREN[typ],bild,2,border_radius=4)
                self.darstellung.spezialsymbol(self.zeichenflaeche,(bild.right-10,bild.bottom-10),12,kraft)
            titel=(self.uebersetzung("team."+schritt.team) if schritt.team else
                   " + ".join(self.uebersetzung("spezial."+kraft) for _,kraft in paar))
            unter=" + ".join(self.uebersetzung("figur."+str(typ)) for typ,_ in paar)
            unter+="  ·  "+self.uebersetzung("spiel.bonus",punkte=schritt.punkte)
            for beschriftung,y,groesse,farbe in ((titel,r.y+12,24,GOLD),(unter,r.y+43,15,WEISS)):
                while groesse>11 and self.darstellung.schrift(groesse).size(beschriftung)[0]>r.w-169:
                    groesse-=1
                self.darstellung.text(self.zeichenflaeche,beschriftung,(r.x+154,y),groesse,farbe)
            return
        if schritt.kaskade>=2:
            titel=self.uebersetzung(f"spiel.kombi{min(4,schritt.kaskade)}")
            unter=f'{self.uebersetzung("spiel.kombos",anzahl=schritt.kaskade)} · {self.uebersetzung("spiel.bonus",punkte=schritt.punkte)}'
            farbe=(255,157,220) if schritt.kaskade>=3 else GOLD
        elif special:
            spezial=next(iter(special.values()))
            titel=self.uebersetzung("spiel.spezial_neu" if schritt.spezial_neu else "spiel.spezial_aktiv",name=self.uebersetzung(f"spezial.{spezial}"))
            unter=self.uebersetzung("spiel.bonus",punkte=schritt.punkte)
            farbe=CYAN
        elif schritt.kombinationen>1:
            titel=self.uebersetzung("spiel.mehrfach")
            unter=self.uebersetzung("spiel.bonus",punkte=schritt.punkte)
            farbe=GOLD
        else:
            return
        y=22 if self.reduziert else 20+int(10*max(0.,(t-.84)/.16))
        rect=pygame.Rect(260,y,500,70)
        self.darstellung.panel(self.zeichenflaeche,rect,(25,31,73),farbe,17)
        font=23
        while font>12 and self.darstellung.schrift(font).size(titel)[0]>397:
            font-=1
        if special:
            self.darstellung.spezialsymbol(self.zeichenflaeche,(289,y+35),20,next(iter(special.values())))
        else:
            self.darstellung.stern(self.zeichenflaeche,(289,y+35),19,True,not self.reduziert)
        self.darstellung.text(self.zeichenflaeche,titel,(528,y+20),font,farbe,True)
        self.darstellung.text(self.zeichenflaeche,unter,(528,y+48),15,WEISS,True)

    def _zeichne_bewegungen(self, schritt: Animationsschritt) -> None:
        """Zeichnet echte Bewegungen und Trefferpartikel vor dem nächsten Zug."""
        eingefroren = bool(self.cutin_zeit or self.wandel_zeit or not self._animationschritt_gestartet)
        t = 0.0 if eingefroren else min(1.0, max(0.0, self.animationszeit / schritt.dauer))
        treffer_sichtbar = schritt.art == "treffer" and not eingefroren
        weich = t*t*(3-2*t)
        alte_maske = self.zeichenflaeche.get_clip()
        self.zeichenflaeche.set_clip(pygame.Rect(self.brett_x, self.brett_y, TILE*8, TILE*8))
        for figur in schritt.figuren:
            z = figur.start[0] + (figur.ziel[0]-figur.start[0])*weich
            s = figur.start[1] + (figur.ziel[1]-figur.start[1])*weich
            groesse = TILE-12
            if schritt.art == "mischen":
                groesse = max(2, int(groesse * weich))
            if treffer_sichtbar and figur.ziel in schritt.treffer:
                groesse = max(1, int(groesse * (1-t*.95)))
            rect = pygame.Rect(0,0,groesse,groesse)
            rect.center = (round(self.brett_x+(s+.5)*TILE),round(self.brett_y+(z+.5)*TILE))
            self.darstellung.portraet(self.zeichenflaeche,rect,figur.typ,self.zeit,spezial=figur.spezial)
        if treffer_sichtbar:
            for (z,s),spezial in schritt.spezial_aktiv.items():
                x=self.brett_x+s*TILE+TILE//2; y=self.brett_y+z*TILE+TILE//2
                farbe=(120,244,255)
                breite=max(1,int(8*(1-t)))
                if spezial in ("linie_h","kreuz"):
                    pygame.draw.line(self.zeichenflaeche,farbe,(self.brett_x,y),(self.brett_x+TILE*8,y),breite)
                if spezial in ("linie_v","kreuz"):
                    pygame.draw.line(self.zeichenflaeche,farbe,(x,self.brett_y),(x,self.brett_y+TILE*8),breite)
                if spezial=="diagonal":
                    for richtung in (-1,1):
                        pygame.draw.line(self.zeichenflaeche,(150,252,185),(x-512,y-richtung*512),(x+512,y+richtung*512),breite)
                if spezial in ("explosion","nova","aura"):
                    pygame.draw.circle(self.zeichenflaeche,(255,145,201),(x,y),int(18+170*t),breite)
            for (z,s),spezial in schritt.spezial_neu.items():
                x=self.brett_x+s*TILE+TILE//2;y=self.brett_y+z*TILE+TILE//2
                pygame.draw.circle(self.zeichenflaeche,GOLD,(x,y),int(22+25*t),2)
            for z,s in schritt.treffer:
                x,y = self.brett_x+s*TILE+TILE//2, self.brett_y+z*TILE+TILE//2
                pygame.draw.circle(self.zeichenflaeche,GOLD,(x,y),max(2,int(5+35*t)),2)
                for k in range(8):
                    winkel = k*math.tau/8
                    distanz = 7+35*t
                    px,py = int(x+math.cos(winkel)*distanz),int(y+math.sin(winkel)*distanz)
                    pygame.draw.circle(self.zeichenflaeche, (GOLD,CYAN,(255,143,214))[k%3],(px,py),max(1,int(5*(1-t))))
        if treffer_sichtbar and schritt.punkte and schritt.treffer:
            z=sum(y for y,_ in schritt.treffer)/len(schritt.treffer)
            s=sum(x for _,x in schritt.treffer)/len(schritt.treffer)
            x=int(self.brett_x+(s+.5)*TILE);y=int(self.brett_y+(z+.5)*TILE-24*t)
            self.darstellung.text(self.zeichenflaeche,f"+{schritt.punkte}",(x+2,y+2),27,(7,24,49),True)
            self.darstellung.text(self.zeichenflaeche,f"+{schritt.punkte}",(x,y),27,GOLD,True)
        self.zeichenflaeche.set_clip(alte_maske)

    def _zeichne_tutorial(self) -> None:
        schicht = pygame.Surface((BREITE, HOEHE), pygame.SRCALPHA)
        schicht.fill((4, 10, 28, 185))
        self.zeichenflaeche.blit(schicht, (0, 0))
        self.darstellung.panel(self.zeichenflaeche, pygame.Rect(205, 100, 870, 520), (12,35,72), CYAN, 22)
        self.darstellung.text(self.zeichenflaeche,self.uebersetzung("spiel.tutorial_titel"),(640,153),34,GOLD,True)
        # Fünf kurze Schritte, einschließlich Zugang zu Akademie & Talenten.
        for i in range(5):
            y=190+i*62
            pygame.draw.circle(self.zeichenflaeche,(32,118,147),(259,y+16),18)
            self.darstellung.text(self.zeichenflaeche,str(i+1),(259,y+16),18,WEISS,True)
            self.darstellung.text_umgebrochen(self.zeichenflaeche,self.uebersetzung(f"spiel.tutorial_schritt{i+1}"),(296,y),720,21,WEISS)
        self.darstellung.taste(self.zeichenflaeche,TUTORIAL_SKIP,self.uebersetzung("spiel.tutorial_skip"),self._hover(TUTORIAL_SKIP),groesse=20)
        self.darstellung.taste(self.zeichenflaeche,TUTORIAL_AKADEMIE,self.uebersetzung("spiel.tutorial_akademie"),self._hover(TUTORIAL_AKADEMIE),groesse=17)
        self.darstellung.taste(self.zeichenflaeche,TUTORIAL_OK,self.uebersetzung("spiel.tutorial_ok"),True,groesse=20)

    def _zeichne_pause(self) -> None:
        if self.spiel is not None:
            self._zeichne_spielfeld()
        schicht = pygame.Surface((BREITE, HOEHE), pygame.SRCALPHA)
        schicht.fill((4, 10, 28, 190))
        self.zeichenflaeche.blit(schicht, (0, 0))
        self.darstellung.panel(
            self.zeichenflaeche, pygame.Rect(390, 140, 500, 510)
        )
        labels = (
            "spiel.fortsetzen",
            "menue.shop",
            "spiel.neustart",
            "menue.level",
            "menue.hauptmenue",
            "menue.beenden",
        )
        for index, schluessel in enumerate(labels):
            rechteck = PAUSEN_TASTEN[index]
            self.darstellung.taste(
                self.zeichenflaeche,
                rechteck,
                self.uebersetzung(schluessel),
                index == self.fokus or self._hover(rechteck),
            )

    def _zeichne_shop(self) -> None:
        self.darstellung.hintergrund(self.zeichenflaeche, self.zeit, self.reduziert, "shop")
        self._zeichne_kopfzeile(
            self.uebersetzung("shop.titel"),
            self.uebersetzung(
                "shop.guthaben", muenzen=self.speicherung.daten["muenzen"]
            ),
        )
        for index, produkt in enumerate(POWERUPS):
            x = 45 + index * 292
            karte = pygame.Rect(x, 174, 270, 388)
            self.darstellung.panel(
                self.zeichenflaeche,
                karte,
                (14, 58, 96),
                GOLD if self.shop_auswahl == index else (67, 154, 187),
            )
            if self.shop_licht and self.shop_auswahl == index:
                pygame.draw.rect(
                    self.zeichenflaeche,
                    (255, 227, 155),
                    karte,
                    3,
                    border_radius=18,
                )
            symbol = pygame.Rect(x + 70, 190, 130, 130)
            self.darstellung.panel(
                self.zeichenflaeche, symbol, (10, 40, 76), GOLD, 15
            )
            self.darstellung.powerup_symbol(
                self.zeichenflaeche, symbol.inflate(-12, -12), produkt
            )
            self.darstellung.text(
                self.zeichenflaeche,
                self.uebersetzung(POWERUP_NAMEN[produkt]),
                (x + 135, 338),
                18,
                WEISS,
                True,
            )
            self.darstellung.text_umgebrochen(
                self.zeichenflaeche, self.uebersetzung(POWERUP_WIRKUNGEN[produkt]),
                (x+18, 360), 234, 16, (198,225,238)
            )
            self.darstellung.text(
                self.zeichenflaeche,
                self.uebersetzung("shop.preis", preis=POWERUP_PREISE[produkt]),
                (x + 135, 420),
                16,
                GOLD,
                True,
            )
            self.darstellung.text(
                self.zeichenflaeche,
                self.uebersetzung(
                    "shop.bestand",
                    anzahl=self.speicherung.daten["inventar"][produkt],
                ),
                (x + 135, 450),
                15,
                WEISS,
                True,
            )
            taste = pygame.Rect(x + 24, 478, 222, 52)
            self.darstellung.taste(
                self.zeichenflaeche,
                taste,
                self.uebersetzung("shop.kaufen"),
                self._hover(taste) or self.shop_auswahl == index,
            )
        self.darstellung.panel(
            self.zeichenflaeche,
            pygame.Rect(928, 174, 305, 388),
            (13, 53, 89),
        )
        self._zeichne_shopkeeper(pygame.Rect(1000, 203, 160, 181))
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung("laden.shopkeeper"),
            (1080, 403),
            18,
            CYAN,
            True,
        )
        self.darstellung.text_umgebrochen(self.zeichenflaeche,self.uebersetzung(self.shopkeeper_text),(948,439),268,16,WEISS)
        zurueck = pygame.Rect(1080, 632, 155, 50)
        self.darstellung.taste(
            self.zeichenflaeche,
            zurueck,
            self.uebersetzung("menue.zurueck"),
            self._hover(zurueck),
        )
        if self.status_schluessel and self.status_zeit > 0:
            self.darstellung.text(
                self.zeichenflaeche,
                self.uebersetzung(self.status_schluessel, **self.status_werte),
                (640, 598),
                17,
                GOLD,
                True,
            )
        if self.kauf_auswahl:
            schicht = pygame.Surface((BREITE, HOEHE), pygame.SRCALPHA)
            schicht.fill((4, 10, 28, 200))
            self.zeichenflaeche.blit(schicht, (0, 0))
            self.darstellung.panel(
                self.zeichenflaeche, pygame.Rect(350, 270, 580, 240)
            )
            produkt = self.kauf_auswahl
            nachricht = self.uebersetzung(
                "shop.kaufbestaetigung",
                produkt=self.uebersetzung(POWERUP_NAMEN[produkt]),
                preis=POWERUP_PREISE[produkt],
            )
            self.darstellung.text_umgebrochen(self.zeichenflaeche,nachricht,(390,305),500,20,WEISS)
            bestaetigen = pygame.Rect(438, 410, 195, 55)
            abbrechen = pygame.Rect(647, 410, 195, 55)
            self.darstellung.taste(
                self.zeichenflaeche,
                bestaetigen,
                self.uebersetzung("shop.bestaetigen"),
                self._hover(bestaetigen),
                groesse=16,
            )
            self.darstellung.taste(
                self.zeichenflaeche,
                abbrechen,
                self.uebersetzung("shop.abbrechen"),
                self._hover(abbrechen),
                groesse=16,
            )

    def _zeichne_shopkeeper(self, rechteck: pygame.Rect) -> None:
        bob = 0 if self.reduziert else int(math.sin(self.zeit*1.1)*3)
        self.darstellung.portraet(self.zeichenflaeche, pygame.Rect(rechteck.x, rechteck.y+bob, rechteck.width, rechteck.width), 0, self.zeit, reduziert=self.reduziert)

    def _zeichne_einstellungen(self) -> None:
        self.darstellung.hintergrund(self.zeichenflaeche, self.zeit, self.reduziert)
        self._zeichne_kopfzeile(self.uebersetzung("einstellung.titel"))
        werte = self.speicherung.daten["einstellungen"]
        sprache = self.uebersetzung(
            "sprache.de" if self.sprache.sprache == "de" else "sprache.en"
        )
        zeilen = (
            self.uebersetzung("einstellung.sprache", sprache=sprache),
            self.uebersetzung("einstellung.musik", wert=int(werte["musik"] * 100)),
            self.uebersetzung("einstellung.effekte", wert=int(werte["effekte"] * 100)),
            self.uebersetzung(
                "einstellung.stumm",
                status=self.uebersetzung(
                    "einstellung.an" if werte["stummschaltung"] else "einstellung.aus"
                ),
            ),
            self.uebersetzung(
                "einstellung.vollbild",
                status=self.uebersetzung(
                    "einstellung.an" if self.vollbild else "einstellung.aus"
                ),
            ),
            self.uebersetzung(
                "einstellung.bewegung",
                status=self.uebersetzung(
                    "einstellung.an"
                    if werte["reduzierte_bewegung"]
                    else "einstellung.aus"
                ),
            ),
            self.uebersetzung("einstellung.stimmen",status=self.uebersetzung("einstellung.an" if werte.get("stimmen",True) else "einstellung.aus")),
        )
        for index, inhalt in enumerate(zeilen):
            rechteck = pygame.Rect(140, 146 + index * 66, 790, 54)
            self.darstellung.panel(
                self.zeichenflaeche,
                rechteck,
                (15, 55, 92),
                CYAN if index == self.settings_fokus else (63, 141, 174),
                12,
            )
            self.darstellung.text(
                self.zeichenflaeche, inhalt, (rechteck.x + 21, rechteck.y + 17), 18, WEISS
            )
        for index, schluessel in ((1, "musik"), (2, "effekte")):
            y = 226 if index == 1 else 292
            pygame.draw.rect(
                self.zeichenflaeche, (45, 92, 130), pygame.Rect(935, y, 150, 26), border_radius=12
            )
            pygame.draw.rect(
                self.zeichenflaeche,
                CYAN,
                pygame.Rect(935, y, int(150 * werte[schluessel]), 26),
                border_radius=12,
            )
        self.darstellung.panel(self.zeichenflaeche,pygame.Rect(945,376,265,195),(15,39,78),CYAN,14)
        self.darstellung.text(self.zeichenflaeche,self.uebersetzung("einstellung.voicepaket"),(1077,398),17,CYAN,True)
        status="einstellung.stimmen_standard" if self.audio.standardstimmen else "einstellung.stimmen_geladen" if self.audio.stimmen else "einstellung.stimmen_fehlen"
        self.darstellung.text_umgebrochen(self.zeichenflaeche,self.uebersetzung(status),(962,430),233,15,WEISS)
        probe=pygame.Rect(950,510,250,48)
        self.darstellung.taste(self.zeichenflaeche,probe,self.uebersetzung("einstellung.stimmprobe")+" · "+str(self.stimmenprobe+1)+"/5",self._hover(probe),
            not self.audio.stimmen or not werte.get("stimmen",True) or werte["stummschaltung"],groesse=16)
        taste = pygame.Rect(1030, 632, 205, 48)
        self.darstellung.taste(
            self.zeichenflaeche,
            taste,
            self.uebersetzung("menue.zurueck"),
            self._hover(taste),
        )

    def _zeichne_bestenliste(self) -> None:
        self.darstellung.hintergrund(self.zeichenflaeche, self.zeit, self.reduziert)
        self._zeichne_kopfzeile(self.uebersetzung("bestliste.titel"))
        self.darstellung.panel(
            self.zeichenflaeche, pygame.Rect(180, 140, 920, 460)
        )
        eintraege=sorted(self.speicherung.daten.get("rangliste",[]),key=lambda e:(e["punkte"],e["sterne"]),reverse=True)
        for x,key in ((290,"bestliste.name"),(610,"bestliste.level"),(760,"bestliste.punkte"),(935,"bestliste.sterne")):
            self.darstellung.text(self.zeichenflaeche,self.uebersetzung(key),(x,162),17,CYAN)
        if not eintraege:
            self.darstellung.text(self.zeichenflaeche,self.uebersetzung("bestliste.leer"),(640,350),23,CYAN,True)
        for i,eintrag in enumerate(eintraege[:8]):
            y=201+i*45
            pygame.draw.rect(self.zeichenflaeche,(20,54,93) if i%2==0 else (11,40,78),pygame.Rect(205,y,870,40),border_radius=9)
            farbe=GOLD if i==0 else WEISS
            self.darstellung.text(self.zeichenflaeche,str(i+1),(235,y+9),18,farbe)
            self.darstellung.text(self.zeichenflaeche,eintrag["name"],(290,y+9),18,farbe)
            self.darstellung.text(self.zeichenflaeche,str(eintrag["level"]),(610,y+9),18,farbe)
            self.darstellung.text(self.zeichenflaeche,str(eintrag["punkte"]),(760,y+9),18,farbe)
            for k in range(3):
                self.darstellung.stern(self.zeichenflaeche,(948+29*k,y+20),13,k<eintrag["sterne"])
        self.darstellung.text(self.zeichenflaeche,self.uebersetzung("bestliste.legacy"),(640,578),13,(173,204,226),True)
        taste = pygame.Rect(1020, 640, 200, 48)
        self.darstellung.taste(
            self.zeichenflaeche,
            taste,
            self.uebersetzung("menue.zurueck"),
            self._hover(taste),
        )

    def _zeichne_ergebnis(self) -> None:
        if self.spiel is None:
            return
        self.darstellung.hintergrund(self.zeichenflaeche, self.zeit, self.reduziert)
        self.darstellung.panel(
            self.zeichenflaeche, pygame.Rect(310, 156, 660, 470)
        )
        gewonnen = self.spiel.gewonnen
        if gewonnen and not self.reduziert:
            for i in range(20):
                x = 340 + (i*119)%600
                y = 160 + int((i*37-self.zeit*38)%440)
                r = 2+int((math.sin(self.zeit*3+i)+1)*1.5)
                pygame.draw.polygon(self.zeichenflaeche,(GOLD,CYAN,(255,155,205))[i%3],[(x,y-r),(x+r,y),(x,y+r),(x-r,y)])
        titel = (
            self.uebersetzung("modus.lauf_beendet") if self.spiel.level.modus=="endlos" else self.uebersetzung("spiel.kampagnenende")
            if gewonnen and self.level_nummer == 20
            else self.uebersetzung("boss.niederlage" if self.spiel.hueter_max and self.spiel.bindung_lp<=0 else "spiel.sieg" if gewonnen else "spiel.niederlage")
        )
        self.darstellung.text(
            self.zeichenflaeche, titel, (640, 224), 29, GOLD if gewonnen else WEISS, True
        )
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung("spiel.level", nummer=self.level_nummer) if self.spiel.level.modus=="kampagne" else self.uebersetzung(self.spiel.level.kapitel),
            (640, 288),
            22,
            CYAN,
            True,
        )
        self.darstellung.text(
            self.zeichenflaeche,
            f"{self.uebersetzung('spiel.punkte')}: {self.spiel.punkte}",
            (640, 327),
            21,
            WEISS,
            True,
        )
        sterne = self._starzahl(self.spiel.level,self.spiel.punkte) if gewonnen else 0
        for i,schwelle in enumerate(self.spiel.level.sterne):
            aktiv=i<sterne and (self.reduziert or i<self.sterne_gezeigt)
            lokaltime=self.ergebnis_zeit-(.10+.35*i)
            puls=0 if self.reduziert or not aktiv else int(9*max(0.,1-lokaltime/.32))
            self.darstellung.stern(self.zeichenflaeche,(530+110*i,390),37+puls,aktiv,aktiv and not self.reduziert)
            self.darstellung.text(self.zeichenflaeche,str(schwelle),(530+110*i,442),14,GOLD if aktiv else (181,204,228),True)
        if gewonnen:
            self.darstellung.text(
                self.zeichenflaeche,
                self.uebersetzung(
                    "spiel.praemie" if self.spiel.level.modus!="endlos" else "modus.rekord",
                    muenzen=self.abschluss_belohnung, punkte=self.speicherung.daten["zusatzrekorde"].get("endlos",0),
                ),
                (640, 471),
                17,
                GOLD,
                True,
            )
        linke_taste = pygame.Rect(420, 510, 210, 54)
        rechte_taste = pygame.Rect(650, 510, 210, 54)
        beschriftung = (
            "spiel.nochmal"
            if self.spiel.level.modus!="kampagne"
            else "spiel.nochmal"
            if not gewonnen
            else "menue.zurueck"
            if self.level_nummer == 20
            else "spiel.naechstes"
        )
        self.darstellung.taste(
            self.zeichenflaeche,
            linke_taste,
            self.uebersetzung(beschriftung),
            self._hover(linke_taste),
            groesse=17,
        )
        self.darstellung.taste(
            self.zeichenflaeche,
            rechte_taste,
            self.uebersetzung("menue.level" if self.spiel.level.modus=="kampagne" else "menue.zurueck"),
            self._hover(rechte_taste),
            groesse=17,
        )

        if gewonnen and self.ressourcen_belohnung:
            ressourcenleiste(self,self.ressourcen_belohnung,399,582,165,True)

    def _zeichne_beenden_bestaetigung(self) -> None:
        schicht = pygame.Surface((BREITE, HOEHE), pygame.SRCALPHA)
        schicht.fill((4, 10, 28, 205))
        self.zeichenflaeche.blit(schicht, (0, 0))
        self.darstellung.panel(
            self.zeichenflaeche, pygame.Rect(390, 290, 500, 205)
        )
        self.darstellung.text_umgebrochen(self.zeichenflaeche,self.uebersetzung("status.level_verlassen" if self.abbruch_ziel=="menue" else "status.beenden"),(421,322),438,20,WEISS)
        self.darstellung.taste(
            self.zeichenflaeche, pygame.Rect(470, 410, 150, 52), self.uebersetzung("status.ja")
        )
        self.darstellung.taste(
            self.zeichenflaeche, pygame.Rect(650, 410, 150, 52), self.uebersetzung("status.nein")
        )

    def _rendern(self) -> None:
        self.darstellung.kostueme=set(self.speicherung.daten["kostueme"])
        if self.screen == "profil":
            self._zeichne_profil()
        elif self.screen == "sprache":
            self._zeichne_sprachauswahl()
        elif self.screen == "menue":
            self._zeichne_menue()
        elif self.screen == "level":
            self._zeichne_levelauswahl()
        elif self.screen == "spiel":
            self._zeichne_spielfeld()
        elif self.screen == "pause":
            self._zeichne_pause()
        elif self.screen == "shop":
            self._zeichne_shop()
        elif self.screen == "einstellungen":
            self._zeichne_einstellungen()
        elif self.screen == "bestenliste":
            self._zeichne_bestenliste()
        elif self.screen == "ergebnis":
            self._zeichne_ergebnis()
        elif self.screen == "sammlung":
            zeichne_sammlung(self)
        elif self.screen == "missionen":
            zeichne_missionen(self)
        elif self.screen=="stadt":zeichne_stadt(self)
        elif self.screen=="talente":zeichne_talente(self)
        elif self.screen == "soundtrack":
            zeichne_soundtrack(self)
        elif self.screen=="modi":zeichne_modi(self)
        elif self.screen=="festival":zeichne_feste(self)
        elif self.screen=="atelier":zeichne_atelier(self)
        elif self.screen=="teams":zeichne_teams(self)
        elif self.screen=="endlosliste":zeichne_endlosliste(self)
        elif self.screen=="story":zeichne_story(self)
        elif self.screen=="akademie" and self.akademie is not None:self.akademie.zeichnen()
        elif self.screen in ("narrativ","storyarchiv","begegnungen"):self.narrativ.zeichnen()
        if self.abbruch_bestaetigen:
            self._zeichne_beenden_bestaetigung()
        if not self.reduziert:
            for x,y,start in self.klickpartikel:
                t = (self.zeit-start)/.32
                for index in range(7):
                    winkel = index*math.tau/7
                    radius = 4+24*t
                    px,py = int(x+math.cos(winkel)*radius),int(y+math.sin(winkel)*radius)
                    pygame.draw.circle(self.zeichenflaeche,(CYAN,GOLD,(255,145,205))[index%3],(px,py),max(1,int(3*(1-t))))
        if self.uebergangszeit > 0 and not self.reduziert:
            uebergang = pygame.Surface((BREITE, HOEHE), pygame.SRCALPHA)
            uebergang.fill((6,16,43,int(115*self.uebergangszeit/.22)))
            self.zeichenflaeche.blit(uebergang,(0,0))
        fenster_breite, fenster_hoehe = self.fenster.get_size()
        skalierung = min(fenster_breite / BREITE, fenster_hoehe / HOEHE)
        zielgroesse = (
            max(1, int(BREITE * skalierung)),
            max(1, int(HOEHE * skalierung)),
        )
        skaliert = self.zeichenflaeche if zielgroesse == (BREITE, HOEHE) else pygame.transform.smoothscale(self.zeichenflaeche, zielgroesse)
        self.fenster.fill((2, 8, 22))
        self.fenster.blit(
            skaliert,
            ((fenster_breite - zielgroesse[0]) // 2, (fenster_hoehe - zielgroesse[1]) // 2),
        )
        pygame.display.flip()

    def laufen(self) -> None:
        while self.aktiv:
            self.delta = min(self.clock.tick(60) / 1000.0, 0.05)
            self.fps = self.clock.get_fps()
            self._ereignisse_verarbeiten()
            self._update()
            self._rendern()
        pygame.quit()


def starte_spiel() -> None:
    """Startet die Anwendung und protokolliert unerwartete Fehler sichtbar."""
    handler: RotatingFileHandler | None = None
    log_fehler: OSError | None = None
    datenpfad = Path(
        os.environ.get(
            "LOCALAPPDATA",
            str(Path.home() / ".local" / "share"),
        )
    ) / "KizunaAstralBloom" / "logs"
    try:
        datenpfad.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(
            datenpfad / "spiel.log",
            maxBytes=1_000_000,
            backupCount=3,
            encoding="utf-8",
        )
    except OSError as fehler:
        log_fehler = fehler
    handlers: list[logging.Handler] = [logging.StreamHandler()]
    if handler is not None:
        handlers.append(handler)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=handlers,
    )
    if log_fehler is not None:
        LOGGER.warning(
            "Rotierende Logdatei nicht verfuegbar; nur Konsolenausgabe: %s",
            log_fehler,
        )
    try:
        Anwendung().laufen()
    except (OSError, pygame.error, ValueError, RuntimeError):
        LOGGER.exception("Kizuna: Astral Bloom konnte nicht gestartet werden.")
        raise
