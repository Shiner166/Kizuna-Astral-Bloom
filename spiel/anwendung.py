"""Pygame-Einstieg, Menues und Eingabe fuer Kizuna: Astral Bloom."""

import logging
from logging.handlers import RotatingFileHandler
import math
import os
from pathlib import Path
import pygame

from spiel.audio import Audio
from spiel.effekte import Bildschirmeffekte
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
from spiel.ressourcen import pfad_zu_ressource
from spiel.speicherung import POWERUPS, Speicherung, gueltiger_name
from spiel.sprache import Sprache
from spiel.spielfeld import SPIELFELD_GROESSE
from spiel.spielzustand import Spielzustand

LOGGER = logging.getLogger(__name__)
TILE = 64
STANDARD_FENSTER = (1536, 864)
MENUE_TASTEN = tuple(pygame.Rect(70, 302 + i * 57, 530, 49) for i in range(6))
SPRACHE_TASTE = pygame.Rect(1110, 30, 124, 42)
PROFIL_TASTE = pygame.Rect(765, 30, 320, 42)
PROFIL_OK = pygame.Rect(450, 450, 380, 60)
LEVEL_ABSCHLUSS = pygame.Rect(820, 478, 385, 44)
PAUSEN_TASTEN = tuple(pygame.Rect(452, 205+i*65, 376, 51) for i in range(6))
TUTORIAL_SKIP = pygame.Rect(365, 515, 250, 58)
TUTORIAL_OK = pygame.Rect(665, 515, 250, 58)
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
        pygame.display.set_caption("Kizuna: Astral Bloom")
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
        self.name_eingabe = self.speicherung.daten.get("spielername","")
        self.name_fehler = False
        pygame.key.start_text_input()
        self.popup_schritt = None
        self.popup_zeit = 0.0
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
        if self.abbruch_ziel=="menue":
            self.animationsschritte.clear()
            self.popup_schritt=None
            self.bildschirmeffekte.zuruecksetzen()
            self.spiel=None
            self.tutorial_sichtbar=False
            self.hammer_zielauswahl=False
            self.screen="menue"
            self.fokus=0
        else:
            self.aktiv=False
        self.abbruch_ziel="beenden"

    def _level_abschliessen(self):
        if self.spiel and not self.animationsschritte and self.spiel.abschliessen():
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
        self.animationsschritte.clear()
        self.bildschirmeffekte.zuruecksetzen()
        self.popup_schritt = None
        self.popup_zeit = 0.0
        self.animationszeit = 0.0
        self.level_nummer = nummer
        self.spiel = Spielzustand(self._level(nummer))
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
        self.tutorial_sichtbar = self._level(nummer).tutorial
        self.tutorial_gesehen = False
        if self.tutorial_sichtbar:
            legale_zuege = self.spiel.feld.legale_zuege()
            self.hinweis_zug = legale_zuege[0] if legale_zuege else None

    def _verarbeite_abschluss(self) -> None:
        if (
            self.spiel is None
            or self.animationsschritte
            or not self.spiel.beendet
            or self.abschluss_verarbeitet
            or (self.bildschirmeffekte.aktiv and not self.reduziert)
        ):
            return
        self.abschluss_verarbeitet = True
        if self.spiel.gewonnen:
            sterne = self._starzahl(self.spiel.level, self.spiel.punkte)
            try:
                self.abschluss_belohnung = self.speicherung.level_abgeschlossen(
                    self.level_nummer, self.spiel.punkte, sterne
                )
            except OSError:
                LOGGER.exception("Levelabschluss konnte nicht gespeichert werden.")
                self.meldung("status.speicherfehler")
            self.audio.spiele("sieg")
            self.audio.stimme("sieg")
        else:
            self.audio.spiele("niederlage")
        self.ergebnis_zeit = 0.0
        self.sterne_gezeigt = 0
        self.screen = "ergebnis"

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

    def _treffer_feedback(self, schritt: Animationsschritt) -> None:
        self.popup_schritt=schritt
        self.popup_zeit=1.0
        self.bildschirmeffekte.starte(schritt,self.reduziert)
        spezial = schritt.spezial_aktiv or schritt.spezial_neu
        if spezial:
            art = self.bildschirmeffekte.ereignis.art if self.bildschirmeffekte.ereignis else next(iter(spezial.values()))
            self.audio.spiele("magie_"+art)
        if schritt.kaskade>=2:
            self.audio.spiele(f"combo{min(4,schritt.kaskade)}")
            self.audio.stimme(f"combo{min(4,schritt.kaskade)}")
        elif spezial:
            self.audio.stimme("spezial")
        elif schritt.kombinationen>1:
            self.audio.spiele("combo2")
            self.audio.stimme("combo2")
        else:
            self.audio.spiele("treffer")

    def _start_animation(self) -> None:
        """Spielt die vom Modell erfassten Schritte ab; Spiellogik bleibt unverändert."""
        self.animationsschritte = [] if self.reduziert or self.spiel is None else list(self.spiel.animationsschritte)
        self.animationszeit = 0.0
        if self.animationsschritte and self.animationsschritte[0].art=="treffer":
            self._treffer_feedback(self.animationsschritte[0])
        elif self.reduziert and self.spiel:
            treffer=[s for s in self.spiel.animationsschritte if s.art=="treffer"]
            if treffer:
                self._treffer_feedback(treffer[-1])

    def _spielzug(self, erste: tuple[int, int], zweite: tuple[int, int]) -> None:
        if self.spiel is None or self.tutorial_sichtbar or self.hammer_zielauswahl or self.animationsschritte:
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
        if self.spiel is None or self.animationsschritte:
            return
        x, y = maus
        spalte = (x - BRETT_X) // TILE
        zeile = (y - BRETT_Y) // TILE
        if not (
            BRETT_X <= x < BRETT_X + TILE * 8
            and BRETT_Y <= y < BRETT_Y + TILE * 8
        ):
            return
        if hasattr(self, "_keyboard_first"):
            del self._keyboard_first
        position = (int(zeile), int(spalte))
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

    def _powerup_aktivieren(self, produkt: str) -> None:
        if self.animationsschritte:
            return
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
                self._mausklick(self.maus)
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
        if self.screen=="profil":
            if taste in (pygame.K_RETURN,pygame.K_KP_ENTER):
                self._profil_bestaetigen()
            elif taste==pygame.K_BACKSPACE:
                self.name_eingabe=self.name_eingabe[:-1]
                self.name_fehler=False
            elif taste==pygame.K_TAB:
                self._sprache_wechseln("en" if self.sprache.sprache=="de" else "de")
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
            elif self.screen in ("level", "einstellungen", "bestenliste"):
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
                anzahl = 6
                self.fokus = (self.fokus + (1 if taste == pygame.K_DOWN else -1)) % anzahl
            elif taste in (pygame.K_RETURN, pygame.K_SPACE):
                self._menue_aktion(self.fokus)
            elif taste == pygame.K_TAB:
                self._sprache_wechseln(
                    "en" if self.sprache.sprache == "de" else "de"
                )
        elif self.screen == "level":
            if taste in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
                delta = {
                    pygame.K_LEFT: -1,
                    pygame.K_RIGHT: 1,
                    pygame.K_UP: -4,
                    pygame.K_DOWN: 4,
                }[taste]
                self.level_fokus = max(0, min(19, self.level_fokus + delta))
            elif taste in (pygame.K_RETURN, pygame.K_SPACE):
                self._level_oeffnen(self.level_fokus + 1)
            elif taste == pygame.K_TAB:
                self._oeffne_shop()
        elif self.screen == "spiel":
            if self.tutorial_sichtbar:
                if taste in (pygame.K_RETURN, pygame.K_SPACE):
                    self.tutorial_sichtbar = False
                    self.tutorial_gesehen = True
                return
            if self.animationsschritte:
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
                    BRETT_X + self.auswahl[1] * TILE + TILE // 2,
                    BRETT_Y + self.auswahl[0] * TILE + TILE // 2,
                )
            )
        elif self.auswahl is not None:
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
            for index in range(6):
                rechteck = MENUE_TASTEN[index]
                if rechteck.collidepoint(maus):
                    self._menue_aktion(index)
                    return
            if self._taste_bei(maus,PROFIL_TASTE):
                self._profil_oeffnen()
                return
            if self._taste_bei(maus, SPRACHE_TASTE):
                self._sprache_wechseln(
                    "en" if self.sprache.sprache == "de" else "de"
                )
        elif self.screen == "level":
            for index in range(20):
                spalte = index % 4
                zeile = index // 4
                rechteck = pygame.Rect(
                    58 + spalte * 292,
                    150 + zeile * 91,
                    270,
                    76,
                )
                if rechteck.collidepoint(maus):
                    self._level_oeffnen(index + 1)
                    return
            if self._taste_bei(maus, pygame.Rect(955, 632, 135, 50)):
                self._oeffne_shop()
            elif self._taste_bei(maus, pygame.Rect(1100, 632, 135, 50)):
                self.screen = "menue"
        elif self.screen == "spiel":
            if self.tutorial_sichtbar:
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
            if LEVEL_ABSCHLUSS.collidepoint(maus) and self.spiel and self.spiel.ziel_erreicht:
                self._level_abschliessen()
                return
            for index, produkt in enumerate(POWERUPS):
                rechteck = pygame.Rect(802 + index * 137, 576, 128, 62)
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

    def _menue_aktion(self, index: int) -> None:
        if index == 0:
            if FORTSETZEN_AKTIV:
                self._fortsetzen()
                return
            self._starte_level(min(20, self.speicherung.daten["freigeschaltet"]))
        elif index == 1:
            self.screen = "level"
        elif index == 2:
            self._oeffne_shop()
        elif index == 3:
            self.screen = "bestenliste"
        elif index == 4:
            self.screen = "einstellungen"
        elif index == 5:
            self.abbruch_bestaetigen = True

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
            self._starte_level(self.level_nummer)
        elif index == 3:
            self.screen = "level"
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
            self.audio.stimme("combo2", vorschau=True)
        elif pygame.Rect(1030, 632, 205, 48).collidepoint(maus):
            self.screen = "menue"

    def _ergebnis_aktion(self, index: int) -> None:
        if self.spiel is None:
            self.screen = "menue"
            return
        if not self.spiel.gewonnen:
            self._starte_level(self.level_nummer)
        elif self.level_nummer >= 20:
            self.screen = "menue"
        else:
            self._starte_level(self.level_nummer + 1)

    def _ergebnis_klick(self, maus: tuple[int, int]) -> None:
        if pygame.Rect(420, 510, 210, 54).collidepoint(maus):
            if self.spiel is not None and not self.spiel.gewonnen:
                self._starte_level(self.level_nummer)
            else:
                self._ergebnis_aktion(0)
        elif pygame.Rect(650, 510, 210, 54).collidepoint(maus):
            self.screen = "level"

    def _update(self) -> None:
        self.zeit += self.delta
        self.klickpartikel = [p for p in self.klickpartikel if self.zeit-p[2] < .32]
        if self.screen != self.letzter_bildschirm:
            self.letzter_bildschirm = self.screen
            self.uebergangszeit = 0.22
        self.uebergangszeit = max(0.0, self.uebergangszeit - self.delta)
        if self.screen == "spiel" and self.animationsschritte and not self.abbruch_bestaetigen:
            if self.reduziert:
                self.animationsschritte.clear()
            else:
                self.animationszeit += self.delta
                while self.animationsschritte and self.animationszeit >= self.animationsschritte[0].dauer:
                    self.animationszeit -= self.animationsschritte.pop(0).dauer
                    if self.animationsschritte and self.animationsschritte[0].art == "treffer":
                        self._treffer_feedback(self.animationsschritte[0])
            if not self.animationsschritte:
                self._verarbeite_abschluss()
        if self.screen=="spiel" and not self.abbruch_bestaetigen:
            self.popup_zeit=max(0.,self.popup_zeit-self.delta)
            self.bildschirmeffekte.update(self.delta,self.reduziert)
            if self.spiel and self.spiel.beendet and not self.animationsschritte:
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
        else:
            self.punkte_animation = min(1.0, self.punkte_animation + self.delta * 2.8)
        if self.screen == "spiel" and self.spiel is not None and not self.tutorial_sichtbar and not self.animationsschritte:
            self.inaktivitaet += self.delta
            if self.inaktivitaet >= 8.0 and self.hinweis_zug is None:
                zuege = self.spiel.feld.legale_zuege()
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
        self.darstellung.hintergrund(self.zeichenflaeche, self.zeit, self.reduziert, "kosmos")
        # Exakter Titelentwurf aus der Konzeptphase; die Landschaft umrahmt ihn.
        cover = pygame.Rect(45, 18, 580, 247)
        if not self.darstellung.bild(self.zeichenflaeche, "kizuna_cover.png", cover):
            self.darstellung.panel(self.zeichenflaeche, cover)
            self.darstellung.text(self.zeichenflaeche, "KIZUNA", cover.center, 68, CYAN, True)
        if not self.reduziert:
            puls = 1 + int((math.sin(self.zeit*1.6)+1)*1.5)
            pygame.draw.rect(self.zeichenflaeche, (95, 220, 232), cover, puls, border_radius=14)
        self.darstellung.panel(self.zeichenflaeche, pygame.Rect(48, 275, 574, 398), (8, 28, 57), (97, 202, 220))
        labels = ("menue.start","menue.level","menue.shop","menue.bestliste","menue.einstellungen","menue.beenden")
        for index, schluessel in enumerate(labels):
            rechteck = MENUE_TASTEN[index]
            self.darstellung.taste(self.zeichenflaeche, rechteck, self.uebersetzung(schluessel), index == self.fokus or self._hover(rechteck), groesse=22)
        self.darstellung.panel(self.zeichenflaeche, pygame.Rect(742, 105, 476, 550), (12, 31, 65), (142, 179, 238))
        typ = int(self.zeit // 8) % 7 if not self.reduziert else 0
        bob = 0 if self.reduziert else int(math.sin(self.zeit*1.4)*4)
        portr = pygame.Rect(820, 145+bob, 320, 320)
        self.darstellung.portraet(self.zeichenflaeche, portr, typ, self.zeit, reduziert=self.reduziert)
        # Beim Figurenwechsel blendet das alte, gecachte Porträt weich aus.
        phase = self.zeit % 8
        if not self.reduziert and self.zeit >= 8 and phase < .42:
            vorher = pygame.Surface(portr.size, pygame.SRCALPHA)
            self.darstellung.portraet(vorher, vorher.get_rect(), (typ-1)%7, self.zeit, reduziert=True)
            vorher.set_alpha(round(255*(1-phase/.42)))
            self.zeichenflaeche.blit(vorher,portr)
        self.darstellung.text(self.zeichenflaeche,self.uebersetzung(f"figur.{typ}"),(980,496),30,FARBEN_FIGUREN[typ],True)
        self.darstellung.text_umgebrochen(self.zeichenflaeche,self.uebersetzung(f"figur.dialog.{typ}"),(775,525),410,17,WEISS)
        progress = len(self.speicherung.daten["abgeschlossen"])
        self.darstellung.text(self.zeichenflaeche,self.uebersetzung("menue.fortschritt",fortschritt=progress),(980,602),17,CYAN,True)
        self.darstellung.text(self.zeichenflaeche,self.uebersetzung("menue.muenzen",muenzen=self.speicherung.daten["muenzen"]),(980,630),17,GOLD,True)
        self.darstellung.taste(self.zeichenflaeche,PROFIL_TASTE,self.uebersetzung("profil.aktuell",name=self.speicherung.daten.get("spielername","")),self._hover(PROFIL_TASTE),groesse=17)
        self._sprache_taste()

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
        self.darstellung.hintergrund(self.zeichenflaeche, self.zeit, self.reduziert)
        self._zeichne_kopfzeile(
            self.uebersetzung("menue.level"),
            self.uebersetzung(
                "level.fortschritt",
                abgeschlossen=len(self.speicherung.daten["abgeschlossen"]),
            ),
        )
        for index, level in enumerate(self.level_liste):
            spalte = index % 4
            zeile = index // 4
            rechteck = pygame.Rect(58 + spalte * 292, 150 + zeile * 91, 270, 76)
            freigeschaltet = level.nummer <= self.speicherung.daten["freigeschaltet"]
            sterne = self.speicherung.daten["sterne"].get(str(level.nummer), 0)
            self.darstellung.panel(
                self.zeichenflaeche,
                rechteck,
                (14, 57, 91) if freigeschaltet else (29, 39, 61),
                FARBEN_FIGUREN[(level.nummer - 1) % 7] if freigeschaltet else (70, 81, 103),
                13,
            )
            self.darstellung.text(
                self.zeichenflaeche,
                str(level.nummer).zfill(2),
                (rechteck.x + 14, rechteck.y + 13),
                25,
                GOLD if freigeschaltet else (123, 137, 155),
            )
            self.darstellung.text(
                self.zeichenflaeche,
                self.uebersetzung(level.kapitel),
                (rechteck.x + 58, rechteck.y + 12),
                16,
                WEISS if freigeschaltet else (137, 146, 162),
            )
            for i in range(3):
                self.darstellung.stern(self.zeichenflaeche,(rechteck.x+68+i*22,rechteck.y+43),9,i<sterne)
            self.darstellung.text(self.zeichenflaeche,self.uebersetzung("level.drei_sterne",punkte=level.sterne[2]),(rechteck.x+58, rechteck.y+56),12,GOLD if freigeschaltet else (142,155,175))
            if not freigeschaltet:
                self.darstellung.text(
                    self.zeichenflaeche,
                    self.uebersetzung("level.gesperrt"),
                    (rechteck.right - 72, rechteck.y + 28),
                    12,
                    (154, 165, 181),
                )
            else:
                rekord = self.speicherung.daten["bestwerte"].get(str(level.nummer), 0)
                if rekord:
                    self.darstellung.text(self.zeichenflaeche,self.uebersetzung("level.rekord",punkte=rekord),(rechteck.right-106,rechteck.y+36),12,CYAN)
            if freigeschaltet and (index == self.level_fokus or self._hover(rechteck)):
                pygame.draw.rect(
                    self.zeichenflaeche,
                    CYAN,
                    rechteck,
                    2,
                    border_radius=13,
                )
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung(
                "menue.muenzen", muenzen=self.speicherung.daten["muenzen"]
            ),
            (66, 625),
            17,
            GOLD,
        )
        shop = pygame.Rect(955, 632, 135, 50)
        zurueck = pygame.Rect(1100, 632, 135, 50)
        self.darstellung.taste(self.zeichenflaeche, shop, self.uebersetzung("menue.shop"), self._hover(shop), groesse=17)
        self.darstellung.taste(self.zeichenflaeche, zurueck, self.uebersetzung("menue.zurueck"), self._hover(zurueck), groesse=17)

    def _zeichne_spielfeld(self) -> None:
        if self.spiel is None:
            return
        level = self.spiel.level
        self.darstellung.hintergrund(
            self.zeichenflaeche,
            self.zeit,
            self.reduziert,
            thema=level.hintergrund,
        )
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung("spiel.level", nummer=level.nummer),
            (48, 34),
            30,
            WEISS,
        )
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung(level.kapitel),
            (50, 75),
            18,
            CYAN,
        )
        self.darstellung.panel(
            self.zeichenflaeche, pygame.Rect(36, 132, 192, 528)
        )
        typ = (level.nummer + int(self.zeit // 8)) % 7
        self.darstellung.portraet(
            self.zeichenflaeche,
            pygame.Rect(93, 151, 78, 78),
            typ,
            self.zeit,
            reduziert=self.reduziert,
        )
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung(f"figur.{typ}"),
            (132, 245),
            19,
            FARBEN_FIGUREN[typ],
            zentriert=True,
        )
        self.darstellung.text_umgebrochen(
            self.zeichenflaeche,
            self.uebersetzung("spiel.hinweis"),
            (50, 274),
            max_breite=164,
            groesse=14,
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
            self.uebersetzung("spiel.ziel", punkte=level.punkteziel),
            (1020, 173),
            16,
            WEISS,
        )
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung("spiel.zuege", zuege=self.spiel.zuege),
            (820, 224),
            20,
            CYAN,
        )
        # Sanft interpolierter Fortschrittsbalken; Wertung bleibt im Spielzustand.
        punktestand_animiert = self.punkte_von+(self.punkte_bis-self.punkte_von)*self.punkte_animation
        anteil = min(1., punktestand_animiert / max(1, level.punkteziel))
        balken = pygame.Rect(820, 202, 385, 9)
        pygame.draw.rect(self.zeichenflaeche,(53,74,113),balken,border_radius=5)
        if anteil > 0:
            pygame.draw.rect(self.zeichenflaeche,TUERKIS,pygame.Rect(balken.x,balken.y,max(1,int(balken.width*anteil)),balken.height),border_radius=5)
        if self.punkte_animation < 1 and self.punkte_bis > self.punkte_von and not self.reduziert:
            self.darstellung.text(self.zeichenflaeche,f"+{self.punkte_bis-self.punkte_von}",(1000,195-int(25*self.punkte_animation)),18,GOLD,True)
        if level.sammelziele:
            ypos = 271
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
                (820, 310 if level.sammelziele else 271),
                16,
                (194, 225, 255),
            )
        # Alle drei Schwellen stehen während des gesamten Levels im HUD.
        self.darstellung.text(self.zeichenflaeche,self.uebersetzung("spiel.sternziele"),(820,344),17,CYAN)
        for i,schwelle in enumerate(level.sterne):
            x=864+i*135
            erreicht=self.spiel.ziel_erreicht and punktestand_animiert>=schwelle
            self.darstellung.stern(self.zeichenflaeche,(x,389),22,erreicht)
            self.darstellung.text(self.zeichenflaeche,str(schwelle),(x,424),18,GOLD if erreicht else WEISS,True)
        if self.spiel.ziel_erreicht and not self.spiel.beendet:
            self.darstellung.text(self.zeichenflaeche,self.uebersetzung("spiel.ziel_erreicht"),(1012,454),15,CYAN,True)
            self.darstellung.taste(self.zeichenflaeche,LEVEL_ABSCHLUSS,self.uebersetzung("spiel.abschliessen"),True,bool(self.animationsschritte),groesse=17)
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
        pygame.draw.rect(
            self.zeichenflaeche,
            (8, 24, 52),
            pygame.Rect(BRETT_X - 9, BRETT_Y - 9, TILE * 8 + 18, TILE * 8 + 18),
            border_radius=17,
        )
        schritt = self.animationsschritte[0] if self.animationsschritte else None
        hindernisse = schritt.hindernisse if schritt else self.spiel.feld.hindernisse
        for zeile in range(SPIELFELD_GROESSE):
            for spalte in range(SPIELFELD_GROESSE):
                position = (zeile, spalte)
                rechteck = pygame.Rect(
                    BRETT_X + spalte * TILE + 2,
                    BRETT_Y + zeile * TILE + 2,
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
                    mitte = rechteck.center
                    pygame.draw.polygon(
                        self.zeichenflaeche,
                        (144, 200, 231),
                        [
                            (mitte[0], mitte[1] - 15),
                            (mitte[0] + 14, mitte[1]),
                            (mitte[0], mitte[1] + 15),
                            (mitte[0] - 14, mitte[1]),
                        ],
                    )
                    pygame.draw.polygon(
                        self.zeichenflaeche,
                        (208, 244, 255),
                        [
                            (mitte[0], mitte[1] - 12),
                            (mitte[0] + 10, mitte[1]),
                            (mitte[0], mitte[1] + 12),
                            (mitte[0] - 10, mitte[1]),
                        ],
                        2,
                    )
                    self.darstellung.text(
                        self.zeichenflaeche,
                        str(hindernisse[zeile][spalte]),
                        (mitte[0], mitte[1]),
                        15,
                        WEISS,
                        True,
                    )
                if schritt is None and self.hinweis_zug and position in self.hinweis_zug:
                    pulse = 2 if self.reduziert else 2 + int((math.sin(self.zeit * 5) + 1) * 1.5)
                    pygame.draw.rect(
                        self.zeichenflaeche, GOLD, rechteck, pulse, border_radius=10
                    )
                if (
                    self.letzter_treffer_timer > 0
                    and not self.reduziert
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
        for index, produkt in enumerate(POWERUPS):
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
        if self.screen == "spiel" and self.bildschirmeffekte.aktiv and not self.reduziert and not self.tutorial_sichtbar:
            self.bildschirmeffekte.zeichne(self.zeichenflaeche,self.darstellung,self.uebersetzung)
        elif self.popup_schritt is not None and self.popup_zeit>0:
            self._zeichne_popup()
        if self.tutorial_sichtbar:
            self._zeichne_tutorial()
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
        t = min(1.0, max(0.0, self.animationszeit / schritt.dauer))
        weich = t*t*(3-2*t)
        alte_maske = self.zeichenflaeche.get_clip()
        self.zeichenflaeche.set_clip(pygame.Rect(BRETT_X, BRETT_Y, TILE*8, TILE*8))
        for figur in schritt.figuren:
            z = figur.start[0] + (figur.ziel[0]-figur.start[0])*weich
            s = figur.start[1] + (figur.ziel[1]-figur.start[1])*weich
            groesse = TILE-12
            if schritt.art == "mischen":
                groesse = max(2, int(groesse * weich))
            if schritt.art == "treffer" and figur.ziel in schritt.treffer:
                groesse = max(1, int(groesse * (1-t*.95)))
            rect = pygame.Rect(0,0,groesse,groesse)
            rect.center = (round(BRETT_X+(s+.5)*TILE),round(BRETT_Y+(z+.5)*TILE))
            self.darstellung.portraet(self.zeichenflaeche,rect,figur.typ,self.zeit,spezial=figur.spezial)
        if schritt.art == "treffer":
            for (z,s),spezial in schritt.spezial_aktiv.items():
                x=BRETT_X+s*TILE+TILE//2; y=BRETT_Y+z*TILE+TILE//2
                farbe=(120,244,255)
                breite=max(1,int(8*(1-t)))
                if spezial in ("linie_h","kreuz"):
                    pygame.draw.line(self.zeichenflaeche,farbe,(BRETT_X,y),(BRETT_X+TILE*8,y),breite)
                if spezial in ("linie_v","kreuz"):
                    pygame.draw.line(self.zeichenflaeche,farbe,(x,BRETT_Y),(x,BRETT_Y+TILE*8),breite)
                if spezial=="diagonal":
                    for richtung in (-1,1):
                        pygame.draw.line(self.zeichenflaeche,(150,252,185),(x-512,y-richtung*512),(x+512,y+richtung*512),breite)
                if spezial in ("explosion","nova","aura"):
                    pygame.draw.circle(self.zeichenflaeche,(255,145,201),(x,y),int(18+170*t),breite)
            for (z,s),spezial in schritt.spezial_neu.items():
                x=BRETT_X+s*TILE+TILE//2;y=BRETT_Y+z*TILE+TILE//2
                pygame.draw.circle(self.zeichenflaeche,GOLD,(x,y),int(22+25*t),2)
            for z,s in schritt.treffer:
                x,y = BRETT_X+s*TILE+TILE//2, BRETT_Y+z*TILE+TILE//2
                pygame.draw.circle(self.zeichenflaeche,GOLD,(x,y),max(2,int(5+35*t)),2)
                for k in range(8):
                    winkel = k*math.tau/8
                    distanz = 7+35*t
                    px,py = int(x+math.cos(winkel)*distanz),int(y+math.sin(winkel)*distanz)
                    pygame.draw.circle(self.zeichenflaeche, (GOLD,CYAN,(255,143,214))[k%3],(px,py),max(1,int(5*(1-t))))
        if schritt.art=="treffer" and schritt.punkte and schritt.treffer:
            z=sum(y for y,_ in schritt.treffer)/len(schritt.treffer)
            s=sum(x for _,x in schritt.treffer)/len(schritt.treffer)
            x=int(BRETT_X+(s+.5)*TILE);y=int(BRETT_Y+(z+.5)*TILE-24*t)
            self.darstellung.text(self.zeichenflaeche,f"+{schritt.punkte}",(x+2,y+2),27,(7,24,49),True)
            self.darstellung.text(self.zeichenflaeche,f"+{schritt.punkte}",(x,y),27,GOLD,True)
        self.zeichenflaeche.set_clip(alte_maske)

    def _zeichne_tutorial(self) -> None:
        schicht = pygame.Surface((BREITE, HOEHE), pygame.SRCALPHA)
        schicht.fill((4, 10, 28, 185))
        self.zeichenflaeche.blit(schicht, (0, 0))
        self.darstellung.panel(self.zeichenflaeche, pygame.Rect(205, 100, 870, 520), (12,35,72), CYAN, 22)
        self.darstellung.text(self.zeichenflaeche,self.uebersetzung("spiel.tutorial_titel"),(640,153),34,GOLD,True)
        for i in range(4):
            y=205+i*74
            pygame.draw.circle(self.zeichenflaeche,(32,118,147),(259,y+16),18)
            self.darstellung.text(self.zeichenflaeche,str(i+1),(259,y+16),18,WEISS,True)
            self.darstellung.text_umgebrochen(self.zeichenflaeche,self.uebersetzung(f"spiel.tutorial_schritt{i+1}"),(296,y),720,21,WEISS)
        self.darstellung.taste(self.zeichenflaeche,TUTORIAL_SKIP,self.uebersetzung("spiel.tutorial_skip"),self._hover(TUTORIAL_SKIP),groesse=20)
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
        status="einstellung.stimmen_geladen" if self.audio.stimmen else "einstellung.stimmen_fehlen"
        self.darstellung.text_umgebrochen(self.zeichenflaeche,self.uebersetzung(status),(962,430),233,15,WEISS)
        probe=pygame.Rect(950,510,250,48)
        self.darstellung.taste(self.zeichenflaeche,probe,self.uebersetzung("einstellung.stimmprobe"),self._hover(probe),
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
            self.uebersetzung("spiel.kampagnenende")
            if gewonnen and self.level_nummer == 20
            else self.uebersetzung("spiel.sieg" if gewonnen else "spiel.niederlage")
        )
        self.darstellung.text(
            self.zeichenflaeche, titel, (640, 224), 29, GOLD if gewonnen else WEISS, True
        )
        self.darstellung.text(
            self.zeichenflaeche,
            self.uebersetzung("spiel.level", nummer=self.level_nummer),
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
                    "spiel.praemie",
                    muenzen=self.abschluss_belohnung,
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
            self.uebersetzung("menue.level"),
            self._hover(rechte_taste),
            groesse=17,
        )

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
