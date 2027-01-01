"""Pygame-Einstieg, Menues und Eingabe fuer Kizuna: Astral Bloom."""

import logging
from logging.handlers import RotatingFileHandler
import math
import os
from pathlib import Path
import pygame

from spiel.audio import Audio, STARTWELT
from spiel.haven_interaktion import HavenInteraktion
from spiel.havenklang import HavenKlang
from spiel.haven_rundgang import HavenRundgang
from spiel.haven_ereignisse import HavenEreignisse
from spiel.haven_begegnungen import HavenBegegnungen
from spiel.haven_entwicklung import HavenEntwicklung
from spiel.einstiegsoberflaeche import einstieg_oeffnen, einstieg_taste, einstieg_klick, einstieg_aktualisieren, zeichne_einstieg
from spiel.expeditionsoberflaeche import expedition_oeffnen, expedition_taste, expedition_klick, zeichne_expeditionen
from spiel.erinnerungsalbum import album_oeffnen, album_taste, album_klick, zeichne_album
from spiel.weltoberflaeche import (MENUE_TASTEN, LEVEL_TASTEN, SAMMEL_TASTEN, SAMMLUNG_AVATAR, ZURUECK, INTRO_OK, MUSIK_TASTE, MUSIK_ZEILEN, MUSIK_WELTEN, WELTTHEMEN, zeichne_soundtrack, zeichne_hauptmenue, zeichne_weltkarte, zeichne_sammlung, zeichne_missionen, zeichne_intro)
from spiel.effekte import Bildschirmeffekte, PRIORITAET, spezialteilnehmer
from spiel.ultimateoberflaeche import (ULTIMATE_CUTIN_DAUER, ULTIMATE_TASTATUR, ULTIMATE_AKADEMIE,
    ultimate_tasten, zeichne_ultimate_cutin, zeichne_ultimate_banner, UltimateTraining,
    ultimate_cutin_dauer, ultimate_cutin_sprachzeit, KINOSKIP_TASTE,
    ist_kinosequenz, kino_deckt_brett, kino_ton_start)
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
from spiel.fortschritt import spieler_xp
from spiel.siegesoberflaeche import (ErgebnisFortschritt, zeichne_ergebnis, ergebnis_tasten,
    naechstes_level, wiederholen_angeboten, sichtbare_sterne, waehle_siegesbild)
from spiel.heldenoberflaeche import (garderobe_oeffnen, garderobe_taste, garderobe_klick, zeichne_garderobe)
from spiel.kampfoberflaeche import NORMAL_ABSCHLUSS, NORMAL_POWERUP_TASTEN, NORMAL_PAUSE, zeichne_kampf
from spiel.bossarena import (BOSS_BRETT, BOSS_PAUSE, BOSS_POWERUP_TASTEN,
                            BOSS_AUFTRITT_DAUER, BOSS_SIEG_DAUER, zeichne_bossarena)
from spiel.spielmodi import zusatzlevel, rekord_schluessel, standard_atelier, SAISONEN, festival_fortschritt
from spiel.festivaloberflaeche import festival_oeffnen, festival_taste, festival_klick, zeichne_festival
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
# Vorhandene Namen auswählbar machen, damit kein Tippfehler versehentlich
# ein weiteres Profil mit neuem Abenteuer erzeugt.
PROFIL_ZURUECK = pygame.Rect(285, 565, 53, 38)
PROFIL_VOR = pygame.Rect(942, 565, 53, 38)
PROFIL_NAMEN = tuple(pygame.Rect(348 + i * 198, 565, 188, 38) for i in range(3))
PROFIL_NEUER_NAME = pygame.Rect(906, 326, 90, 63)
LEVEL_ABSCHLUSS = NORMAL_ABSCHLUSS
STARTBILD_DAUER = 2.0
PAUSEN_TASTEN = tuple(pygame.Rect(452, 205+i*65, 376, 51) for i in range(6))
TUTORIAL_SKIP = pygame.Rect(255, 515, 240, 58)
TUTORIAL_AKADEMIE = pygame.Rect(515, 515, 250, 58)
TUTORIAL_OK = pygame.Rect(785, 515, 240, 58)
BRETT_X = 363
BRETT_Y = 108
POWERUP_PREISE = {"hammer": 50, "zeitkristall": 150, "sternenwirbel": 100, "astralsegen": 250}
SHOP_KARTEN = tuple(pygame.Rect(26+i*246, 174, 236, 388) for i in range(4))
SHOP_KAUF_TASTEN = tuple(pygame.Rect(r.x+15,478,r.w-30,52) for r in SHOP_KARTEN)
# Zwei übersichtliche Spalten: Anzeige und Sprache links, Audio rechts.
_EINSTELLUNG_LINKS = (0, 4, 5, 7)
_EINSTELLUNG_RECHTS = (1, 2, 3, 6)
EINSTELLUNG_ZEILEN = tuple(
    pygame.Rect(66 if i in _EINSTELLUNG_LINKS else 660,
                202 + 94 * (_EINSTELLUNG_LINKS.index(i) if i in _EINSTELLUNG_LINKS
                            else _EINSTELLUNG_RECHTS.index(i)), 554, 72)
    for i in range(8)
)
KINOMODI = ("voll", "kurz", "sofort")
EINSTELLUNG_REGLER = {name: pygame.Rect(EINSTELLUNG_ZEILEN[i].right-190,
                                       EINSTELLUNG_ZEILEN[i].centery-10, 168, 20)
                      for name,i in (("musik",1),("effekte",2))}
CREDITS_TASTE = pygame.Rect(826,632,190,48)
CREDITS_ZURUECK = pygame.Rect(1030,632,205,48)

POWERUP_NAMEN = {
    "hammer": "shop.hammer",
    "zeitkristall": "shop.zeitkristall",
    "sternenwirbel": "shop.wirbel",
    "astralsegen": "shop.segen",
}
POWERUP_WIRKUNGEN = {
    "hammer": "shop.hammer_wirkung",
    "zeitkristall": "shop.zeit_wirkung",
    "sternenwirbel": "shop.wirbel_wirkung",
    "astralsegen": "shop.segen_wirkung",
}


class Anwendung:
    """Einzelne, zeitbasierte Pygame-Hauptschleife mit skalierbarer Zeichenflaeche."""

    def __init__(self) -> None:
        pygame.mixer.pre_init(44100,-16,2,512)
        pygame.init()
        pygame.display.set_caption("KIZUNA: Astral Bloom – Living Astral World")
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
        from spiel.entwickleroberflaeche import EntwicklerOberflaeche
        self.entwickler = EntwicklerOberflaeche(self)
        # Das alte Titelmotiv ist nur beim tatsächlichen Spielstart sichtbar.
        self.startbild_zeit = STARTBILD_DAUER
        self.narrativ = NarrativOberflaeche(self)
        self.akademie = None
        self.ultimate_training = None
        self.bindungsoberflaeche = None
        self.name_eingabe = self.speicherung.daten.get("spielername","")
        self.name_fehler = False
        self.profil_sprache_wahl = None
        self.profil_seite = 0
        self.einstieg = None
        pygame.key.stop_text_input()
        self.popup_schritt = None
        self.popup_zeit = 0.0
        self.boss_info=None
        self.boss_info_zeit=0.0
        self.ergebnis_zeit = 0.0
        self.ergebnis_fortschritt = ErgebnisFortschritt()
        self.ergebnis_fokus = 0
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
        self._haven_stadt_fahrt = False
        self.haven_interaktion = HavenInteraktion(self)
        self.havenklang = HavenKlang()
        self.haven_rundgang = HavenRundgang(self)
        self.haven_ereignisse = HavenEreignisse(self)
        self.haven_begegnungen = HavenBegegnungen(self)
        self.haven_entwicklung = HavenEntwicklung(self)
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
        self.cutin_ultimate_typ = -1
        self.cutin_dauer = 0.
        self.cutin_stimme_gespielt = False
        self.wandel_zeit=0.
        self.boss_auftritt_zeit = 0.0
        self.boss_sieg_zeit = 0.0
        self.boss_letzte_phase = 1
        self._boss_auftritt_offen = False
        self._boss_sieg_offen = False
        self.ressourcen_belohnung={}
        self.settings_fokus = 0
        self.level_nummer = 1
        self.spiel: Spielzustand | None = None
        self.auswahl: tuple[int, int] | None = None
        self.hammer_zielauswahl = False
        self.astralsegen_zielauswahl = False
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
        self.audio.setze_ultimate_varianten({str(typ): einstellungen.get(f"stimme_{typ}","standard") for typ in (0,2)})

    @property
    def bossarena(self):
        return bool(self.spiel and self.spiel.hueter_max)

    @property
    def brett_x(self):
        return BOSS_BRETT.x if self.bossarena else BRETT_X

    @property
    def brett_y(self):
        return BOSS_BRETT.y if self.bossarena else BRETT_Y

    @property
    def abschluss_rechteck(self):
        return pygame.Rect(862,632,372,45) if self.bossarena else LEVEL_ABSCHLUSS

    @property
    def startbild_aktiv(self) -> bool:
        return self.screen == "profil" and self.startbild_zeit > 0

    def _startbild_aktualisieren(self, delta: float) -> None:
        """Eine echte Sekunde ohne blockierendes Warten; danach Namenseingabe."""
        if not self.startbild_aktiv:
            return
        self.startbild_zeit = max(0.0, self.startbild_zeit - max(0.0, delta))
        if self.startbild_zeit <= 1e-9:
            self.startbild_zeit = 0.0
            pygame.key.start_text_input()

    @property
    def reduziert(self) -> bool:
        return bool(
            self.speicherung.daten["einstellungen"]["reduzierte_bewegung"]
        )

    @property
    def _haven_tageszeit(self):
        # Profilbezogen, nicht in der Renderfunktion gespeichert.
        return self.speicherung.daten["einstellungen"].get("haven_tageszeit", "auto")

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
        # Die Sprachauswahl vor der Namensbestätigung ist nur ein Entwurf,
        # damit das bisher aktive Profil nicht verändert wird.
        if self.screen == "profil":
            self.profil_sprache_wahl = sprache
            return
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
            vorhanden = self.speicherung.profil_laden(self.name_eingabe,self.profil_sprache_wahl)
        except (OSError,ValueError):
            LOGGER.exception("Profil konnte nicht geladen werden.")
            self.meldung("status.speicherfehler")
            return
        # Kein temporärer Kampf, Dialog, Auswahl- oder Audiostatus wird
        # von einem Spieler auf einen anderen übertragen.
        self.audio.stimmen_zuruecksetzen()
        self.havenklang.stopp()
        self.haven_rundgang.zuruecksetzen()
        self.haven_ereignisse.reset()
        self.haven_begegnungen.reset()
        self.haven_entwicklung.reset()
        self.haven_interaktion.zuruecksetzen()
        self.haven_interaktion.gruss_varianten = [0]*7
        self._haven_stadt_fahrt = False
        self._animationsfolge_zuruecksetzen()
        self.bildschirmeffekte.zuruecksetzen()
        self._bosskino_zuruecksetzen()
        self.spiel = None
        self.narrativ = NarrativOberflaeche(self)
        self.akademie = self.ultimate_training = self.bindungsoberflaeche = self.einstieg = None
        self.gesehene_kapitel.clear()
        self.gesehene_hueter.clear()
        self.kapitel_intro = self.boss_tutorial_sichtbar = self.tutorial_sichtbar = False
        self.hammer_zielauswahl = self.astralsegen_zielauswahl = False
        self.kauf_auswahl = self.auswahl = self.hinweis_zug = self.wisch_start = None
        if hasattr(self,"_keyboard_first"): del self._keyboard_first
        self.abschluss_verarbeitet = False
        self.abbruch_bestaetigen = False
        self.popup_schritt = None
        self.fokus = self.stadt_fokus = self.talent_fokus = self.fest_fokus = 0
        self.sammlung_fokus = self.speicherung.daten["avatar"]
        self.level_fokus = min(19,self.speicherung.daten["freigeschaltet"]-1)
        self.atelier_daten = deepcopy(self.speicherung.daten["atelier"])
        self.sprache.setze(self.speicherung.daten["sprache"])
        self.audio_einstellungen_aktualisieren()
        vollbild = bool(self.speicherung.daten["einstellungen"]["vollbild"])
        if self.vollbild != vollbild:
            self.vollbild = vollbild
            self.fenster = (pygame.display.set_mode((0,0),pygame.FULLSCREEN) if vollbild
                            else pygame.display.set_mode(self._standard_fenstergroesse(),pygame.RESIZABLE))
        pygame.key.stop_text_input()
        self.startbild_zeit = 0.0
        self.name_fehler=False
        self.profil_sprache_wahl=None
        self.name_eingabe=self.speicherung.daten["spielername"]
        self.status_zeit=0.
        self.status_schluessel=None
        self.screen="menue"
        self._charakter_ruf(self.sammlung_fokus, "gruss")

    def _charakter_ruf(self, typ, ereignis):
        self.audio.stimmen_kontext("figur")
        self.audio.figurenstimme(typ, ereignis, vorschau=True)

    def _profil_oeffnen(self) -> None:
        self.name_eingabe=self.speicherung.daten.get("spielername","")
        self.name_fehler=False
        self.profil_sprache_wahl=None
        self.profil_seite = 0
        self.screen="profil"
        self.startbild_zeit = 0.0  # Ein Profilwechsel ist kein Neustart.
        pygame.key.start_text_input()

    def _profil_namen_seite(self):
        namen = self.speicherung.profil_namen()
        letzte = max(0, (len(namen) - 1) // len(PROFIL_NAMEN))
        self.profil_seite = max(0, min(letzte, self.profil_seite))
        anfang = self.profil_seite * len(PROFIL_NAMEN)
        return namen[anfang:anfang + len(PROFIL_NAMEN)], letzte

    def _profil_name_waehlen(self, name):
        # Auswahl füllt nur das Namensfeld. Erst "Spielstand laden" schaltet
        # das Profil; man kann vorher unverändert eine andere Wahl treffen.
        self.name_eingabe = name
        self.name_fehler = False

    def _bindung_oeffnen(self, typ: int, rueckkehr: str = "sammlung") -> None:
        """Begegnungen aus Stadt und Heldenportal nutzen dieselbe Oberfläche."""
        from spiel.bindungsoberflaeche import BindungsOberflaeche
        self.sammlung_fokus = typ
        self.bindungsoberflaeche = BindungsOberflaeche(self, typ, rueckkehr=rueckkehr)
        self.screen = "bindung"

    def _sprache_taste(self) -> None:
        self.darstellung.taste(self.zeichenflaeche,SPRACHE_TASTE,"",self._hover(SPRACHE_TASTE))
        self.darstellung.flagge(self.zeichenflaeche,pygame.Rect(SPRACHE_TASTE.x+13,SPRACHE_TASTE.y+11,31,20),self.sprache.sprache)
        self.darstellung.text(self.zeichenflaeche,self.sprache.sprache.upper(),(SPRACHE_TASTE.x+83,SPRACHE_TASTE.centery),18,WEISS,True)

    def _abbruch_bestaetigt(self) -> None:
        self.abbruch_bestaetigen=False
        self.audio.kino_aoi_stop()
        self.audio.stimmen_zuruecksetzen()
        if self.abbruch_ziel=="menue":
            self._animationsfolge_zuruecksetzen()
            self.popup_schritt=None
            self.bildschirmeffekte.zuruecksetzen()
            self.spiel=None
            self._bosskino_zuruecksetzen()
            self.kapitel_intro=False
            self.boss_tutorial_sichtbar=False
            self.tutorial_sichtbar=False
            self.hammer_zielauswahl=False
            self.astralsegen_zielauswahl=False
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
        if nummer == 1 and not self.speicherung.daten.get("einstieg_abgeschlossen",False):
            einstieg_oeffnen(self)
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
        self._bosskino_zuruecksetzen()
        self._boss_auftritt_offen = self.bossarena
        self._boss_sieg_offen = self.bossarena
        self.ressourcen_belohnung={}
        self.ergebnis_fortschritt = ErgebnisFortschritt()
        self.ergebnis_fokus = 0
        self.boss_tutorial_sichtbar=level.modus=="kampagne" and nummer==4 and not self.speicherung.daten["boss_tutorial_gesehen"]
        self.boss_tutorial_seite=self.boss_quiz=0
        if level.modus=="endlos": self.spiel.ziel_erreicht=True
        self.audio.setze_welt(self._kampfmusik())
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
        self.astralsegen_zielauswahl = False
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

    def _ergebnis_stimme(self):
        if self.spiel is None:
            return
        werte = self.spiel.figuren_treffer
        typ = max(werte, key=werte.get) if any(werte.values()) else self.reaktion_typ
        self.audio.stimme("sieg" if self.spiel.gewonnen else "niederlage", typ=typ)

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
        # Vorher-/Nachher-Werte entstehen um dieselbe atomare Speichertransaktion.
        # Der Renderer vergibt nie Münzen, Ressourcen oder XP.
        daten_vor = self.speicherung.daten
        xp_vor = spieler_xp(daten_vor)
        muenzen_vor = daten_vor["muenzen"]
        ressourcen_vor = dict(daten_vor["stadt"]["ressourcen"])
        kampagne = self.spiel.level.modus == "kampagne"
        key = str(self.level_nummer) if kampagne else rekord_schluessel(self.spiel.level)
        bereich = "bestwerte" if kampagne else "zusatzrekorde"
        best_vor = daten_vor[bereich].get(key,0)
        gespeichert = True
        if self.spiel.level.modus!="kampagne":
            try:
                self.abschluss_belohnung=self.speicherung.zusatz_abschluss(rekord_schluessel(self.spiel.level),self.spiel.punkte,self.spiel.gewonnen,self.spiel.level.saison)
            except OSError:
                gespeichert = False
                self.meldung("status.speicherfehler")
            self.audio.spiele("sieg" if self.spiel.gewonnen else "niederlage")
            self._ergebnis_stimme()
        elif self.spiel.gewonnen:
            sterne = self._starzahl(self.spiel.level, self.spiel.punkte)
            try:
                self.abschluss_belohnung = self.speicherung.level_abgeschlossen(
                    self.level_nummer, self.spiel.punkte, sterne,
                    self.spiel.figuren_treffer, self.spiel.kraefte_aktiviert
                )
            except OSError:
                gespeichert = False
                LOGGER.exception("Levelabschluss konnte nicht gespeichert werden.")
                self.meldung("status.speicherfehler")
        else:
            self.audio.spiele("niederlage")
            self._ergebnis_stimme()
        daten_nach = self.speicherung.daten
        best_nach = daten_nach[bereich].get(key,0)
        self.ergebnis_fortschritt = ErgebnisFortschritt(
            xp_vor, spieler_xp(daten_nach), best_nach,
            gespeichert and best_nach > best_vor, gespeichert,
            bilddatei=waehle_siegesbild(self)
        )
        self.abschluss_belohnung = max(0, daten_nach["muenzen"]-muenzen_vor) if gespeichert else 0
        self.ressourcen_belohnung = {k:max(0,v-ressourcen_vor[k])
            for k,v in daten_nach["stadt"]["ressourcen"].items()} if gespeichert and kampagne and self.spiel.gewonnen else {}
        self.ergebnis_zeit = 0.0
        self.ergebnis_fokus = 0
        self.sterne_gezeigt = 0
        self.screen = "ergebnis"
        if self.spiel.level.modus=="kampagne" and self.spiel.gewonnen:
            if not gespeichert or not self.narrativ.oeffne_fuer(self.level_nummer,"nach","ergebnis"):
                self.audio.spiele("sieg")
                self._ergebnis_stimme()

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
                    or self.wandel_zeit > 0 or self._wandel_ausstehend or auslaufende_kraft
                    or self.boss_auftritt_zeit > 0 or self.boss_sieg_zeit > 0)

    def _bosskino_zuruecksetzen(self) -> None:
        """Jeder neue Kampf erhält eigene einmalige Auftakt- und Siegessequenzen."""
        self.boss_auftritt_zeit = self.boss_sieg_zeit = 0.0
        self.boss_letzte_phase = 1
        self._boss_auftritt_offen = self._boss_sieg_offen = False

    def _bosskino_aktualisieren(self, delta: float) -> None:
        """Reine Präsentation: nie Züge, LP oder Spielstand ändern.

        Der Auftakt wartet auf Story und Tutorials. Die Siegessequenz startet
        erst nach allen Treffer-, Fall-, Sound- und Verwandlungsabschnitten.
        Pause/Abbruchdialog frieren beide Timer ein.
        """
        if self.screen != "spiel" or not self.bossarena or self.abbruch_bestaetigen:
            return
        if self.reduziert:
            self.boss_auftritt_zeit = self.boss_sieg_zeit = 0.0
            self._boss_auftritt_offen = self._boss_sieg_offen = False
            if self.spiel.hueter_phase == 2:
                self.boss_letzte_phase = 2
            return
        if self.kapitel_intro or self.boss_tutorial_sichtbar or self.tutorial_sichtbar:
            return
        dauer = max(0.0, delta)
        if self.boss_auftritt_zeit > 0:
            self.boss_auftritt_zeit = max(0.0, self.boss_auftritt_zeit - dauer)
            return
        if self.boss_sieg_zeit > 0:
            self.boss_sieg_zeit = max(0.0, self.boss_sieg_zeit - dauer)
            return
        if self.animation_laeuft or self.boss_info_zeit > 0 or self.bildschirmeffekte.aktiv:
            return
        if self.spiel.hueter_phase == 2:
            self.boss_letzte_phase = 2
        if self._boss_auftritt_offen:
            self._boss_auftritt_offen = False
            if self.spiel.anzahl_zuege == 0 and not self.spiel.beendet and self.spiel.hueter_lp > 0:
                self.boss_auftritt_zeit = BOSS_AUFTRITT_DAUER
                self.audio.figurenstimme(self.speicherung.daten["avatar"], "boss")
                return
        if self._boss_sieg_offen and self.spiel.hueter_lp <= 0:
            self._boss_sieg_offen = False
            self.boss_sieg_zeit = BOSS_SIEG_DAUER
            self.popup_zeit = self.team_zeit = 0.0
            self.auswahl = None
            self.hinweis_zug = None

    def _animationsfolge_zuruecksetzen(self) -> None:
        # Filmton darf bei einem Neustart, Profilwechsel oder Abbruch nie weiterlaufen.
        self.audio.kino_aoi_stop()
        self.animationsschritte.clear()
        self.animationszeit = 0.0
        self._animationschritt_gestartet = False
        self._wandel_ausstehend = False
        self.cutin_zeit = self.wandel_zeit = 0.0
        self.cutin_teilnehmer = ()
        self.cutin_team = ""
        self.cutin_ultimate_typ = -1
        self.cutin_dauer = 0.
        self.cutin_stimme_gespielt = False

    def _spezialmotiv(self, schritt: Animationsschritt) -> tuple[str, int]:
        """Wählt dieselbe wichtigste Kraft wie die Bildschirm-VFX."""
        spezial = schritt.spezial_aktiv or schritt.spezial_neu
        position = max(spezial, key=lambda p: PRIORITAET.get(spezial[p], -1))
        typ = next((f.typ for f in schritt.figuren if f.ziel == position), self.reaktion_typ)
        return spezial[position], typ

    @staticmethod
    def _stimme_fuer_treffer(schritt: Animationsschritt) -> str | None:
        """Pro Welle höchstens einen Ruf mit eindeutiger Priorität wählen."""
        if schritt.ultimate_typ >= 0:
            return f"ultimate_{schritt.ultimate_typ}"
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
        if self.reduziert or spezial or schritt.ultimate_typ >= 0 or not ereignis or ereignis.art == "kombo":
            self.bildschirmeffekte.starte(schritt, self.reduziert)
        if schritt.ultimate_typ >= 0:
            self.reaktion_typ = schritt.ultimate_typ
            self.audio.spiele(f"ultimate_{schritt.ultimate_typ}")
            if not self.cutin_stimme_gespielt:
                self.audio.stimme(f"ultimate_{schritt.ultimate_typ}", synchron=True)
            self.cutin_stimme_gespielt = False
            return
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
            self.audio.stimme(stimme, typ=self.reaktion_typ)

    def _boss_feedback(self, schritt):
        self.boss_info=schritt
        self.boss_info_zeit=1.2
        self.audio.spiele("boss_abwehr" if schritt.boss_abwehr else "boss_angriff")

    def _beginne_animationsschritt(self) -> bool:
        """Bereitet genau einen Schnappschuss vor, ohne einen Treffer vorwegzunehmen."""
        if not self.animationsschritte:
            return False
        schritt = self.animationsschritte[0]
        ultimate = schritt.art == "treffer" and schritt.ultimate_typ >= 0
        spezial = schritt.art == "treffer" and (schritt.spezial_aktiv or schritt.spezial_neu)
        # Die nächste filmische Szene darf den vorherigen Effekt nicht verdecken.
        if (ultimate or spezial or schritt.art == "bossangriff") and self.bildschirmeffekte.aktiv:
            return False
        self._animationschritt_gestartet = True
        if ultimate:
            self.cutin_ultimate_typ = schritt.ultimate_typ
            self.cutin_dauer = self.cutin_zeit = ultimate_cutin_dauer(self, schritt.ultimate_typ)
            self.cutin_stimme_gespielt = False
            self.cutin_teilnehmer = ()
            self.cutin_team = ""
            self.popup_zeit = self.team_zeit = self.letzter_treffer_timer = 0.
            kino_ton_start(self.audio, schritt.ultimate_typ, self.cutin_dauer)
            if not self.cutin_zeit:
                self._treffer_feedback(schritt)
                self.cutin_ultimate_typ = -1
        elif spezial:
            self.cutin_ultimate_typ = -1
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
        bereits_gesprochen = rest[0] if rest and self.cutin_stimme_gespielt else None
        treffer = [s for s in rest if s.art == "treffer"]
        angriffe = [s for s in rest if s.art == "bossangriff"]
        self._animationsfolge_zuruecksetzen()
        self.bildschirmeffekte.zuruecksetzen()
        if treffer:
            # Visuell überspringen, akustisch aber alle Kaskaden aussprechen.
            # Der letzte Treffer behält sein normales reduziertes Feedback.
            for schritt in treffer[:-1]:
                if schritt.ultimate_typ >= 0:self.audio.spiele(f"ultimate_{schritt.ultimate_typ}")
                stimme = self._stimme_fuer_treffer(schritt)
                if stimme and schritt is not bereits_gesprochen:
                    figur = next((f for f in schritt.figuren if f.ziel in schritt.treffer), None)
                    typ = schritt.ultimate_typ if schritt.ultimate_typ >= 0 else figur.typ if figur else self.reaktion_typ
                    self.audio.stimme(stimme, typ=typ)
            self.cutin_stimme_gespielt = treffer[-1] is bereits_gesprochen
            self._treffer_feedback(treffer[-1])
            # Im bewegungsarmen Modus bleibt das bewusst aktivierte Paar
            # als ruhiger Hinweis sichtbar, auch nach einer Folgekaskade.
            doppel = next((s for s in treffer if len(s.kombipartner) == 2), None)
            if doppel is None:
                doppel = next((s for s in treffer if len(spezialteilnehmer(s)) == 2), None)
            ultimativ = next((s for s in treffer if s.ultimate_typ >= 0), None)
            if ultimativ is not None:
                doppel = ultimativ
                self.reaktion_typ = ultimativ.ultimate_typ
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
                # Der Charakterruf erklingt während des Films, nicht erneut beim Treffer.
                if self.cutin_ultimate_typ >= 0 and not self.cutin_stimme_gespielt:
                    sprachzeit = ultimate_cutin_sprachzeit(self.cutin_ultimate_typ, self.cutin_dauer, self.audio)
                    if sprachzeit is not None and self.cutin_dauer-self.cutin_zeit >= sprachzeit:
                        self.audio.stimme(f"ultimate_{self.cutin_ultimate_typ}", synchron=True)
                        self.cutin_stimme_gespielt = True
                if self.cutin_zeit > 0:
                    return
                # Der Kinoton endet vor dem echten (separat vertonten) Bretttreffer.
                if ist_kinosequenz(self.cutin_ultimate_typ,self.cutin_dauer):
                    self.audio.kino_aoi_stop()
                # Exakt hier wird der zuvor eingefrorene Treffer freigegeben.
                if self.animationsschritte and self._animationschritt_gestartet:
                    self._treffer_feedback(self.animationsschritte[0])
                self.cutin_ultimate_typ = -1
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
                    self.boss_letzte_phase = 2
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
        if self.spiel is None or self.tutorial_sichtbar or self.boss_tutorial_sichtbar or self.kapitel_intro or self.hammer_zielauswahl or self.astralsegen_zielauswahl or self.animation_laeuft:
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

    def _ultimate_aktivieren(self, typ: int) -> bool:
        if (self.screen != "spiel" or self.spiel is None or self.animation_laeuft
                or self.tutorial_sichtbar or self.boss_tutorial_sichtbar or self.kapitel_intro
                or self.hammer_zielauswahl or self.abbruch_bestaetigen):
            return False
        if self.astralsegen_zielauswahl:
            return self._astralsegen_aufladen(typ)
        vorher = self.spiel.punkte
        if not self.spiel.ultimate_aktivieren(typ):
            self.meldung("ultimate.nicht_bereit")
            return False
        self.auswahl = self.hinweis_zug = None
        self.inaktivitaet = 0.
        if hasattr(self,"_keyboard_first"):del self._keyboard_first
        self._start_animation()
        self._werte_punkte_animation(vorher)
        self._verarbeite_abschluss()
        return True

    def _ultimate_training_oeffnen(self):
        self.audio.stimmen_zuruecksetzen()
        self.ultimate_training=UltimateTraining(self)
        self.screen="ultimate_training"

    def _klicke_spielfeld(self, maus: tuple[int, int]) -> None:
        if self.spiel is None or self.animation_laeuft or self.boss_tutorial_sichtbar or self.astralsegen_zielauswahl:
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
            or self.tutorial_sichtbar or self.boss_tutorial_sichtbar or self.kapitel_intro or self.hammer_zielauswahl or self.astralsegen_zielauswahl):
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

    def _astralsegen_aufladen(self, typ: int) -> bool:
        if not self.astralsegen_zielauswahl or self.spiel is None:
            return False
        if not self.spiel.astralsegen_moeglich(typ):
            self.meldung("spiel.segen_unmoeglich")
            return False
        try:
            if not self.speicherung.verbrauche("astralsegen"):
                self.astralsegen_zielauswahl=False
                self.meldung("spiel.powerup_fehlend")
                return False
        except OSError:
            self.meldung("status.speicherfehler")
            return False
        self.spiel.astralsegen(typ)
        self.astralsegen_zielauswahl=False
        self.audio.spiele("spezial")
        self.meldung("spiel.segen_geladen",name=self.uebersetzung(f"figur.{typ}"))
        return True

    def _powerup_aktivieren(self, produkt: str) -> None:
        if self.boss_tutorial_sichtbar or self.animation_laeuft:return
        if self.spiel and self.spiel.level.modus in ("atelier","endlos"):
            self.meldung("modus.keine_powerups");return
        if self.spiel is None or self.spiel.beendet:
            self.meldung("spiel.keine_aktion")
            return
        if produkt == "astralsegen" and self.astralsegen_zielauswahl:
            self.astralsegen_zielauswahl=False
            self.meldung("spiel.segen_abbruch")
            return
        if self.speicherung.daten["inventar"][produkt] <= 0:
            self.meldung("spiel.powerup_fehlend")
            return
        # Beim Wechsel einer Werkzeugauswahl wird noch nichts verbraucht.
        self.astralsegen_zielauswahl=False
        self.hammer_zielauswahl=False
        if produkt == "astralsegen":
            if not any(self.spiel.astralsegen_moeglich(i) for i in range(7)):
                self.meldung("spiel.segen_unmoeglich")
                return
            self.astralsegen_zielauswahl=True
            self.auswahl=self.hinweis_zug=None
            self.inaktivitaet=0.
            self.meldung("spiel.segen_ziel")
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
            # Schließen und Größenänderungen bleiben beim Startbild erlaubt.
            # Tasten, Texte und Klicks werden nicht zur Namenseingabe durchgereicht.
            if self.startbild_aktiv and ereignis.type not in (
                pygame.QUIT, pygame.VIDEORESIZE, pygame.MOUSEMOTION
            ):
                continue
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
                      and not self.abbruch_bestaetigen and not self.astralsegen_zielauswahl)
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
            elif ereignis.type == pygame.TEXTINPUT and self.screen == "entwickler":
                self.entwickler.text(ereignis.text)
            elif ereignis.type == pygame.TEXTINPUT and self.screen == "profil":
                text = "".join(c for c in ereignis.text if c.isalnum() or c in " _-")
                self.name_eingabe = (self.name_eingabe + text)[:20]
                self.name_fehler=False
            elif ereignis.type == pygame.KEYDOWN:
                if (ereignis.key == pygame.K_F12 and ereignis.mod & pygame.KMOD_CTRL
                        and self.screen == "menue" and not self.abbruch_bestaetigen
                        and self.kauf_auswahl is None and not self.haven_interaktion.modal
                        and not self.haven_ereignisse.modal
                        and not self.haven_begegnungen.modal
                        and not self.haven_entwicklung.modal):
                    self.entwickler.oeffnen()
                    continue
                if self.screen=="profil" and ereignis.key==pygame.K_a and ereignis.mod & pygame.KMOD_CTRL:
                    self.name_eingabe=""
                else:
                    self._tastendruck(ereignis.key)

    def _tastendruck(self, taste: int) -> None:
        if self.screen == "entwickler":
            self.entwickler.taste(taste)
            return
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
        if self.screen == "menue":
            # Ein geöffnetes Stadtfenster hat Vorrang vor allen anderen
            # Interaktionen. Keine Tasteneingabe fällt zur Navigation durch.
            stadtereignisse = (self.haven_begegnungen, self.haven_entwicklung,
                                self.haven_ereignisse)
            for fenster in stadtereignisse:
                if fenster.modal:
                    fenster.taste(taste)
                    return
            if self.haven_interaktion.taste(taste):
                return
            for fenster in stadtereignisse:
                if fenster.taste(taste):
                    return
        if self.screen == "rundgang":
            self.haven_rundgang.taste(taste)
            return
        if self.screen == "einstieg":
            einstieg_taste(self,taste)
            return
        if self.screen == "expeditionen":
            expedition_taste(self,taste)
            return
        if self.screen == "album":
            album_taste(self,taste)
            return
        if self.screen in ("festival","festival_detail"):
            festival_taste(self,taste)
            return
        if self.screen=="ultimate_training":
            self.ultimate_training.taste(taste)
            return
        if self.screen=="akademie" and self.akademie is not None:
            if self.akademie.ansicht=="auswahl" and taste==pygame.K_u:
                self._ultimate_training_oeffnen()
                return
            self.akademie.taste(taste)
            return
        if self.screen == "bindung" and self.bindungsoberflaeche is not None:
            self.bindungsoberflaeche.tastendruck(taste)
            return
        if self.screen in ("narrativ","storyarchiv","begegnungen"):
            self.narrativ.taste(taste)
            return
        if self.screen == "garderobe":
            garderobe_taste(self,taste)
            return
        if self.screen == "ergebnis":
            if taste in (pygame.K_ESCAPE,pygame.K_m):
                self._ergebnis_aktion(1)
            elif taste==pygame.K_r and wiederholen_angeboten(self):
                self._ergebnis_aktion(2)
            elif taste==pygame.K_TAB:
                self._sprache_wechseln("en" if self.sprache.sprache=="de" else "de")
            elif taste in (pygame.K_LEFT,pygame.K_RIGHT):
                ids=[i for i,_ in ergebnis_tasten(self)]
                self.ergebnis_fokus=ids[(ids.index(self.ergebnis_fokus)+(1 if taste==pygame.K_RIGHT else -1))%len(ids)] if self.ergebnis_fokus in ids else 0
            elif taste in (pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_SPACE):
                self._ergebnis_aktion(self.ergebnis_fokus)
            return
        if self.screen=="profil":
            if taste in (pygame.K_RETURN,pygame.K_KP_ENTER):
                self._profil_bestaetigen()
            elif taste==pygame.K_BACKSPACE:
                self.name_eingabe=self.name_eingabe[:-1]
                self.name_fehler=False
            elif taste==pygame.K_TAB:
                self._sprache_wechseln("en" if self.sprache.sprache=="de" else "de")
            elif taste in (pygame.K_UP, pygame.K_DOWN):
                # Die Tastatur kann die vorhandenen Namen ebenfalls wählen.
                namen = self.speicherung.profil_namen()
                if namen:
                    aktuell = next((i for i,n in enumerate(namen)
                                    if n.casefold() == self.name_eingabe.strip().casefold()), None)
                    schritt = 1 if taste == pygame.K_DOWN else -1
                    index = ((-1 if schritt > 0 else 0) if aktuell is None else aktuell)
                    index = (index + schritt) % len(namen)
                    self.profil_seite = index // len(PROFIL_NAMEN)
                    self._profil_name_waehlen(namen[index])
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
            elif self.astralsegen_zielauswahl:
                self.astralsegen_zielauswahl=False
                self.meldung("spiel.segen_abbruch")
            elif self.hammer_zielauswahl:
                self.hammer_zielauswahl = False
                self.meldung("spiel.hammer_abbruch")
            elif self.screen == "spiel":
                self.screen = "pause"
            elif self.screen == "pause":
                self.screen = "spiel"
            elif self.screen == "credits":
                self.screen = "einstellungen"
            elif self.screen == "shop":
                self.screen = self.shop_rueckkehr
            elif self.screen == "soundtrack":
                self.screen = "level"
            elif self.screen in ("festival","atelier","teams","endlosliste"):
                self.screen="modi"
            elif self.screen in ("story","talente"):
                self.screen="sammlung"
            elif self.screen=="stadt":self._haven_stadt_verlassen()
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
                reihenfolge = (0,1,2,10,4,11,3,7,5,6,12,13,14,9,8)
                self.fokus = reihenfolge[(reihenfolge.index(self.fokus) + (1 if taste == pygame.K_DOWN else -1)) % len(reihenfolge)]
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
            elif taste==pygame.K_e:
                self._menue_aktion(12)
            elif taste==pygame.K_m:
                self._menue_aktion(13)
            elif taste==pygame.K_g:
                self._menue_aktion(14)
            elif taste==pygame.K_b:
                from spiel.havenoberflaeche import begegnung_typ
                self._bindung_oeffnen(begegnung_typ(self), "menue")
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
        elif self.screen=="atelier":
            if taste==pygame.K_s:self._atelier_speichern()
            elif taste==pygame.K_RETURN:self._atelier_test()
        elif self.screen=="story":
            if taste in (pygame.K_RETURN,pygame.K_SPACE):self.screen="sammlung"
        elif self.screen=="soundtrack":
            if taste in (pygame.K_UP,pygame.K_DOWN,pygame.K_LEFT,pygame.K_RIGHT):
                self.musik_vorschau=(self.musik_vorschau+{pygame.K_UP:-1,pygame.K_DOWN:1,pygame.K_LEFT:-7,pygame.K_RIGHT:7}[taste])%len(MUSIK_WELTEN)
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
            elif taste==pygame.K_b:self._bindung_oeffnen(self.sammlung_fokus)
            elif taste==pygame.K_k:
                garderobe_oeffnen(self)
            elif taste==pygame.K_TAB:
                self._sprache_wechseln("en" if self.sprache.sprache=="de" else "de")
            elif taste in (pygame.K_LEFT,pygame.K_RIGHT):
                self.sammlung_fokus=(self.sammlung_fokus+(1 if taste==pygame.K_RIGHT else -1))%7
                self._charakter_ruf(self.sammlung_fokus,"auswahl")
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
                if self.cutin_zeit and ist_kinosequenz(self.cutin_ultimate_typ,self.cutin_dauer) and taste in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER):
                    self._verarbeite_animationen(self.cutin_zeit)
                return
            if taste in ULTIMATE_TASTATUR and ultimate_tasten(self):
                self._ultimate_aktivieren(ULTIMATE_TASTATUR.index(taste))
            elif taste == pygame.K_f and not self.astralsegen_zielauswahl:
                self._level_abschliessen()
            elif taste in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                produkt = POWERUPS[taste - pygame.K_1]
                self._powerup_aktivieren(produkt)
            elif self.astralsegen_zielauswahl:
                return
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
            if taste == pygame.K_c:
                self.screen = "credits"
            elif taste in (pygame.K_UP, pygame.K_DOWN, pygame.K_TAB):
                reihenfolge = _EINSTELLUNG_LINKS + _EINSTELLUNG_RECHTS
                self.settings_fokus = reihenfolge[
                    (reihenfolge.index(self.settings_fokus) + (1 if taste != pygame.K_UP else -1))
                    % len(reihenfolge)]
            elif taste in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_RETURN):
                self._einstellungs_aktion(self.settings_fokus, taste)
        elif self.screen == "shop":
            if taste in (pygame.K_LEFT, pygame.K_RIGHT):
                self.shop_auswahl = (self.shop_auswahl + (1 if taste == pygame.K_RIGHT else -1)) % len(POWERUPS)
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
        if self.screen == "entwickler":
            self.entwickler.klick(maus)
            return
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
        if self.screen == "rundgang":
            self.haven_rundgang.klick(maus)
            return
        if self.screen == "einstieg":
            einstieg_klick(self,maus)
            return
        if self.screen == "expeditionen":
            expedition_klick(self,maus)
            return
        if self.screen == "album":
            album_klick(self,maus)
            return
        if self.screen in ("festival","festival_detail"):
            festival_klick(self,maus)
            return
        if self.screen=="ultimate_training":
            self.ultimate_training.klick(maus)
            return
        if self.screen=="akademie" and self.akademie is not None:
            if self.akademie.ansicht=="auswahl" and ULTIMATE_AKADEMIE.collidepoint(maus):
                self._ultimate_training_oeffnen()
                return
            self.akademie.klick(maus)
            return
        if self.screen == "bindung" and self.bindungsoberflaeche is not None:
            self.bindungsoberflaeche.mausklick(maus)
            return
        if self.screen in ("narrativ","storyarchiv","begegnungen"):
            self.narrativ.klick(maus)
            return
        if self.screen == "garderobe":
            garderobe_klick(self,maus)
            return
        if self.screen=="profil":
            if self._taste_bei(maus,PROFIL_OK):
                self._profil_bestaetigen()
            elif self._taste_bei(maus,SPRACHE_TASTE):
                self._sprache_wechseln("en" if self.sprache.sprache=="de" else "de")
            elif self._taste_bei(maus,PROFIL_NEUER_NAME):
                self._profil_name_waehlen("")
            else:
                namen, letzte = self._profil_namen_seite()
                if self.profil_seite > 0 and self._taste_bei(maus, PROFIL_ZURUECK):
                    self.profil_seite -= 1
                elif self.profil_seite < letzte and self._taste_bei(maus, PROFIL_VOR):
                    self.profil_seite += 1
                else:
                    for taste, name in zip(PROFIL_NAMEN, namen):
                        if self._taste_bei(maus, taste):
                            self._profil_name_waehlen(name)
                            break
            return
        if self.screen == "sprache":
            if self._taste_bei(maus, pygame.Rect(360, 376, 230, 72)):
                self._sprache_wechseln("de")
                self.screen = "menue"
            elif self._taste_bei(maus, pygame.Rect(690, 376, 230, 72)):
                self._sprache_wechseln("en")
                self.screen = "menue"
        elif self.screen == "menue":
            stadtereignisse = (self.haven_begegnungen, self.haven_entwicklung,
                                self.haven_ereignisse)
            for fenster in stadtereignisse:
                if fenster.modal:
                    fenster.klick(maus)
                    return
            if self.haven_interaktion.klick(maus):
                return
            for fenster in stadtereignisse:
                if fenster.klick(maus):
                    return
            # Die Startzentrale nutzt das gleiche Profil und die gleiche Stadtökonomie.
            from spiel.havenoberflaeche import (HAVEN_PROFIL_TASTE, HAVEN_GEBAEUDE_TASTEN,
                HAVEN_HELDEN_TASTEN, HAVEN_EXTRA, HAVEN_BEGEGNUNG_TASTE, begegnung_typ,
                aktive_ereignis_teilnehmer)
            if self._taste_bei(maus, HAVEN_PROFIL_TASTE):
                self._profil_oeffnen()
                return
            if self._taste_bei(maus, SPRACHE_TASTE):
                self._sprache_wechseln("en" if self.sprache.sprache=="de" else "de")
                return
            if HAVEN_BEGEGNUNG_TASTE.collidepoint(maus):
                self._bindung_oeffnen(begegnung_typ(self), "menue")
                return
            for i, rechteck in enumerate(HAVEN_GEBAEUDE_TASTEN):
                if rechteck.collidepoint(maus):
                    self.haven_interaktion.zur_stadt(i)
                    return
            for rechteck, typ in HAVEN_HELDEN_TASTEN:
                if typ not in aktive_ereignis_teilnehmer(self) and rechteck.collidepoint(maus):
                    self.haven_interaktion.gespraech(typ)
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
        elif self.screen=="atelier":
            self._atelier_klick(maus)
        elif self.screen in ("teams","endlosliste"):
            if ZURUECK.collidepoint(maus):self.screen="modi"
        elif self.screen=="story":
            if STORY_OK.collidepoint(maus):self.screen="sammlung"
        elif self.screen=="stadt":
            if ZURUECK.collidepoint(maus):self._haven_stadt_verlassen()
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
            if heldenoberflaeche.HELDEN_BINDUNG.collidepoint(maus):
                self._bindung_oeffnen(self.sammlung_fokus)
            elif TALENT_TASTE.collidepoint(maus):self.screen="talente"
            elif STORY_TASTE.collidepoint(maus):self.screen="story"
            elif KOSTUEM_TASTE.collidepoint(maus):
                garderobe_oeffnen(self)
            elif ZURUECK.collidepoint(maus):
                self.screen="menue"
            elif SAMMLUNG_AVATAR.collidepoint(maus):
                self._avatar_waehlen()
            else:
                for i,rect in enumerate(SAMMEL_TASTEN):
                    if rect.collidepoint(maus):
                        if self.sammlung_fokus != i:
                            self.sammlung_fokus=i
                            self._charakter_ruf(i,"auswahl")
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
            if self.cutin_zeit and ist_kinosequenz(self.cutin_ultimate_typ,self.cutin_dauer):
                if KINOSKIP_TASTE.collidepoint(maus):
                    self._verarbeite_animationen(self.cutin_zeit)
                return
            if self._taste_bei(maus, BOSS_PAUSE if self.bossarena else NORMAL_PAUSE):
                self.screen = "pause"
                return
            if self.abschluss_rechteck.collidepoint(maus) and self.spiel and self.spiel.ziel_erreicht:
                self._level_abschliessen()
                return
            for typ,rect in enumerate(ultimate_tasten(self)):
                if rect.collidepoint(maus):
                    self._ultimate_aktivieren(typ)
                    return
            for index, produkt in enumerate(POWERUPS):
                rechteck = (BOSS_POWERUP_TASTEN if self.bossarena else NORMAL_POWERUP_TASTEN)[index]
                if rechteck.collidepoint(maus):
                    self._powerup_aktivieren(produkt)
                    return
            if not self.astralsegen_zielauswahl:
                self._klicke_spielfeld(maus)
        elif self.screen == "pause":
            self._pausen_klick(maus)
        elif self.screen == "shop":
            self._shop_klick(maus)
        elif self.screen == "einstellungen":
            self._einstellungen_klick(maus)
        elif self.screen == "credits":
            if self._taste_bei(maus, CREDITS_ZURUECK):
                self.screen = "einstellungen"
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

    def _haven_stadt_verlassen(self):
        if getattr(self,"_haven_stadt_fahrt",False):
            self._haven_stadt_fahrt = False
            self.haven_interaktion.aus_stadt()
        else:
            self.screen = "menue"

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
        elif index == 12:
            expedition_oeffnen(self)
        elif index == 13:
            album_oeffnen(self)
        elif index == 14:
            self.haven_rundgang.oeffnen()
        elif index == 8:
            self.abbruch_ziel="beenden"
            self.abbruch_bestaetigen=True

    def _modus_aktion(self,index):
        if index==0:self._starte_konfiguration(zusatzlevel("endlos",welt=self.endlos_welt))
        elif index==1:festival_oeffnen(self)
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
            if SHOP_KAUF_TASTEN[index].collidepoint(maus):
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
        elif index == 7:
            modus = werte.get("cinematic_ultimate", "voll")
            self._speichere_einstellung("cinematic_ultimate", KINOMODI[(KINOMODI.index(modus)+(1 if taste != pygame.K_LEFT else -1))%len(KINOMODI)])

    def _einstellungen_klick(self, maus: tuple[int, int]) -> None:
        for schluessel,r in EINSTELLUNG_REGLER.items():
            if r.collidepoint(maus):
                wert=(maus[0]-r.x)/r.w
                self._speichere_einstellung(schluessel,round(max(0,min(1,wert)),2))
                return
        for index,rechteck in enumerate(EINSTELLUNG_ZEILEN):
            if rechteck.collidepoint(maus):
                self.settings_fokus=index
                self._einstellungs_aktion(index,pygame.K_RIGHT)
                return
        if CREDITS_TASTE.collidepoint(maus):
            self.screen = "credits"
        elif pygame.Rect(1030,632,205,48).collidepoint(maus):
            self.screen="menue"

    def _zusatz_rueckkehr(self):
        if self.spiel and self.spiel.level.modus=="festival":
            from spiel.festivaloberflaeche import festival_rueckkehr
            festival_rueckkehr(self)
            return "festival_detail"
        return {"endlos":"modi","atelier":"atelier"}.get(self.spiel.level.modus,"level") if self.spiel else "level"

    def _ergebnis_aktion(self, index: int) -> None:
        if self.spiel is None:
            self.screen = "menue"
            return
        if index==1:
            self.screen=self._zusatz_rueckkehr()
        elif index==2 and wiederholen_angeboten(self):
            self._starte_konfiguration(self.spiel.level) if self.spiel.level.modus=="festival" else self._starte_level(self.level_nummer)
        elif index==0:
            folge=naechstes_level(self)
            if self.spiel.level.modus=="festival" and folge:
                self._starte_konfiguration(folge)
            elif self.spiel.level.modus!="kampagne":
                self._starte_konfiguration(self.spiel.level)
            elif folge:
                self._starte_level(folge.nummer)
            elif self.spiel.gewonnen and self.level_nummer>=20:
                self.screen="menue"
            else:
                self._starte_level(self.level_nummer)

    def _ergebnis_klick(self, maus: tuple[int, int]) -> None:
        for index, rechteck in ergebnis_tasten(self):
            if rechteck.collidepoint(maus):
                self._ergebnis_aktion(index)
                return

    def _kampfmusik(self):
        if self.spiel and self.spiel.hueter_max:return "boss"
        if self.spiel and self.spiel.level.modus=="festival":return "festival_"+self.spiel.level.saison
        return self.spiel.level.hintergrund if self.spiel else STARTWELT

    def _aktive_kinouebung(self):
        if self.screen == "ultimate_training":
            return self.ultimate_training
        if self.screen == "einstieg" and self.einstieg is not None:
            return self.einstieg.ultimate
        return None

    def _kino_delta(self, echte_zeit: float) -> float | None:
        """Filme und Mixer nutzen dieselbe reale Zeit, auch bei langsamen Frames.

        Nur während eines bereits laufenden Films aufrufen. Normale
        Brettanimationen behalten ihre bisherige 50-ms-Begrenzung.
        Nach Filmende gelangen höchstens 50 ms Restzeit zum Bretttreffer.
        """
        if self.reduziert or self.abbruch_bestaetigen:
            return None
        if self.screen == "spiel" and ist_kinosequenz(self.cutin_ultimate_typ,self.cutin_dauer) and self.cutin_zeit > 0:
            rest = self.cutin_zeit
        else:
            labor = self._aktive_kinouebung()
            if labor is None or not ist_kinosequenz(labor.typ,labor.cutin_dauer) or labor.cutin_zeit <= 0:
                return None
            rest = labor.cutin_zeit
        return min(max(0., echte_zeit), rest + .05)

    def _update(self, kino_delta: float | None = None) -> None:
        self.zeit += self.delta
        if self.screen == "menue" and not self.abbruch_bestaetigen:
            self.haven_interaktion.update(self.delta)
        else:
            # Beim Verlassen des Hauptmenüs keine alten Popover mitnehmen.
            self.haven_interaktion.zuruecksetzen()
        if self.screen == "rundgang":
            self.haven_rundgang.update(self.delta)
        elif self.haven_rundgang.offen:
            self.haven_rundgang.zuruecksetzen()
        self.haven_ereignisse.update(self.delta)
        self.haven_begegnungen.update(self.delta)
        self.haven_entwicklung.update(self.delta)
        einstellungen = self.speicherung.daten["einstellungen"]
        haven_aktiv = (self.screen in ("menue", "rundgang") and not self.startbild_aktiv
                       and not self.abbruch_bestaetigen
                       and einstellungen.get("haven_atmosphaere", True)
                       and not einstellungen["stummschaltung"]
                       and self.audio.aktiv)
        self.havenklang.aktualisieren(haven_aktiv,
            self.haven_interaktion.atmos() if haven_aktiv else None,
            self.delta, float(einstellungen["effekte"]))
        in_welt=self.screen in ("spiel","pause","ergebnis") or (self.screen=="shop" and self.shop_rueckkehr=="pause")
        musik_welt = MUSIK_WELTEN[self.musik_vorschau] if self.screen=="soundtrack" else self._kampfmusik() if self.spiel and in_welt else STARTWELT
        if self.screen=="narrativ":musik_welt=self.narrativ.musik_welt
        elif self.screen in ("storyarchiv","begegnungen","bindung","album"):musik_welt="story_romantik"
        elif self.screen=="expeditionen":musik_welt="wald"
        elif self.screen in ("akademie","ultimate_training","einstieg"):musik_welt="akademie"
        elif self.screen in ("festival","festival_detail"):musik_welt="festival_"+SAISONEN[self.fest_fokus]
        self.audio.setze_welt(musik_welt)
        # Musik läuft wie zuvor. Der Sprachkanal folgt hingegen dem Spiel:
        # beim Pausieren anhalten, in Menüs keine alten Kaskaden ausgeben.
        stimmenkontext = "spiel" if in_welt or self.screen in ("akademie","ultimate_training","einstieg") else "figur" if self.screen in ("menue","sammlung","bindung") else "aus"
        stimmenpause = self.abbruch_bestaetigen or self.screen == "pause" or (self.screen == "shop" and self.shop_rueckkehr == "pause")
        self.audio.stimmen_kontext(stimmenkontext, pausiert=stimmenpause)
        # Der dedizierte Kinotonkanal folgt ausschließlich der aktiven
        # Sequenz, einschließlich Rens Einstiegstraining.
        kampfkino = (ist_kinosequenz(self.cutin_ultimate_typ,self.cutin_dauer) and self.cutin_zeit > 0
                     and (self.screen in ("spiel", "pause")
                          or (self.screen == "shop" and self.shop_rueckkehr == "pause")))
        labor = self._aktive_kinouebung()
        laborkino = labor is not None and ist_kinosequenz(labor.typ,labor.cutin_dauer) and labor.cutin_zeit > 0
        if not self.reduziert and (kampfkino or laborkino):
            self.audio.kino_aoi_sync(pausiert=stimmenpause)
        else:
            self.audio.kino_aoi_stop()
        self.audio.update(self.delta)
        if self.screen=="einstieg" and not self.abbruch_bestaetigen:
            einstieg_aktualisieren(self,kino_delta if laborkino and kino_delta is not None else self.delta)
        elif self.screen=="akademie" and self.akademie is not None:self.akademie.update(self.delta)
        elif self.screen=="ultimate_training" and self.ultimate_training is not None and not self.abbruch_bestaetigen:
            self.ultimate_training.update(kino_delta if laborkino and kino_delta is not None else self.delta)
        elif self.screen=="narrativ":self.narrativ.update(self.delta)
        self.klickpartikel = [p for p in self.klickpartikel if self.zeit-p[2] < .32]
        if self.screen != self.letzter_bildschirm:
            self.letzter_bildschirm = self.screen
            self.uebergangszeit = 0.22
        self.uebergangszeit = max(0.0, self.uebergangszeit - self.delta)
        if self.screen == "spiel" and not self.abbruch_bestaetigen:
            self._verarbeite_animationen(kino_delta if kampfkino and kino_delta is not None else self.delta)
            self._bosskino_aktualisieren(self.delta)
            if self.spiel and self.spiel.beendet and not self.animation_laeuft:
                self._verarbeite_abschluss()
        if self.screen=="ergebnis":
            self.ergebnis_zeit+=self.delta
            verdient=self._starzahl(self.spiel.level,self.spiel.punkte) if self.spiel and self.spiel.gewonnen else 0
            sichtbar=sichtbare_sterne(verdient,self.ergebnis_zeit,self.reduziert)
            if sichtbar>self.sterne_gezeigt:
                # Bei reduzierter Bewegung nur ein Klang, im normalen Modus
                # pro Stern ein leicht ansteigender, eigenständiger Effekt.
                self.audio.spiele(f"stern{sichtbar}")
                self.sterne_gezeigt=sichtbar
        self.status_zeit = max(0.0, self.status_zeit - self.delta)
        self.shop_licht = max(0.0, self.shop_licht - self.delta)
        self.letzter_treffer_timer = max(0.0, self.letzter_treffer_timer - self.delta)
        if self.reduziert:
            self.punkte_animation = 1.0
        if self.screen == "spiel" and self.spiel is not None and not self.tutorial_sichtbar and not self.boss_tutorial_sichtbar and not self.kapitel_intro and not self.animation_laeuft and not self.astralsegen_zielauswahl:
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
        self.haven_interaktion.zeichnen()
        self.haven_ereignisse.zeichnen()
        self.haven_begegnungen.zeichnen()
        self.haven_entwicklung.zeichnen()

    def _zeichne_startbild(self) -> None:
        """Das ursprüngliche Ensemble-Titelbild, ohne interaktive alte Menütasten."""
        d,b = self.darstellung,self.zeichenflaeche
        b.fill(NACHT)
        if not d.ausschnitt(b,"hauptmenue.jpg",pygame.Rect(0,0,BREITE,HOEHE)):
            d.hintergrund(b,self.zeit,self.reduziert,"kosmos")
        d.bild(b,"kizuna_cover.png",pygame.Rect(42,40,418,178))

    def _zeichne_profil(self) -> None:
        self.darstellung.hintergrund(self.zeichenflaeche,self.zeit,self.reduziert,"kosmos")
        self.darstellung.bild(self.zeichenflaeche,"kizuna_cover.png",pygame.Rect(440,12,400,170))
        self.darstellung.panel(self.zeichenflaeche,pygame.Rect(260,198,760,430),(10,32,63),CYAN,23)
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
        vorhanden=self.speicherung.profil_vorhanden(self.name_eingabe) if gueltiger_name(self.name_eingabe) else False
        meldung=("profil.fehler" if self.name_fehler else
                 ("profil.gefunden" if vorhanden else "profil.neu") if gueltiger_name(self.name_eingabe) else "profil.hinweis")
        self.darstellung.text(self.zeichenflaeche,self.uebersetzung(meldung),(640,418),17,GOLD if self.name_fehler else (167,207,230),True)
        self.darstellung.taste(self.zeichenflaeche,PROFIL_OK,self.uebersetzung("profil.laden" if vorhanden else "profil.weiter"),True,not gueltiger_name(self.name_eingabe),groesse=22)
        d,b = self.darstellung,self.zeichenflaeche
        d.taste(b,PROFIL_NEUER_NAME,self.uebersetzung("profil.neuer_name"),self._hover(PROFIL_NEUER_NAME),groesse=17)
        namen, letzte = self._profil_namen_seite()
        if namen:
            d.text(b, self.uebersetzung("profil.gespeichert",seite=self.profil_seite+1,seiten=letzte+1),
                   (640,543),17,GOLD,True)
            d.taste(b,PROFIL_ZURUECK,"‹",self._hover(PROFIL_ZURUECK),self.profil_seite==0)
            d.taste(b,PROFIL_VOR,"›",self._hover(PROFIL_VOR),self.profil_seite==letzte)
            for taste,name in zip(PROFIL_NAMEN,namen):
                ausgewaehlt = name.casefold() == self.name_eingabe.strip().casefold()
                d.taste(b,taste,name,ausgewaehlt or self._hover(taste),groesse=17)
        else:
            d.text(b,self.uebersetzung("profil.keine"),(640,566),17,(167,207,230),True)
        self._sprache_taste()
        if self.status_zeit>0 and self.status_schluessel:
            d.text(b,self.uebersetzung(self.status_schluessel,**self.status_werte),(640,655),17,GOLD,True)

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
            zeichne_bossarena(self)
        else:
            zeichne_kampf(self)

    def _zeichne_brett(self):
        # Einheitlicher, goldgefasster Spielrahmen in beiden Kampfansichten.
        b = self.zeichenflaeche
        r = pygame.Rect(self.brett_x-9,self.brett_y-9,TILE*8+18,TILE*8+18)
        e = 10
        punkte = ((r.x+e,r.y),(r.right-e,r.y),(r.right,r.y+e),(r.right,r.bottom-e),
                  (r.right-e,r.bottom),(r.x+e,r.bottom),(r.x,r.bottom-e),(r.x,r.y+e))
        pygame.draw.polygon(b,(6,19,43),punkte)
        pygame.draw.polygon(b,(129,90,45),punkte,5)
        pygame.draw.polygon(b,GOLD,punkte,2)
        innen=r.inflate(-8,-8)
        pygame.draw.rect(b,(71,160,197),innen,1,border_radius=7)
        for x,y in (r.midtop,r.midbottom):
            pygame.draw.polygon(b,(255,231,173),((x,y-5),(x+6,y),(x,y+5),(x-6,y)))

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
                    inset = 4 if hindernisse[zeile][spalte] else 3
                    avatar = rechteck.inflate(-inset * 2, -inset * 2)
                    self.darstellung.portraet(
                        self.zeichenflaeche,
                        avatar,
                        figur.typ,
                        self.zeit,
                        ausgewaehlt=self.auswahl == position,
                        spezial=figur.spezial,
                        reduziert=self.reduziert,
                        standardkleidung=True,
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
            self.bildschirmeffekte.zeichne(self.zeichenflaeche,self.darstellung,self.uebersetzung,
                                          (self.brett_x,self.brett_y,TILE))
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
            if self.cutin_zeit and self.cutin_ultimate_typ >= 0:zeichne_ultimate_cutin(self)
            else:zeichne_cutins(self)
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
        if schritt.ultimate_typ >= 0:
            zeichne_ultimate_banner(self.zeichenflaeche,self.darstellung,self.uebersetzung,
                schritt.ultimate_typ,schritt.punkte,len(schritt.ultimate_felder))
            return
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
            groesse = TILE-10
            if schritt.art == "mischen":
                groesse = max(2, int(groesse * weich))
            if treffer_sichtbar and figur.ziel in schritt.treffer:
                groesse = max(1, int(groesse * (1-t*.95)))
            rect = pygame.Rect(0,0,groesse,groesse)
            rect.center = (round(self.brett_x+(s+.5)*TILE),round(self.brett_y+(z+.5)*TILE))
            self.darstellung.portraet(self.zeichenflaeche,rect,figur.typ,self.zeit,spezial=figur.spezial,standardkleidung=True)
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
        d,b,t=self.darstellung,self.zeichenflaeche,self.uebersetzung
        from spiel.heldenoberflaeche import _fit, _rahmen
        for index, produkt in enumerate(POWERUPS):
            karte=SHOP_KARTEN[index]
            aktiv=self.shop_auswahl==index
            farbe=GOLD if produkt=="astralsegen" or aktiv else CYAN
            _rahmen(b,karte,farbe,aktiv)
            if self.shop_licht and aktiv:
                pygame.draw.rect(b,(255,227,155),karte,3,border_radius=10)
            symbol=pygame.Rect(karte.centerx-65,190,130,130)
            d.powerup_symbol(b,symbol,produkt)
            _fit(d,b,t(POWERUP_NAMEN[produkt]),(karte.centerx,338),karte.w-18,21,GOLD if produkt=="astralsegen" else WEISS,True)
            d.text_umgebrochen(b,t(POWERUP_WIRKUNGEN[produkt]),(karte.x+13,358),karte.w-26,15,(198,225,238))
            _fit(d,b,t("shop.preis",preis=POWERUP_PREISE[produkt]),(karte.centerx,430),karte.w-20,20,GOLD,True)
            _fit(d,b,t("shop.bestand",anzahl=self.speicherung.daten["inventar"][produkt]),(karte.centerx,455),karte.w-20,15,WEISS,True)
            taste=SHOP_KAUF_TASTEN[index]
            d.taste(b,taste,t("shop.kaufen"),self._hover(taste) or aktiv,groesse=18)
        haendler=pygame.Rect(1020,174,234,388)
        _rahmen(b,haendler,CYAN)
        self._zeichne_shopkeeper(pygame.Rect(haendler.centerx-76,202,152,180))
        _fit(d,b,t("laden.shopkeeper"),(haendler.centerx,390),haendler.w-18,18,CYAN,True)
        d.text_umgebrochen(b,t(self.shopkeeper_text),(haendler.x+14,418),haendler.w-28,16,WEISS)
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
            self.uebersetzung("einstellung.kinomodus",modus=self.uebersetzung("einstellung.kino_"+werte.get("cinematic_ultimate","voll"))),
        )
        d,b,t=self.darstellung,self.zeichenflaeche,self.uebersetzung
        from spiel.heldenoberflaeche import _fit,_rahmen
        deutsch = self.sprache.sprache == "de"
        for x,titel in ((48,"Anzeige & Sprache" if deutsch else "Display & language"),
                        (642,"Audio" if deutsch else "Audio")):
            _rahmen(b,pygame.Rect(x,131,590,465),GOLD)
            _fit(d,b,titel,(x+26,152),535,25,GOLD)
        for index,inhalt in enumerate(zeilen):
            r=EINSTELLUNG_ZEILEN[index]
            aktiv=index==self.settings_fokus or self._hover(r)
            _rahmen(b,r,CYAN if aktiv else (63,141,174),aktiv)
            _fit(d,b,inhalt,(r.x+20,r.y+25),r.w-218 if index in (1,2) else r.w-40,21,WEISS)
        for schluessel,r in EINSTELLUNG_REGLER.items():
            d.fortschrittsbalken(b,r,werte[schluessel],CYAN)
        _rahmen(b,pygame.Rect(48,632,715,48),(63,141,174))
        steuerung = ("Auswahl: Tab / ↑ ↓    ·    Ändern: ← → / Enter" if deutsch
                     else "Select: Tab / ↑ ↓    ·    Adjust: ← → / Enter")
        _fit(d,b,steuerung,(70,647),670,17,WEISS)
        d.taste(b,CREDITS_TASTE,"Credits (C)",self._hover(CREDITS_TASTE))
        taste = pygame.Rect(1030, 632, 205, 48)
        self.darstellung.taste(
            self.zeichenflaeche,
            taste,
            self.uebersetzung("menue.zurueck"),
            self._hover(taste),
        )

    def _zeichne_credits(self) -> None:
        """Sichtbare, zweisprachige Modell-Credits; Namen nie durch KIZUNA-Aliase ersetzen."""
        from spiel.heldenoberflaeche import _fit, _rahmen
        d,b=self.darstellung,self.zeichenflaeche
        de=self.sprache.sprache=="de"
        d.hintergrund(b,self.zeit,self.reduziert)
        self._zeichne_kopfzeile("Credits · Stimmen" if de else "Credits · Voice cast")
        r=pygame.Rect(45,133,1190,475)
        _rahmen(b,r,GOLD)
        _fit(d,b,"Japanische Sprachsynthese · VOICEVOX" if de else "Japanese speech synthesis · VOICEVOX",
             (75,151),1120,25,GOLD)
        _fit(d,b,"KIZUNA", (75,190),250,15,CYAN)
        _fit(d,b,"VOICEVOX · Originalmodell" if de else "VOICEVOX · Source model",
             (330,190),655,15,CYAN)
        _fit(d,b,"Style-ID", (1075,190),120,15,CYAN)
        # Die Zuordnung stammt aus den archivierten IDs und der offiziellen
        # VOICEVOX-Tabelle, nicht aus einer verifizierten ursprünglichen Engine.
        stimmen=(
            ("Aoi","東北きりたん","Tohoku Kiritan","108"),
            ("Yuki","四国めたん","Shikoku Metan","2 / 6"),
            ("Hana","雨晴はう","Amehare Hau","10"),
            ("Luna","冥鳴ひまり","Meimei Himari","14"),
            ("Ren","青山龍星","Aoyama Ryusei","81"),
            ("Kai","白上虎太郎","Shirakami Kotaro","12"),
            ("Akio","玄野武宏","Kurono Takehiro","40"),
        )
        try:
            if not getattr(self,"_credits_schrift",None):
                self._credits_schrift=pygame.font.Font(str(pfad_zu_ressource("medien","schriften","Kizuna-VoiceCredits.otf")),23)
            japanisch=self._credits_schrift
        except (OSError, pygame.error):
            japanisch=None
        for i,(figur,kanji,latin,kennung) in enumerate(stimmen):
            y=213+i*45
            pygame.draw.rect(b,(12,36,64),pygame.Rect(65,y,1150,40),border_radius=7)
            d.text(b,figur,(80,y+8),21,FARBEN_FIGUREN[i])
            if japanisch:
                b.blit(japanisch.render("VOICEVOX: "+kanji,True,WEISS),(330,y+3))
                d.text(b,latin,(690,y+10),18,(184,212,232))
            else:
                d.text(b,"VOICEVOX: "+latin,(330,y+8),21,WEISS)
            d.text(b,kennung,(1075,y+9),18,WEISS)
        hinweis=("Quellenzuordnung laut archivierten Style-IDs; Original-Engine noch nicht verifiziert. "
                 "Nutzungsbedingungen und Freigabe zur Weitergabe: CREDITS.md."
                 if de else "Source mapping follows archived style IDs; original engine not yet verified. "
                 "Usage terms and redistribution review: CREDITS.md.")
        d.text_umgebrochen(b,hinweis,(75,545),1130,16,(184,212,232))
        d.taste(b,CREDITS_ZURUECK,self.uebersetzung("menue.zurueck"),self._hover(CREDITS_ZURUECK))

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
        zeichne_ergebnis(self)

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
        self.darstellung.kostueme_aus_spielstand(self.speicherung.daten)
        if self.startbild_aktiv:
            self._zeichne_startbild()
        elif self.screen == "profil":
            self._zeichne_profil()
        elif self.screen == "sprache":
            self._zeichne_sprachauswahl()
        elif self.screen == "menue":
            self._zeichne_menue()
        elif self.screen == "rundgang":
            self.haven_rundgang.zeichnen()
        elif self.screen == "entwickler":
            self.entwickler.zeichnen()
        elif self.screen == "level":
            self._zeichne_levelauswahl()
        elif self.screen == "spiel":
            # Während eines opaken Kinobildes ist das eingefrorene HUD nicht
            # sichtbar; die beiden Übergänge rendern es dagegen regulär.
            if kino_deckt_brett(self.cutin_ultimate_typ,self.cutin_zeit,self.cutin_dauer):
                zeichne_ultimate_cutin(self)
            else:
                self._zeichne_spielfeld()
        elif self.screen == "pause":
            self._zeichne_pause()
        elif self.screen == "shop":
            self._zeichne_shop()
        elif self.screen == "einstellungen":
            self._zeichne_einstellungen()
        elif self.screen == "credits":
            self._zeichne_credits()
        elif self.screen == "bestenliste":
            self._zeichne_bestenliste()
        elif self.screen == "ergebnis":
            self._zeichne_ergebnis()
        elif self.screen == "einstieg":
            zeichne_einstieg(self)
        elif self.screen == "expeditionen":
            zeichne_expeditionen(self)
        elif self.screen == "album":
            zeichne_album(self)
        elif self.screen == "sammlung":
            zeichne_sammlung(self)
        elif self.screen == "garderobe":
            zeichne_garderobe(self)
        elif self.screen == "bindung" and self.bindungsoberflaeche is not None:
            self.bindungsoberflaeche.zeichne()
        elif self.screen == "missionen":
            zeichne_missionen(self)
        elif self.screen=="stadt":zeichne_stadt(self)
        elif self.screen=="talente":zeichne_talente(self)
        elif self.screen == "soundtrack":
            zeichne_soundtrack(self)
        elif self.screen=="modi":zeichne_modi(self)
        elif self.screen in ("festival","festival_detail"):zeichne_festival(self)
        elif self.screen=="atelier":zeichne_atelier(self)
        elif self.screen=="teams":zeichne_teams(self)
        elif self.screen=="endlosliste":zeichne_endlosliste(self)
        elif self.screen=="story":zeichne_story(self)
        elif self.screen=="akademie" and self.akademie is not None:
            self.akademie.zeichnen()
            if self.akademie.ansicht=="auswahl":
                self.darstellung.taste(self.zeichenflaeche,ULTIMATE_AKADEMIE,self.uebersetzung("ultimate.training_kurz"),
                                      self._hover(ULTIMATE_AKADEMIE),groesse=16)
        elif self.screen=="ultimate_training" and self.ultimate_training is not None:self.ultimate_training.zeichnen()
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
        # Erst das Titelbild anzeigen; Initialisierung/Ladezeit zählt nicht zu
        # den zwei Sekunden Sichtbarkeit. Der reguläre Hauptloop bleibt reaktionsfähig.
        self._rendern()
        self.clock.tick()
        while self.aktiv:
            echte_zeit = self.clock.tick(60) / 1000.0
            self.delta = min(echte_zeit, 0.05)
            # Vor Eingaben ermitteln: Pausenzeit zählt nicht zum Film und
            # ein gerade ausgelöstes Ultimate hat noch keine Renderzeit.
            kino_delta = self._kino_delta(echte_zeit)
            self.fps = self.clock.get_fps()
            self._ereignisse_verarbeiten()
            self._startbild_aktualisieren(echte_zeit)
            self._update(kino_delta)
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
