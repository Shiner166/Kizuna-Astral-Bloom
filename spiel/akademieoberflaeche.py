"""Astral Academy: interaktive Übungsstunden mit isolierten Spielzuständen.

Die Lehrstunde berechnet dieselben Züge wie das Kampagnenmodell. Der eigene
Animationscontroller übernimmt nur die Abspiel- und Zeichenfunktionen der
Anwendung, niemals deren Spielstand, Inventar oder aktives Kampagnenbrett.
"""
from __future__ import annotations

import math
import logging
import pygame

from spiel.darstellung import CYAN, GOLD, WEISS, FARBEN_FIGUREN, BREITE, HOEHE
from spiel.effekte import Bildschirmeffekte
from spiel.figur import SPEZIALFAEHIGKEITEN
from spiel.weltoberflaeche import _fit

LOGGER = logging.getLogger(__name__)
AKADEMIE_GRUPPEN = ("grundlagen", "erzeugung", "aktivierung", "kombinationen",
                    "teams", "powerups", "boss")
GRUPPEN_FARBEN = (CYAN, (255, 143, 194), (142, 183, 255), (196, 159, 255),
                 (113, 237, 182), GOLD, (255, 119, 147))
GRUPPEN_FIGUREN = (0, 2, 1, 3, 5, 4, 6)
AKADEMIE_TEXTE = {
    # Separater zweisprachiger Katalog; die schon vorhandenen Spieltexte
    # (Bossinformationen, Kraftnamen, Power-ups usw.) bleiben in Sprachdateien.
    "titel": ("Astral-Akademie", "Astral Academy"),
    "untertitel": ("Dein Trainingsreich für alle Astralkräfte.", "Your training realm for every astral power."),
    "auswahl": ("Lernmodule", "Training modules"),
    "fortschritt": ("{anzahl} / {gesamt} Lektionen gemeistert", "{anzahl} / {gesamt} lessons mastered"),
    "gruppe.grundlagen": ("Grundlagen", "Fundamentals"),
    "gruppe.erzeugung": ("Erzeugen + aktivieren", "Create + activate"),
    "gruppe.aktivierung": ("Kettenreaktionen", "Chain reactions"),
    "gruppe.kombinationen": ("Kraftkombinationen", "Power combinations"),
    "gruppe.teams": ("Teamkräfte", "Team powers"),
    "gruppe.powerups": ("Power-ups", "Power-ups"),
    "gruppe.boss": ("Wächterkämpfe", "Guardian battles"),
    "seite": ("Seite {seite} / {gesamt}", "Page {seite} / {gesamt}"),
    "start": ("Üben", "Practice"),
    "start_zwei": ("2 Schritte · Üben", "2 steps · Practice"),
    "wiederholen": ("Erneut üben", "Practice again"),
    "abgeschlossen": ("Gemeistert", "Mastered"),
    "offen": ("Bereit zum Üben", "Ready to practice"),
    "zurueck": ("Lektionen", "Lessons"),
    "verlassen": ("Verlassen", "Exit academy"),
    "demo": ("Vorführen [D]", "Demonstrate [D]"),
    "neu": ("Neustart [R]", "Restart [R]"),
    "tipp_an": ("Tipp an [H]", "Hint on [H]"),
    "tipp_aus": ("Tipp aus [H]", "Hint off [H]"),
    "naechste": ("Nächste Lektion [N]", "Next lesson [N]"),
    "aufgabe": ("DEINE AUFGABE", "YOUR TASK"),
    "schritt": ("SCHRITT {zahl}/{gesamt} · {name}", "STEP {zahl}/{gesamt} · {name}"),
    "schritt.erzeugen": ("Erzeugen", "Create"),
    "schritt.aktivieren": ("Aktivieren", "Activate"),
    "schritte_fertig": ("BEIDE SCHRITTE ABGESCHLOSSEN", "BOTH STEPS COMPLETE"),
    "schritte_fertig_text": ("Die Spezialfigur wurde erzeugt und auf demselben Brett aktiviert.",
                             "The power was created and activated on the same board."),
    "schritt_weiter": ("Spezialfigur erzeugt!", "Power created!"),
    "schritt_weiter_text": ("Aktiviere die soeben erzeugte Spezialfigur auf diesem Brett.",
                            "Activate the power you just created on this board."),
    "schritt_status": ("{anzahl}/{gesamt} Schritte geschafft", "{anzahl}/{gesamt} steps complete"),
    "anleitung": ("Mit zwei benachbarten Figuren oder Pfeiltasten und Enter tauschen.",
                  "Swap adjacent portraits with two clicks or arrow keys and Enter."),
    "anleitung_power": ("Wähle ein Power-up; beim Hammer wähle anschließend ein Feld.",
                        "Select a power-up; for the hammer, then select a tile."),
    "anleitung_hammer": ("Wähle jetzt das Zielfeld für den Hammer.",
                         "Now select the tile to remove with the hammer."),
    "anleitung_auswahl": ("Gold markiert den Lernzug. H schaltet den Hinweis um.",
                          "Gold outlines the practice move. H toggles the hint."),
    "ohne_hinweis": ("Der Lernzug ist ausgeblendet. H zeigt ihn wieder an.",
                     "The move hint is hidden. H shows it again."),
    "weiter_hilfe": ("Du kannst die nächste Lektion öffnen oder diese Übung wiederholen.",
                   "Open the next lesson or repeat this exercise."),
    "demo_vor": ("Vorführung: beobachte den markierten Zug.", "Demonstration: watch the highlighted move."),
    "demo_laeuft": ("Vorführung läuft …", "Demonstration in progress …"),
    "demo_nach": ("So wirkt der Zug. Das Brett wird für deinen Versuch neu aufgebaut.",
                  "This is the result. The board resets for your own attempt."),
    "demo_fertig": ("Jetzt bist du dran! Probiere den Zug selbst.",
                    "Your turn! Try the move yourself."),
    "demo_fertig_zwei": ("Jetzt bist du dran! Erzeuge die Kraft und aktiviere sie.",
                         "Your turn! Create the power, then activate it."),
    "laeuft": ("Die Astralkraft entfaltet sich …", "Astral power is unfolding …"),
    "versuch": ("Wähle deinen Zug", "Make your move"),
    "erfolg": ("Lektion gemeistert!", "Lesson mastered!"),
    "erfolg_text": ("Das echte Spielmodell bestätigt dein Ziel. Trainiere weiter oder wähle die nächste Lektion.",
                    "The real game rules confirm your goal. Practice again or choose the next lesson."),
    "speicherfehler": ("Fortschritt konnte nicht gespeichert werden. Diese Lektion bleibt in dieser Sitzung gemeistert.",
                       "Progress could not be saved. This lesson remains mastered for this session."),
    "fehlversuch": ("Noch nicht geschafft", "Not quite there yet"),
    "fehlversuch_text": ("Der Zug war möglich, hat das Lernziel aber nicht erfüllt. Starte neu oder schau dir die Vorführung an.",
                          "That move was valid but did not meet the lesson goal. Restart or watch the demonstration."),
    "ungueltig": ("Kein gültiger Lernzug. Wähle andere Figuren.", "Not a valid move. Choose different portraits."),
    "demofehler": ("Die Vorführung konnte das Lernziel nicht bestätigen.", "The demonstration could not confirm the lesson goal."),
    "sicher": ("Übungsbrett · Keine Münzen oder Items werden verbraucht.",
               "Practice board · No coins or items are consumed."),
    "kraefte": ("Kräfte ausgelöst", "Powers triggered"),
    "inventar": ("ÜBUNGS-POWER-UPS", "PRACTICE POWER-UPS"),
    "hinweis_tasten": ("← ↑ ↓ → / Enter · D Vorführung · R Neu · H Tipp",
                       "← ↑ ↓ → / Enter · D Demo · R Restart · H Hint"),
    "auswahl_tasten": ("Tab: Modul · Pfeiltasten: Lektion · Enter: Öffnen",
                       "Tab: module · Arrow keys: lesson · Enter: open"),
    "kurs_hinweis": ("Wähle ein Modul und eine Übung. Jede Lektion kann beliebig oft wiederholt werden.",
                     "Choose a module and a lesson. Repeat any lesson as often as you like."),
}

AK_GRUPPEN_RECHTECKE = tuple(pygame.Rect(24, 126+i*66, 252, 57) for i in range(len(AKADEMIE_GRUPPEN)))
AK_KARTEN = tuple(pygame.Rect(298 + (i % 2)*480, 152 + (i//2)*151, 458, 138) for i in range(6))
AK_ZURUECK = pygame.Rect(24, 644, 218, 48)
AK_SEITE_ZURUECK = pygame.Rect(784, 644, 84, 48)
AK_SEITE_WEITER = pygame.Rect(1168, 644, 84, 48)
AK_DEMO = pygame.Rect(253, 644, 155, 48)
AK_NEU = pygame.Rect(418, 644, 157, 48)
AK_TIPP = pygame.Rect(585, 644, 180, 48)
AK_NAECHSTE = pygame.Rect(791, 644, 239, 48)
AK_VERLASSEN = pygame.Rect(1040, 644, 212, 48)
AK_TEXT_OBEN = pygame.Rect(1164, 348, 38, 24)
AK_TEXT_UNTEN = pygame.Rect(1206, 348, 38, 24)
AK_POWERUPS = ("hammer", "zeitkristall", "sternenwirbel")
AK_POWERUP_RECHTECKE = tuple(pygame.Rect(805+i*146, 500, 140, 91) for i in range(3))
AK_BRETT = pygame.Rect(255, 108, 512, 512)
AK_KACHEL = 64
AK_DEMO_VORBEREITUNG = .65
AK_DEMO_NACHKLANG = 1.10

# Bewusst begrenzte Wiederverwendung des bestehenden V8.1-Abspielers. Alle
# Attribute dieser Methoden werden von der Akademie instanzlokal gehalten.
_ABSPIEL_METHODEN = (
    "_animationsfolge_zuruecksetzen", "_spezialmotiv", "_treffer_feedback",
    "_boss_feedback", "_beginne_animationsschritt", "_start_animation",
    "_ueberspringe_animationen", "_verstreiche_feedback_zeit",
    "_verarbeite_animationen", "_zeichne_brett", "_zeichne_bewegungen",
    "_zeichne_spieloverlays", "_zeichne_popup",
)


def _zeilen(d, inhalt, breite, groesse):
    """Wortweiser Umbruch, auch bei einzelnen sehr langen Begriffen."""
    schrift = d.schrift(groesse)
    zeilen = []
    for absatz in inhalt.split("\n"):
        zeile = ""
        for wort in absatz.split():
            if schrift.size(wort)[0] > breite:
                # Notfallumbruch ohne aus Karten herausragende Wörter.
                if zeile:
                    zeilen.append(zeile)
                    zeile = ""
                teil = ""
                for buchstabe in wort:
                    if teil and schrift.size(teil+buchstabe)[0] > breite:
                        zeilen.append(teil)
                        teil = buchstabe
                    else:
                        teil += buchstabe
                zeile = teil
            elif not zeile:
                zeile = wort
            elif schrift.size(zeile+" "+wort)[0] <= breite:
                zeile += " "+wort
            else:
                zeilen.append(zeile)
                zeile = wort
        if zeile or not absatz:
            zeilen.append(zeile)
    return zeilen


def _kurztext(d, b, text, rect, groesse, farbe, max_zeilen=2):
    zeilen = _zeilen(d, text, rect.w, groesse)
    sichtbar = zeilen[:max_zeilen]
    if len(zeilen) > max_zeilen and sichtbar:
        letzte = sichtbar[-1]
        while letzte and d.schrift(groesse).size(letzte+"…")[0] > rect.w:
            letzte = letzte[:-1]
        sichtbar[-1] = letzte.rstrip()+"…"
    for i, zeile in enumerate(sichtbar):
        d.text(b, zeile, (rect.x, rect.y+i*(groesse+4)), groesse, farbe)


class AkademieOberflaeche:
    """Eigene Menüführung, Demonstration, Versuchsprüfung und Animation."""

    # Der normale Brett-/Cut-in-Abspieler kennt den Bildschirmnamen "spiel".
    # Das ist nur diese lokale Fassade; app.screen bleibt dabei "akademie".
    screen = "spiel"
    brett_x, brett_y = AK_BRETT.topleft
    tutorial_sichtbar = kapitel_intro = boss_tutorial_sichtbar = False
    hammer_zielauswahl = False
    # Die Akademie teilt den Kampfabspieler, aber nicht die Bossarena-Kinematik.
    # Lernzüge dürfen nie auf einen Kampagnenauftritt oder eine Siegessequenz warten.
    boss_auftritt_zeit = boss_sieg_zeit = 0.0

    def __init__(self, app):
        # Lazy import verhindert eine zyklische Modulabhängigkeit beim Start.
        from spiel.anwendung import Anwendung
        from spiel.akademie import lektionen
        self.app = app
        self.lektion_liste = tuple(lektionen())
        self.ansicht = "auswahl"
        self.gruppe = AKADEMIE_GRUPPEN[0]
        self.seite = 0
        self.lektion_fokus = 0
        self.lektion = None
        self.zustand = None
        self.rueckkehr = "menue"
        self.zeit = 0.
        self.ergebnis = None
        self.phase = "bereit"
        self.demonstration = False
        self.vorgefuehrt = False
        self.aufgaben_scroll = 0
        self.hinweis = True
        self.auswahl = None
        self.cursor = (0, 0)
        self.tastatur = False
        self.hinweis_zug = None
        self.hammer_modus = False
        self.status = "versuch"
        self.speicherfehler = False
        self._demo_zeit = 0.
        self._aktion_gueltig = False
        self._aktion_erfolg = False
        self._schritt_erfolg = False
        # Die Anzeige wechselt erst, nachdem die Treffer-, Fall- und
        # Spezialeffekte des vorigen Lernzuges abgespielt wurden.
        self._sichtbare_schritte = 0
        self._aufgabe_schritt = ("", "")
        # Obligatorische Einführung nutzt dieselben Übungen, ohne den normalen
        # Akademiefortschritt oder die Navigation ihrer freien Auswahl zu ändern.
        self.einstieg_stufe = 0
        self._lokal_abgeschlossen: set[str] = set()
        self._abgeschlossen: set[str] = set()

        self.bildschirmeffekte = Bildschirmeffekte()
        self.animationsschritte = []
        self.animationszeit = 0.
        self._animationschritt_gestartet = False
        self._wandel_ausstehend = False
        self.cutin_zeit = self.wandel_zeit = 0.
        self.cutin_typ = self.reaktion_typ = 0
        self.cutin_art = "linie_h"
        self.cutin_teilnehmer = ()
        self.cutin_team = ""
        self.cutin_ultimate_typ = -1
        self.popup_schritt = self.boss_info = None
        self.popup_zeit = self.team_zeit = self.boss_info_zeit = 0.
        self.team_name = ""
        self.letzter_treffer_timer = 0.
        self.punkte_animation = 1.
        self._angriff_laeuft = Anwendung.animation_laeuft.fget
        self._stimme_fuer_treffer = Anwendung._stimme_fuer_treffer
        for name in _ABSPIEL_METHODEN:
            setattr(self, name, getattr(Anwendung, name).__get__(self, type(self)))

    @property
    def darstellung(self):
        return self.app.darstellung

    @property
    def zeichenflaeche(self):
        return self.app.zeichenflaeche

    @property
    def audio(self):
        return self.app.audio

    @property
    def reduziert(self):
        return self.app.reduziert

    @property
    def spiel(self):
        return self.zustand

    @property
    def animation_laeuft(self):
        return self._angriff_laeuft(self)

    def uebersetzung(self, schluessel, **werte):
        if schluessel.startswith("akademie."):
            lokal = AKADEMIE_TEXTE.get(schluessel.split(".", 1)[1])
            if lokal:
                return lokal[0 if self.app.sprache.sprache == "de" else 1].format(**werte)
        return self.app.uebersetzung(schluessel, **werte)

    def _text(self, schluessel, **werte):
        return self.uebersetzung("akademie."+schluessel, **werte)

    def _lektion_titel(self, lektion):
        return lektion.titel_de if self.app.sprache.sprache == "de" else lektion.titel_en

    def _lektion_aufgabe(self, lektion):
        return lektion.aufgabe_de if self.app.sprache.sprache == "de" else lektion.aufgabe_en

    def _schritt_aufgabe(self):
        if (self.lektion is not None and self.lektion.anzahl_schritte > 1
                and self._sichtbare_schritte == self.lektion.anzahl_schritte):
            return self._text("schritte_fertig_text")
        return self._aufgabe_schritt[0 if self.app.sprache.sprache == "de" else 1]

    def _aktueller_lernzug(self):
        if self.lektion is None or self.zustand is None:
            return None
        return self.lektion.lektion_aktion(self.zustand)

    def _schritt_aktualisieren(self):
        self._sichtbare_schritte = self.lektion.aktueller_schritt(self.zustand)
        if self._sichtbare_schritte < self.lektion.anzahl_schritte:
            self._aufgabe_schritt = tuple(self.lektion.lektion_aufgabe(self.zustand, sprache)
                                          for sprache in ("de", "en"))
        self.aufgaben_scroll = 0

    def _hover(self, rect):
        return rect.collidepoint(self.app.maus)

    @property
    def gruppenlektionen(self):
        return tuple(l for l in self.lektion_liste if l.gruppe == self.gruppe)

    @property
    def seitenzahl(self):
        return max(1, math.ceil(len(self.gruppenlektionen)/len(AK_KARTEN)))

    @property
    def sichtbare_lektionen(self):
        start = self.seite * len(AK_KARTEN)
        return self.gruppenlektionen[start:start+len(AK_KARTEN)]

    def oeffnen(self, gruppe=None, rueckkehr="menue"):
        """Öffnet den unabhängigen Lektionskatalog, etwa direkt beim Bossmodul."""
        self._zur_auswahl()
        self.rueckkehr = rueckkehr
        self._abgeschlossen = set(self.app.speicherung.daten.get("akademie_abgeschlossen", ()))
        self._abgeschlossen.update(self._lokal_abgeschlossen)
        self._gruppe_waehlen(gruppe if gruppe in AKADEMIE_GRUPPEN else AKADEMIE_GRUPPEN[0])
        self.ansicht = "auswahl"
        self.app.screen = "akademie"

    def _animationen_stoppen(self):
        # Trainingsrufe dürfen weder in den neuen Versuch noch bei Rückkehr
        # zur ursprünglichen Kampagnenpartie in deren Audiokontext gelangen.
        self.audio.stimmen_zuruecksetzen()
        self._animationsfolge_zuruecksetzen()
        self.bildschirmeffekte.zuruecksetzen()
        self.popup_schritt = self.boss_info = None
        self.popup_zeit = self.team_zeit = self.boss_info_zeit = 0.
        self.letzter_treffer_timer = 0.
        self.team_name = ""

    def _zur_auswahl(self):
        self._animationen_stoppen()
        self.ansicht = "auswahl"
        self.phase = "bereit"
        self.zustand = None
        self.lektion = None
        self.demonstration = False
        self.ergebnis = None

    def verlassen(self):
        self._zur_auswahl()
        self.app.screen = self.rueckkehr

    def _gruppe_waehlen(self, gruppe):
        self.gruppe = gruppe
        self.seite = self.lektion_fokus = 0

    def _seite_wechseln(self, delta):
        neue_seite = max(0, min(self.seitenzahl-1, self.seite+delta))
        if neue_seite != self.seite:
            self.seite = neue_seite
            self.lektion_fokus = self.seite*len(AK_KARTEN)

    def lektion_starten(self, lektion_id):
        """Startet eine deterministische Lektion per stabiler ID."""
        lektion = next((l for l in self.lektion_liste if l.id == lektion_id), None)
        if lektion is None:
            return False
        self.lektion = lektion
        self.gruppe = lektion.gruppe
        self.lektion_fokus = next(i for i, l in enumerate(self.gruppenlektionen) if l.id == lektion_id)
        self.seite = self.lektion_fokus // len(AK_KARTEN)
        self.ansicht = "lektion"
        self.aufgaben_scroll = 0
        self.vorgefuehrt = False
        self.hinweis = True
        self._zustand_neu()
        return True

    def _zustand_neu(self):
        if self.lektion is None:
            return
        self._animationen_stoppen()
        self.zustand = self.lektion.neu()
        self.phase = "bereit"
        self.status = "versuch"
        self.ergebnis = None
        self.auswahl = None
        self.cursor = (0, 0)
        self.tastatur = False
        self.hammer_modus = False
        self.demonstration = False
        self._demo_zeit = 0.
        self._aktion_gueltig = self._aktion_erfolg = self._schritt_erfolg = False
        self.speicherfehler = False
        self._schritt_aktualisieren()
        self._hinweis_aktualisieren()

    @staticmethod
    def _tausch_aktion(aktion):
        return (isinstance(aktion, tuple) and len(aktion) == 2
                and all(isinstance(p, tuple) and len(p) == 2 for p in aktion))

    def _hinweis_aktualisieren(self):
        self.hinweis_zug = None
        aktion = self._aktueller_lernzug()
        if (self.lektion and (self.hinweis or self.demonstration)
                and self.phase in ("bereit", "demo_vor")
                and self._tausch_aktion(aktion)):
            self.hinweis_zug = aktion

    def _demo_starten(self):
        if not self.lektion or self.phase in ("animation", "demo_vor", "demo_nach"):
            return
        self._zustand_neu()
        self.demonstration = True
        self.phase = self.status = "demo_vor"
        self._demo_zeit = AK_DEMO_VORBEREITUNG
        self._hinweis_aktualisieren()

    def _aktion_ausfuehren(self, aktion, demo=False):
        if not self.lektion or self.zustand is None:
            return
        if not demo and self.phase != "bereit":
            return
        self.demonstration = demo
        selbst = self.zustand
        # Falsche Aktionen dürfen Rücktausch-Schnappschüsse liefern, aber
        # niemals Schnappschüsse vom letzten Versuch noch einmal abspielen.
        selbst.animationsschritte.clear()
        gueltig = self.lektion.ausfuehren(selbst, aktion)
        self._aktion_gueltig = bool(gueltig)
        self._schritt_erfolg = self._aktion_gueltig and bool(self.lektion.schritt_erfolg(selbst))
        self._aktion_erfolg = self._aktion_gueltig and bool(self.lektion.erfolg(selbst))
        self.auswahl = None
        self.hammer_modus = False
        self.hinweis_zug = None
        self.phase = "animation"
        self.status = "demo_laeuft" if demo else "laeuft"
        self._start_animation()
        if self._tausch_aktion(aktion):
            self.audio.spiele("tausch" if gueltig else "auswahl")
        elif gueltig and not selbst.animationsschritte:
            # Zeitkristall und einige Power-ups haben keine Trefferwelle.
            self.audio.spiele("auswahl")
        if not self.animation_laeuft:
            self._versuch_abschliessen()

    def _versuch_abschliessen(self):
        if self._schritt_erfolg:
            self._schritt_aktualisieren()
        # Zwischen Erzeugung und Aktivierung bleibt exakt derselbe modellierte
        # Spielzustand erhalten. Nur die neue Zielmarkierung wird aktualisiert.
        if self._schritt_erfolg and not self._aktion_erfolg:
            if self.demonstration:
                self.phase = self.status = "demo_vor"
                self._demo_zeit = AK_DEMO_VORBEREITUNG
            else:
                self.phase = "bereit"
                self.status = "schritt_weiter"
                self.ergebnis = None
            self._hinweis_aktualisieren()
            return
        if self.demonstration:
            self.phase = "demo_nach"
            self.status = "demo_nach" if self._aktion_erfolg else "demofehler"
            self._demo_zeit = AK_DEMO_NACHKLANG
            self.vorgefuehrt = self._aktion_erfolg
            return
        if not self._aktion_gueltig:
            self.phase = "bereit"
            self.status = "ungueltig"
            self._hinweis_aktualisieren()
            return
        self.ergebnis = self._aktion_erfolg
        if not self.ergebnis:
            self.phase = self.status = "fehlversuch"
            return
        self.phase = self.status = "erfolg"
        kennung = self.lektion.id
        # Nur eine selbstständig bestandene Lektion darf Fortschritt speichern.
        if kennung not in self._abgeschlossen:
            self._abgeschlossen.add(kennung)
            if not self.einstieg_stufe:
                self._lokal_abgeschlossen.add(kennung)
                try:
                    self.app.speicherung.akademie_abschliessen(kennung)
                except OSError:
                    self.speicherfehler = True
                    LOGGER.exception("Akademiefortschritt konnte nicht gespeichert werden.")
        self.audio.spiele("stern")

    def _naechste(self):
        if self.phase != "erfolg" or not self.lektion:
            return
        index = next(i for i, l in enumerate(self.lektion_liste) if l.id == self.lektion.id)
        if index+1 == len(self.lektion_liste):
            self._zur_auswahl()
        else:
            self.lektion_starten(self.lektion_liste[index+1].id)

    def update(self, delta):
        """Nichtblockierende, vom Frame-Delta gesteuerte Demonstration."""
        delta = max(0., delta)
        self.zeit += delta
        if self.ansicht != "lektion" or self.zustand is None:
            return
        if self.phase == "demo_vor":
            # Ein etwaiger Rest der letzten Kombo klingt normal aus; er darf
            # beim Vormerken des nächsten Lernzuges nicht stehen bleiben.
            self._verarbeite_animationen(delta)
            self._demo_zeit = max(0., self._demo_zeit-delta)
            if self._demo_zeit <= 0.:
                aktion = self._aktueller_lernzug()
                if aktion is None:
                    self._aktion_gueltig = self._schritt_erfolg = self._aktion_erfolg = False
                    self._versuch_abschliessen()
                else:
                    self._aktion_ausfuehren(aktion, demo=True)
            return
        if self.phase == "animation":
            self._verarbeite_animationen(delta)
            if not self.animation_laeuft:
                self._versuch_abschliessen()
            return
        self._verarbeite_animationen(delta)
        if self.phase == "demo_nach":
            self._demo_zeit = max(0., self._demo_zeit-delta)
            if self._demo_zeit <= 0.:
                vorher = self.vorgefuehrt
                self._zustand_neu()
                if vorher:
                    self.status = "demo_fertig_zwei" if self.lektion.anzahl_schritte > 1 else "demo_fertig"
                else:
                    self.status = "demofehler"

    def _feld_waehlen(self, position):
        if self.phase != "bereit" or self.zustand is None:
            return
        z, s = position
        if not (0 <= z < 8 and 0 <= s < 8):
            return
        if self.hammer_modus:
            self._aktion_ausfuehren(("hammer", position))
            return
        if self.zustand.feld.hindernisse[z][s] or position in self.zustand.hueter_felder:
            self.auswahl = None
            self.status = "ungueltig"
            return
        if self.auswahl == position:
            self.auswahl = None
        elif self.auswahl is not None and self.zustand.feld.benachbart(self.auswahl, position):
            self._aktion_ausfuehren((self.auswahl, position))
        else:
            self.auswahl = position
            self.status = "versuch"
            self.audio.spiele("auswahl")

    def _powerup_waehlen(self, name):
        if self.phase != "bereit" or self.gruppe != "powerups":
            return
        self.auswahl = None
        if name == "hammer":
            self.hammer_modus = not self.hammer_modus
            self.audio.spiele("auswahl")
        else:
            self._aktion_ausfuehren(name)

    def scrollen(self, delta):
        if self.ansicht == "auswahl":
            self._seite_wechseln(-1 if delta > 0 else 1)
        elif self.lektion is not None and delta:
            self._aufgabe_scrollen(-1 if delta > 0 else 1)

    def _aufgabe_scrollen(self, delta):
        zeilen = _zeilen(self.darstellung, self._schritt_aufgabe(), 423, 20)
        self.aufgaben_scroll = max(0, min(max(0, len(zeilen)-5), self.aufgaben_scroll+delta))

    def klick(self, maus):
        if self.ansicht == "auswahl":
            if AK_ZURUECK.collidepoint(maus):
                self.verlassen()
            elif AK_SEITE_ZURUECK.collidepoint(maus):
                self._seite_wechseln(-1)
            elif AK_SEITE_WEITER.collidepoint(maus):
                self._seite_wechseln(1)
            else:
                for gruppe, rect in zip(AKADEMIE_GRUPPEN, AK_GRUPPEN_RECHTECKE):
                    if rect.collidepoint(maus):
                        self._gruppe_waehlen(gruppe)
                        return
                for lektion, rect in zip(self.sichtbare_lektionen, AK_KARTEN):
                    if rect.collidepoint(maus):
                        self.lektion_starten(lektion.id)
                        return
            return
        if AK_ZURUECK.collidepoint(maus):
            self._zur_auswahl()
        elif AK_VERLASSEN.collidepoint(maus):
            self.verlassen()
        elif self.phase in ("animation", "demo_vor", "demo_nach"):
            return
        elif AK_DEMO.collidepoint(maus):
            self._demo_starten()
        elif AK_NEU.collidepoint(maus):
            self._zustand_neu()
        elif AK_TIPP.collidepoint(maus):
            self.hinweis = not self.hinweis
            self._hinweis_aktualisieren()
        elif AK_NAECHSTE.collidepoint(maus):
            self._naechste()
        elif AK_TEXT_OBEN.collidepoint(maus):
            self._aufgabe_scrollen(-1)
        elif AK_TEXT_UNTEN.collidepoint(maus):
            self._aufgabe_scrollen(1)
        elif AK_BRETT.collidepoint(maus):
            self.tastatur = False
            self.cursor = ((maus[1]-AK_BRETT.y)//AK_KACHEL, (maus[0]-AK_BRETT.x)//AK_KACHEL)
            self._feld_waehlen(self.cursor)
        elif self.gruppe == "powerups":
            for name, rect in zip(AK_POWERUPS, AK_POWERUP_RECHTECKE):
                if rect.collidepoint(maus):
                    self._powerup_waehlen(name)
                    return

    def taste(self, taste):
        if self.ansicht == "auswahl":
            if taste == pygame.K_ESCAPE:
                self.verlassen()
            elif taste == pygame.K_TAB:
                richtung = -1 if pygame.key.get_mods() & pygame.KMOD_SHIFT else 1
                self._gruppe_waehlen(AKADEMIE_GRUPPEN[(AKADEMIE_GRUPPEN.index(self.gruppe)+richtung) % len(AKADEMIE_GRUPPEN)])
            elif pygame.K_1 <= taste <= pygame.K_7:
                self._gruppe_waehlen(AKADEMIE_GRUPPEN[taste-pygame.K_1])
            elif taste in (pygame.K_PAGEUP, pygame.K_PAGEDOWN):
                self._seite_wechseln(-1 if taste == pygame.K_PAGEUP else 1)
            elif taste in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN) and self.gruppenlektionen:
                richtung = {pygame.K_LEFT:-1, pygame.K_RIGHT:1, pygame.K_UP:-2, pygame.K_DOWN:2}[taste]
                self.lektion_fokus = max(0, min(len(self.gruppenlektionen)-1, self.lektion_fokus+richtung))
                self.seite = self.lektion_fokus // len(AK_KARTEN)
            elif taste in (pygame.K_RETURN, pygame.K_SPACE) and self.gruppenlektionen:
                self.lektion_starten(self.gruppenlektionen[self.lektion_fokus].id)
            return
        if taste == pygame.K_ESCAPE:
            if self.hammer_modus:
                self.hammer_modus = False
            else:
                self._zur_auswahl()
        elif self.phase in ("animation", "demo_vor", "demo_nach"):
            return
        elif taste == pygame.K_d:
            self._demo_starten()
        elif taste == pygame.K_r:
            self._zustand_neu()
        elif taste == pygame.K_h:
            self.hinweis = not self.hinweis
            self._hinweis_aktualisieren()
        elif taste == pygame.K_n:
            self._naechste()
        elif taste in (pygame.K_PAGEUP, pygame.K_PAGEDOWN):
            self._aufgabe_scrollen(-1 if taste == pygame.K_PAGEUP else 1)
        elif pygame.K_1 <= taste <= pygame.K_3:
            self._powerup_waehlen(AK_POWERUPS[taste-pygame.K_1])
        elif taste in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
            self.tastatur = True
            dz, ds = {pygame.K_LEFT:(0,-1), pygame.K_RIGHT:(0,1), pygame.K_UP:(-1,0), pygame.K_DOWN:(1,0)}[taste]
            z, s = self.cursor
            self.cursor = (max(0,min(7,z+dz)), max(0,min(7,s+ds)))
        elif taste in (pygame.K_RETURN, pygame.K_SPACE):
            self.tastatur = True
            self._feld_waehlen(self.cursor)

    def _fortschritt_zeichnen(self, rect, lektionen):
        d, b = self.darstellung, self.zeichenflaeche
        geschafft = sum(l.id in self._abgeschlossen for l in lektionen)
        d.glas(b, rect, GOLD)
        _fit(d, self._text("fortschritt", anzahl=geschafft, gesamt=len(lektionen)),
             b, (rect.centerx, rect.y+17), 16, GOLD, rect.w-22, True)
        d.fortschrittsbalken(b, pygame.Rect(rect.x+13,rect.bottom-17,rect.w-26,8),
                              geschafft/max(1,len(lektionen)), CYAN)

    def _kopf(self):
        d, b = self.darstellung, self.zeichenflaeche
        if self.einstieg_stufe:
            de = self.app.sprache.sprache == "de"
            _fit(d,"Erste Schritte" if de else "First steps",b,(24,23),26,GOLD,224)
            _fit(d,f"Übung {self.einstieg_stufe}/3" if de else f"Exercise {self.einstieg_stufe}/3",b,(24,62),17,CYAN,222)
            _fit(d,self._text("hinweis_tasten"),b,(264,81),15,WEISS,508)
            r=pygame.Rect(885,20,367,66)
            d.glas(b,r,GOLD)
            _fit(d,"Dein Einführungskurs" if de else "Your introductory course",b,(r.centerx,r.y+17),17,GOLD,r.w-22,True)
            d.fortschrittsbalken(b,pygame.Rect(r.x+13,r.bottom-17,r.w-26,8),(self.einstieg_stufe-1+(self.phase=="erfolg"))/3,CYAN)
            return
        if self.ansicht == "auswahl":
            d.text(b,self._text("titel"),(24,16),35,GOLD)
            _fit(d,self._text("untertitel"),b,(25,64),18,WEISS,760)
        else:
            _fit(d,self._text("titel"),b,(24,23),26,GOLD,224)
            _fit(d,self._text("gruppe."+self.gruppe),b,(24,62),17,CYAN,222)
            _fit(d,self._text("hinweis_tasten"),b,(264,81),15,WEISS,508)
        self._fortschritt_zeichnen(pygame.Rect(885,20,367,66),self.lektion_liste)

    def _karten_symbol(self, lektion, rect, farbe):
        d, b = self.darstellung, self.zeichenflaeche
        k = getattr(lektion,"kraft", None)
        aktion = lektion.aktion
        if lektion.gruppe == "boss":
            d.ausschnitt(b,"boss_0.jpg",rect)
        elif lektion.gruppe == "powerups":
            name = aktion[0] if isinstance(aktion, tuple) else aktion
            d.powerup_symbol(b,rect,name if name in AK_POWERUPS else "hammer")
        else:
            typ = GRUPPEN_FIGUREN[AKADEMIE_GRUPPEN.index(lektion.gruppe)]
            kraefte=tuple(k for k in getattr(lektion,"kraefte",()) if k in SPEZIALFAEHIGKEITEN)
            if lektion.gruppe=="teams" and lektion.team:
                from spiel.spielmodi import TEAMS
                paar=next((paar for paar, name in TEAMS.items() if name==lektion.team),None)
            else:
                paar=None
            if paar:
                d.ausschnitt(b,f"aktion_{paar[0]}.jpg",pygame.Rect(rect.x,rect.y,rect.w//2,rect.h))
                d.ausschnitt(b,f"aktion_{paar[1]}.jpg",pygame.Rect(rect.centerx,rect.y,rect.w//2,rect.h))
                d.stern(b,(rect.centerx,rect.bottom-14),12,True)
            else:
                d.portraet(b,rect,typ,self.zeit,
                            spezial=k if len(kraefte)<2 and isinstance(k,str) and k in SPEZIALFAEHIGKEITEN else None,
                            reduziert=self.reduziert)
                if len(kraefte)>=2:
                    d.spezialsymbol(b,(rect.x+20,rect.bottom-20),17,kraefte[0])
                    d.spezialsymbol(b,(rect.right-20,rect.bottom-20),17,kraefte[1])
        pygame.draw.rect(b,farbe,rect,2,border_radius=8)

    def _auswahl_zeichnen(self):
        d, b = self.darstellung, self.zeichenflaeche
        d.glas(b,pygame.Rect(14,101,272,515),CYAN)
        for gruppe, rect, farbe, figur in zip(AKADEMIE_GRUPPEN, AK_GRUPPEN_RECHTECKE, GRUPPEN_FARBEN, GRUPPEN_FIGUREN):
            aktiv = gruppe == self.gruppe
            d.glas(b,rect,GOLD if aktiv else farbe)
            d.portraet(b,pygame.Rect(rect.x+7,rect.y+7,43,43),figur,self.zeit,reduziert=self.reduziert)
            _fit(d,self._text("gruppe."+gruppe),b,(rect.x+59,rect.y+8),18,WEISS,rect.w-66)
            lektionen = tuple(l for l in self.lektion_liste if l.gruppe==gruppe)
            geschafft = sum(l.id in self._abgeschlossen for l in lektionen)
            d.text(b,f"{geschafft}/{len(lektionen)}",(rect.x+60,rect.y+33),14,farbe)
            d.fortschrittsbalken(b,pygame.Rect(rect.x+106,rect.y+40,rect.w-116,5),
                                  geschafft/max(1,len(lektionen)),farbe)
            if aktiv or self._hover(rect):
                pygame.draw.rect(b,GOLD if aktiv else CYAN,rect,2,border_radius=14)
        _fit(d,self._text("gruppe."+self.gruppe),b,(302,105),27,GOLD,688)
        d.glas(b,pygame.Rect(1004,101,247,43),CYAN)
        geschafft=sum(l.id in self._abgeschlossen for l in self.gruppenlektionen)
        _fit(d,self._text("fortschritt",anzahl=geschafft,gesamt=len(self.gruppenlektionen)),
            b,(1127,122),14,WEISS,228,True)
        farbe = GRUPPEN_FARBEN[AKADEMIE_GRUPPEN.index(self.gruppe)]
        for i, (lektion, rect) in enumerate(zip(self.sichtbare_lektionen,AK_KARTEN)):
            fertig=lektion.id in self._abgeschlossen
            fokus=self.lektion_fokus==self.seite*len(AK_KARTEN)+i
            rand=GOLD if fokus or fertig else farbe
            d.glas(b,rect,rand)
            self._karten_symbol(lektion,pygame.Rect(rect.x+12,rect.y+13,102,102),farbe)
            _kurztext(d,b,self._lektion_titel(lektion),pygame.Rect(rect.x+124,rect.y+12,rect.w-140,51),19,GOLD,2)
            _kurztext(d,b,self._lektion_aufgabe(lektion),pygame.Rect(rect.x+124,rect.y+64,rect.w-140,40),15,WEISS,2)
            d.text(b,self._text("abgeschlossen" if fertig else
                                "start_zwei" if lektion.anzahl_schritte > 1 else "start"),
                   (rect.x+124,rect.bottom-27),14,
                   (128,245,188) if fertig else CYAN)
            if fertig:
                d.stern(b,(rect.right-23,rect.bottom-20),11,True)
            if fokus or self._hover(rect):
                pygame.draw.rect(b,rand,rect,2,border_radius=16)
        d.taste(b,AK_ZURUECK,self._text("verlassen"),self._hover(AK_ZURUECK),groesse=18)
        _fit(d,self._text("auswahl_tasten"),b,(259,657),15,WEISS,511)
        d.taste(b,AK_SEITE_ZURUECK,"‹",self._hover(AK_SEITE_ZURUECK),self.seite<=0,groesse=27)
        d.taste(b,AK_SEITE_WEITER,"›",self._hover(AK_SEITE_WEITER),self.seite+1>=self.seitenzahl,groesse=27)
        d.glas(b,pygame.Rect(880,644,276,48),CYAN)
        _fit(d,self._text("seite",seite=self.seite+1,gesamt=self.seitenzahl),b,(1018,668),17,WEISS,255,True)

    def _status_zeichnen(self):
        d,b=self.darstellung,self.zeichenflaeche
        farbe=(128,245,188) if self.phase=="erfolg" else (255,145,164) if self.phase=="fehlversuch" else GOLD
        rect=pygame.Rect(799,376,453,105)
        d.glas(b,rect,farbe)
        titel=self._text(self.status)
        if self.phase == "erfolg":
            if self.einstieg_stufe:
                text = ("Gut gemacht! Die Übung ist bestanden. Wähle Weiter, um die nächste Kraft zu lernen." if self.app.sprache.sprache=="de" else "Well done! Exercise complete. Choose Continue to learn the next power.")
            else:
                text=self._text("speicherfehler" if self.speicherfehler else "erfolg_text")
        elif self.phase == "fehlversuch":
            text=self._text("fehlversuch_text")
        elif self.phase == "bereit":
            text=self._text("schritt_weiter_text" if self.status == "schritt_weiter" else
                            "anleitung_hammer" if self.hammer_modus else
                            "anleitung_power" if self.gruppe=="powerups" else "anleitung")
        else:
            # Die Demo- und Animationsmeldungen können mehrzeilig sein.
            text=titel
            titel=self._text("demo") if self.demonstration else self._text("aufgabe")
        _fit(d,titel,b,(rect.x+12,rect.y+9),19,farbe,rect.w-24)
        _kurztext(d,b,text,pygame.Rect(rect.x+12,rect.y+37,rect.w-24,64),15,WEISS,3)

    def _kursdaten_zeichnen(self):
        d,b=self.darstellung,self.zeichenflaeche
        s=self.zustand
        rect=pygame.Rect(24,108,211,512)
        d.glas(b,rect,CYAN)
        figur=GRUPPEN_FIGUREN[AKADEMIE_GRUPPEN.index(self.gruppe)]
        bild=pygame.Rect(42,126,175,175)
        if s.hueter_max:
            hp_sichtbar=min(s.hueter_max,s.hueter_lp+sum(a.hueter_schaden for a in self.animationsschritte))
            gewandelt=0<hp_sichtbar*2<=s.hueter_max
            d.ausschnitt(b,f"boss_wandel_{s.hueter_index}.jpg" if gewandelt else f"boss_{s.hueter_index}.jpg",bild)
        else:
            d.ausschnitt(b,f"aktion_{figur}.jpg",bild)
        pygame.draw.rect(b,GOLD,bild,2,border_radius=8)
        _fit(d,self._text("gruppe."+self.gruppe),b,(130,320),17,GOLD,188,True)
        if s.hueter_max:
            lp=min(s.hueter_max,s.hueter_lp+sum(a.hueter_schaden for a in self.animationsschritte))
            bindung=min(s.bindung_max,s.bindung_lp+sum(a.boss_schaden for a in self.animationsschritte))
            _fit(d,self.uebersetzung("boss.lp"),b,(39,345),14,WEISS,177)
            d.fortschrittsbalken(b,pygame.Rect(39,371,180,10),lp/max(1,s.hueter_max),(255,109,145))
            d.text(b,f"{lp}/{s.hueter_max}",(130,386),14,WEISS,True)
            _fit(d,self.uebersetzung("boss.bindung"),b,(39,403),14,WEISS,177)
            d.fortschrittsbalken(b,pygame.Rect(39,428,180,10),bindung/max(1,s.bindung_max),CYAN)
            d.text(b,f"{bindung}/{s.bindung_max}",(130,443),14,WEISS,True)
            _fit(d,self.uebersetzung("boss.naechster",zahl=s.hueter_angriff_zaehler),
                b,(130,469),15,GOLD,188,True)
            _fit(d,self.uebersetzung("boss.schild" if s.hueter_schild else "boss.offen"),
                b,(130,493),14,(255,145,164) if s.hueter_schild else CYAN,190,True)
            d.portraet(b,pygame.Rect(39,519,36,36),s.hueter_typ,self.zeit,reduziert=self.reduziert)
            _fit(d,self.uebersetzung("boss.schwaeche"),b,(82,525),13,WEISS,140)
            _fit(d,self.uebersetzung("figur."+str(s.hueter_typ)),b,(82,541),13,GOLD,140)
            _fit(d,self.uebersetzung("spiel.zuege",zuege=s.zuege),b,(130,585),16,WEISS,184,True)
        else:
            _fit(d,self.uebersetzung("spiel.zuege",zuege=s.zuege),b,(130,365),20,WEISS,184,True)
            _fit(d,self.uebersetzung("spiel.punkte"),b,(130,406),15,CYAN,184,True)
            punkte=max(0,s.punkte-sum(a.punkte for a in self.animationsschritte))
            d.text(b,str(punkte),(130,437),30,GOLD,True)
            _fit(d,self._text("kraefte"),b,(130,483),15,CYAN,184,True)
            d.text(b,str(s.kraefte_aktiviert),(130,513),26,WEISS,True)
            gesamt = self.lektion.anzahl_schritte
            geschafft = self._sichtbare_schritte
            d.fortschrittsbalken(b,pygame.Rect(40,569,180,7),geschafft/gesamt,GOLD)
            text = self._text("schritt_status", anzahl=geschafft, gesamt=gesamt) if gesamt > 1 else self._text("abgeschlossen" if self.phase=="erfolg" else "offen")
            _fit(d,text,b,(130,591),13,WEISS,184,True)

    def _hinweis_zeichnen(self):
        if not self.lektion or not (self.hinweis or self.demonstration) or self.phase not in ("bereit","demo_vor"):
            return
        b=self.zeichenflaeche
        aktion=self._aktueller_lernzug()
        if self._tausch_aktion(aktion):
            a,c=aktion
            # Zwei deutlich sichtbare goldene Ecken und ein gerichteter Pfeil.
            for z,s in (a,c):
                r=pygame.Rect(AK_BRETT.x+s*AK_KACHEL+3,AK_BRETT.y+z*AK_KACHEL+3,AK_KACHEL-6,AK_KACHEL-6)
                pygame.draw.rect(b,GOLD,r,3,border_radius=10)
            x1=AK_BRETT.x+int((a[1]+.5)*AK_KACHEL)
            y1=AK_BRETT.y+int((a[0]+.5)*AK_KACHEL)
            x2=AK_BRETT.x+int((c[1]+.5)*AK_KACHEL)
            y2=AK_BRETT.y+int((c[0]+.5)*AK_KACHEL)
            px,py=(x1+x2)//2,(y1+y2)//2
            schritt=(c[1]-a[1],c[0]-a[0])
            rx,ry=schritt
            pygame.draw.circle(b,(9,24,49),(px,py),15)
            pygame.draw.polygon(b,GOLD,[(px+9*rx,py+9*ry),
                (px-5*rx+8*ry,py-5*ry-8*rx),(px-5*rx-8*ry,py-5*ry+8*rx)])
        elif isinstance(aktion,tuple) and len(aktion)==2 and aktion[0]=="hammer":
            z,s=aktion[1]
            r=pygame.Rect(AK_BRETT.x+s*AK_KACHEL+3,AK_BRETT.y+z*AK_KACHEL+3,AK_KACHEL-6,AK_KACHEL-6)
            pygame.draw.rect(b,GOLD,r,3,border_radius=10)

    def _lektion_zeichnen(self):
        d,b=self.darstellung,self.zeichenflaeche
        self._kursdaten_zeichnen()
        self._zeichne_brett()
        self._hinweis_zeichnen()
        if self.tastatur and self.phase=="bereit":
            z,s=self.cursor
            pygame.draw.rect(b,WEISS,pygame.Rect(AK_BRETT.x+s*AK_KACHEL+1,AK_BRETT.y+z*AK_KACHEL+1,AK_KACHEL-2,AK_KACHEL-2),2,border_radius=8)
        farbe=GRUPPEN_FARBEN[AKADEMIE_GRUPPEN.index(self.gruppe)]
        d.glas(b,pygame.Rect(788,108,469,512),farbe)
        _kurztext(d,b,self._lektion_titel(self.lektion),pygame.Rect(805,129,433,61),25,GOLD,2)
        gesamt = self.lektion.anzahl_schritte
        if gesamt > 1 and self._sichtbare_schritte == gesamt:
            label = self._text("schritte_fertig")
        elif gesamt > 1:
            nummer = min(gesamt, self._sichtbare_schritte + 1)
            label = self._text("schritt", zahl=nummer, gesamt=gesamt,
                               name=self._text("schritt.erzeugen" if nummer == 1 else "schritt.aktivieren"))
        else:
            label = self._text("aufgabe")
        _fit(d,label,b,(805,201),14,CYAN,423)
        zeilen=_zeilen(d,self._schritt_aufgabe(),423,20)
        self.aufgaben_scroll=max(0,min(self.aufgaben_scroll,max(0,len(zeilen)-5)))
        for i,zeile in enumerate(zeilen[self.aufgaben_scroll:self.aufgaben_scroll+5]):
            d.text(b,zeile,(805,223+i*24),20,WEISS)
        if len(zeilen)>5:
            d.taste(b,AK_TEXT_OBEN,"↑",self._hover(AK_TEXT_OBEN),self.aufgaben_scroll<=0,groesse=15)
            d.taste(b,AK_TEXT_UNTEN,"↓",self._hover(AK_TEXT_UNTEN),
                    self.aufgaben_scroll+5>=len(zeilen),groesse=15)
        self._status_zeichnen()
        gesperrt=self.phase in ("animation","demo_vor","demo_nach")
        if self.gruppe=="powerups":
            d.text(b,self._text("inventar"),(805,483),12,CYAN)
            aktion=self._aktueller_lernzug()
            ziel=aktion[0] if isinstance(aktion,tuple) and not self._tausch_aktion(aktion) else aktion
            for i,(name,rect) in enumerate(zip(AK_POWERUPS,AK_POWERUP_RECHTECKE)):
                markiert = (self.hinweis or self.demonstration) and name==ziel
                aktiv = self.hammer_modus and name=="hammer"
                rand=GOLD if markiert or aktiv else CYAN
                d.glas(b,rect,rand)
                d.powerup_symbol(b,pygame.Rect(rect.centerx-20,rect.y+5,40,40),name)
                _fit(d,self.uebersetzung("powerup.kurz."+name),b,(rect.centerx,rect.y+59),15,WEISS,rect.w-10,True)
                d.text(b,str(i+1),(rect.right-13,rect.y+13),12,rand,True)
                if self.phase=="bereit" and (aktiv or self._hover(rect)):
                    pygame.draw.rect(b,rand,rect,2,border_radius=12)
        else:
            hinweistext = self._text("weiter_hilfe" if self.phase=="erfolg" else
                                   "anleitung_auswahl" if self.hinweis or self.demonstration else "ohne_hinweis")
            if self.einstieg_stufe and self.phase=="erfolg":
                hinweistext = ("Weiter zur nächsten Übung." if self.app.sprache.sprache=="de" else "Continue to the next exercise.")
            if gesamt > 1:
                # Schrittanzeige: abgeschlossen (grün), aktiv (gold), offen
                # (cyan). Beide Übungen finden auf demselben Brett statt.
                for i, schluessel in enumerate(("schritt.erzeugen", "schritt.aktivieren")):
                    r = pygame.Rect(805+i*222, 494, 210, 40)
                    fertig = i < self._sichtbare_schritte
                    aktiv = i == self._sichtbare_schritte
                    rand = (128,245,188) if fertig else GOLD if aktiv else CYAN
                    d.glas(b,r,rand)
                    _fit(d,f"{i+1}. {self._text(schluessel)}",b,(r.centerx,r.centery),17,
                         rand if fertig or aktiv else WEISS,r.w-16,True)
                _kurztext(d,b,hinweistext,pygame.Rect(805,547,430,48),16,CYAN,2)
            else:
                _kurztext(d,b,hinweistext,pygame.Rect(805,504,430,54),17,CYAN,2)
        _fit(d,self._text("sicher"),b,(1022,605),12,WEISS,438,True)
        de = self.app.sprache.sprache == "de"
        d.taste(b,AK_ZURUECK,("Hauptmenü (Esc)" if de else "Main menu (Esc)") if self.einstieg_stufe else self._text("zurueck"),self._hover(AK_ZURUECK),groesse=18)
        d.taste(b,AK_DEMO,self._text("demo"),self._hover(AK_DEMO),gesperrt,groesse=16)
        d.taste(b,AK_NEU,self._text("neu"),self._hover(AK_NEU),gesperrt,groesse=16)
        d.taste(b,AK_TIPP,self._text("tipp_an" if self.hinweis else "tipp_aus"),
                self._hover(AK_TIPP),gesperrt,groesse=16)
        d.taste(b,AK_NAECHSTE,("Weiter (N)" if de else "Continue (N)") if self.einstieg_stufe else self._text("naechste"),self._hover(AK_NAECHSTE),self.phase!="erfolg",groesse=16)
        d.taste(b,AK_VERLASSEN,("Sprache · EN (Tab)" if de else "Language · DE (Tab)") if self.einstieg_stufe else self._text("verlassen"),self._hover(AK_VERLASSEN),groesse=16)
        self._zeichne_spieloverlays()
        if (self.boss_info_zeit>0 and self.zustand.hueter_max and not self.cutin_zeit
                and not self.wandel_zeit and self.phase=="animation"):
            from spiel.bossarena import _angriffsbild, KAMPFFARBEN
            _angriffsbild(self,self.zustand.hueter_index,KAMPFFARBEN[self.zustand.hueter_index])

    def zeichnen(self):
        d,b=self.darstellung,self.zeichenflaeche
        d.hintergrund(b,self.zeit,self.reduziert,"himmel")
        schleier=pygame.Surface((BREITE,HOEHE),pygame.SRCALPHA)
        schleier.fill((7,13,39,130))
        b.blit(schleier,(0,0))
        self._kopf()
        if self.ansicht=="auswahl" or self.zustand is None:
            self._auswahl_zeichnen()
        else:
            self._lektion_zeichnen()
