"""Kleine, wiederholbare Alltagsszenen zwischen den Gefährten in Astral Haven.

Die Ereignisse sind ausschließlich Session-Zustand. Weder das Anschauen noch
Lesen eines Gesprächs beeinflusst Bindung, Erfahrung, Story oder Spielstand.
Die Bildbühne liest Aktivität und Ortszeit, ohne den Zeitgeber zu verändern.
"""
from dataclasses import dataclass
import math

import pygame

from spiel.bindungen import begegnung_level
from spiel.darstellung import FARBEN_FIGUREN, GOLD, WEISS

AKTIV_DAUER = 22.
RUHE_DAUER = 6.
# Zwischen der Ressourcenleiste (bis y=84) und den obersten Gebäude-
# Klickflächen (ab y=108). Die Klickfläche entspricht exakt der Zeichnung.
EREIGNIS_TASTE = pygame.Rect(438, 87, 404, 21)
EREIGNIS_FENSTER = pygame.Rect(239, 157, 802, 406)
EREIGNIS_SCHLIESSEN = pygame.Rect(993, 169, 34, 30)
EREIGNIS_ZURUECK = pygame.Rect(261, 500, 143, 42)
EREIGNIS_WEITER = pygame.Rect(840, 500, 178, 42)
EREIGNIS_TEXT = pygame.Rect(624, 253, 377, 205)

Text = tuple[str, str]  # Deutsch, Englisch


@dataclass(frozen=True)
class EreignisZeile:
    typ: int
    text: Text


@dataclass(frozen=True)
class Stadtereignis:
    teilnehmer: tuple[int, int]
    titel: Text
    zeilen: tuple[EreignisZeile, ...]


# Die Indizes sind zugleich der Vertrag mit der Bildbühne: 0 Wasser/Kristall,
# 1 Pflanzen, 2 Duell, 3 Sternlaternen. Die Dialoge verraten keine Storydetails.
EREIGNISSE = (
    Stadtereignis((0, 1), ("Kristall und Gezeiten", "Crystal and tides"), (
        EreignisZeile(0, ("Yuki, wenn ich das Wasser hier in der Luft halte, könntest du ihm eine Form geben, ohne es gefrieren zu lassen?",
                         "Yuki, if I hold the water in the air here, could you shape it without letting it freeze?")),
        EreignisZeile(1, ("Unter normalen Umständen würde ich drei Versuche einplanen. Aber mit dir bin ich bereit, es mit einem zu versuchen.",
                         "Normally I'd allow for three attempts. But with you, I'm willing to try just one.")),
        EreignisZeile(0, ("Eine kleine Kristallblume! Siehst du, wie das ganze Licht darin tanzt? Ich wünschte, wir könnten sie behalten.",
                         "A little crystal flower! See how the light dances inside it? I wish we could keep it.")),
        EreignisZeile(1, ("Wir können uns merken, wie wir sie gemacht haben. Komm, noch eine. Diesmal nur für uns beide.",
                         "We can remember how we made it. Come on, one more. This time just for the two of us.")),
    )),
    Stadtereignis((2, 5), ("Ein Garten für Haven", "A garden for Haven"), (
        EreignisZeile(2, ("Kai, schau! Wenn jede Besucherin und jeder Besucher eine Blume pflanzt, wird hier bald ein ganzer Regenbogen wachsen!",
                         "Kai, look! If every visitor plants a flower, soon we'll have a whole rainbow growing here!")),
        EreignisZeile(5, ("Ein guter Gedanke. Aber lassen wir zwischen den Setzlingen eine Handbreit Platz. Auch Wurzeln brauchen Luft.",
                         "A lovely thought. But leave a hand's breadth between the seedlings. Roots need room to breathe, too.")),
        EreignisZeile(2, ("Oh! Dann pflanze ich die kleine hier neben deine. Vielleicht werden unsere Blumen beste Freundinnen.",
                         "Oh! Then I'll plant this little one next to yours. Maybe our flowers will become best friends.")),
        EreignisZeile(5, ("Gut möglich. Ich baue morgen eine Bank daneben. Dann können wir gemeinsam zusehen, wie sie wachsen.",
                         "They just might. I'll build a bench beside them tomorrow. Then we can watch them grow together.")),
    )),
    Stadtereignis((4, 6), ("Freundschaftliches Duell", "Friendly sparring"), (
        EreignisZeile(6, ("Ren! Eine Runde noch. Mein Phönix und ich haben einen neuen Trick gelernt. Du wirst Augen machen!",
                         "Ren! One more round. My phoenix and I learned a new trick. Just wait till you see it!")),
        EreignisZeile(4, ("Einverstanden. Keine Magie über den Übungsplatz hinaus, keine verbrannten Dächer. Und achte diesmal auf deine Deckung.",
                         "Agreed. No magic beyond the practice ground, no burned rooftops. And watch your guard this time.")),
        EreignisZeile(6, ("Aha, da war die Lücke! Na los, gib zu, dass du den letzten Funken fast nicht abgewehrt hättest.",
                         "Aha, there was the opening! Come on, admit you almost missed that last spark.")),
        EreignisZeile(4, ("Fast. Deine Fußarbeit ist besser als letzte Woche. Jetzt eine Pause. Der Verlierer holt Wasser – und ich schulde dir eines.",
                         "Almost. Your footwork is better than last week. Now a break. The loser fetches water – and I owe you one.")),
    )),
    Stadtereignis((3, 2), ("Sternlaternenfest", "Starlight lantern festival"), (
        EreignisZeile(3, ("Hana, hast du eine übrig? Ich möchte sehen, wie eine Laterne von hier aus in den Himmel steigt.",
                         "Hana, have you got a spare one? I'd like to see a lantern rise into the sky from here.")),
        EreignisZeile(2, ("Natürlich! Ich habe sogar eine mit kleinen Blüten bemalt. Schreib einen Wunsch darauf, bevor wir sie loslassen.",
                         "Of course! I even painted little flowers on one. Write a wish on it before we let it go.")),
        EreignisZeile(3, ("Mein Wunsch? Dass niemand, der nach den Sternen sucht, vergisst, wie schön die Lichter hier unten sind.",
                         "My wish? That no one looking for the stars forgets how lovely the lights down here are.")),
        EreignisZeile(2, ("Dann lass uns morgen wieder welche basteln. Ich glaube, für einen so schönen Wunsch reicht eine Laterne gar nicht!",
                         "Then let's make more tomorrow. I don't think one lantern is enough for such a beautiful wish!")),
    )),
)


class HavenEreignisse:
    """Hält die örtliche Eventzeit unabhängig von Animationen und Spielzeit.

    Neue Besuche setzen die Rotation nicht zurück. Nur ein Profilwechsel
    startet wieder mit einer ruhigen Orientierungsphase. Alle Zugriffe des
    Renderers sind rein lesend; Eingaben bleiben an das sichtbare HUD gebunden.
    """
    def __init__(self, a):
        self.a = a
        self.reset()

    def reset(self):
        self._aktiv = None
        self._phase = 0.
        self._naechster = 0
        self._dialog_zeile = None

    @property
    def aktiv(self):
        return self._aktiv

    @property
    def zeit(self):
        return self._phase if self.aktiv is not None else 0.

    @property
    def teilnehmer(self):
        return EREIGNISSE[self.aktiv].teilnehmer if self.aktiv is not None else ()

    @property
    def modal(self):
        return self._dialog_zeile is not None

    @property
    def dialog_zeile(self):
        """Sichtbare, rein lokale Dialogseite (None außerhalb des Fensters)."""
        return self._dialog_zeile

    def verfuegbar(self):
        level = self.a.speicherung.daten.get("freigeschaltet", 1)
        return tuple(i for i, eintrag in enumerate(EREIGNISSE)
                     if all(begegnung_level(typ, 0) <= level for typ in eintrag.teilnehmer))

    def _andere_modal(self):
        """In vorhandenen Dialogen und Kamerafahrten keine zweite Interaktion."""
        a = self.a
        return (getattr(a, "abbruch_bestaetigen", False)
                or getattr(a, "kauf_auswahl", None) is not None
                or getattr(a, "_haven_fahrt", None) is not None
                or getattr(getattr(a, "haven_interaktion", None), "modal", False)
                or getattr(getattr(a, "haven_begegnungen", None), "modal", False)
                or getattr(getattr(a, "haven_entwicklung", None), "modal", False))

    def _menue_frei(self):
        return self.a.screen == "menue" and not self._andere_modal()

    def _waehlen(self, verfuegbar):
        for versatz in range(len(EREIGNISSE)):
            index = (self._naechster + versatz) % len(EREIGNISSE)
            if index in verfuegbar:
                self._naechster = (index + 1) % len(EREIGNISSE)
                return index
        return None

    def update(self, delta):
        # Kein Fortschreiten während einer Partie, eines anderen Menüs oder
        # eines offenen Dialogs. Bei reduzierter Bewegung bleibt nach der
        # ersten Orientierungsphase eine einzige statische Szene sichtbar.
        if (self.a.screen not in ("menue", "rundgang") or self.modal
                or self._andere_modal() or not math.isfinite(delta)
                or delta <= 0):
            return
        verfuegbar = self.verfuegbar()
        if self.aktiv is not None and self.aktiv not in verfuegbar:
            self._aktiv = None
            self._phase = 0.
        if not verfuegbar:
            self._phase = 0.
            return
        if self.a.reduziert:
            if self.aktiv is None:
                self._phase = min(RUHE_DAUER, self._phase + delta)
                if self._phase >= RUHE_DAUER:
                    self._aktiv = self._waehlen(verfuegbar)
                    self._phase = 0.
            return
        # Auch eine ungewöhnlich große Zeitscheibe (z. B. ein pausierter
        # Debugger) benötigt keine Schleife pro verpasster Szene. Ein voller
        # Durchlauf aller erlaubten Szenen ändert die Rotationsposition nicht.
        runde = len(verfuegbar) * (RUHE_DAUER + AKTIV_DAUER)
        if delta > runde:
            delta = runde + delta % runde
        while delta > 0:
            dauer = AKTIV_DAUER if self.aktiv is not None else RUHE_DAUER
            rest = max(0., dauer - self._phase)
            if delta < rest:
                self._phase += delta
                return
            delta -= rest
            self._phase = 0.
            self._aktiv = self._waehlen(verfuegbar) if self.aktiv is None else None

    def lokal(self, deutsch, englisch):
        return deutsch if self.a.sprache.sprache == "de" else englisch

    def _oeffnen(self):
        if self.aktiv is not None and self._menue_frei():
            self._dialog_zeile = 0
            return True
        return False

    def _weiter(self):
        if self._dialog_zeile + 1 >= len(EREIGNISSE[self.aktiv].zeilen):
            self._dialog_zeile = None
        else:
            self._dialog_zeile += 1

    def _zurueck(self):
        self._dialog_zeile = max(0, self._dialog_zeile - 1)

    def taste(self, taste):
        if not self._menue_frei():
            return False
        if self.modal:
            if taste in (pygame.K_ESCAPE, pygame.K_j):
                self._dialog_zeile = None
            elif taste in (pygame.K_LEFT, pygame.K_BACKSPACE):
                self._zurueck()
            elif taste in (pygame.K_RIGHT, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self._weiter()
            # Auch nicht belegte Tasten dürfen keine darunterliegenden
            # Menübefehle starten, solange das Gespräch offen ist.
            return True
        if taste == pygame.K_j:
            self._oeffnen()
            return True
        return False

    def _gruppe_getroffen(self, maus):
        # Auch die sichtbaren Zweierposen sind direkt erreichbar. Die
        # Alpha-Maske lässt transparente Ränder und angrenzende Gebäude frei;
        # ohne Originalmedien funktioniert weiterhin das sichtbare Banner.
        if self.aktiv is None or getattr(self.a, "darstellung", None) is None:
            return False
        from spiel.haven_ereignis_bilder import ereignis_rechteck, ereignis_klick
        return (ereignis_rechteck(self.aktiv).collidepoint(maus)
                and ereignis_klick(self.a.darstellung, self.aktiv, self.zeit,
                                   maus, not self.a.reduziert))

    def klick(self, maus):
        if not self._menue_frei():
            return False
        if self.modal:
            if EREIGNIS_SCHLIESSEN.collidepoint(maus):
                self._dialog_zeile = None
            elif EREIGNIS_ZURUECK.collidepoint(maus):
                self._zurueck()
            elif EREIGNIS_WEITER.collidepoint(maus):
                self._weiter()
            return True
        if self.aktiv is not None and (EREIGNIS_TASTE.collidepoint(maus) or self._gruppe_getroffen(maus)):
            return self._oeffnen()
        return False

    def zeichnen(self):
        """Zeichnet nur den sichtbaren Ereignisknopf und das optionale Fenster."""
        if not self._menue_frei() or self.aktiv is None:
            return
        from spiel.havenoberflaeche import _panel, _fit
        a = self.a
        d, b = a.darstellung, a.zeichenflaeche
        eintrag = EREIGNISSE[self.aktiv]
        farbe = FARBEN_FIGUREN[eintrag.teilnehmer[0]]
        r = EREIGNIS_TASTE
        _panel(b, r, farbe, self.modal or a._hover(r) or self._gruppe_getroffen(a.maus), True)
        # Ein kleines Sternsymbol und die Tastenkürzel machen das Angebot
        # erkennbar, auch wenn mitten auf der Insel gerade viel passiert.
        d.stern(b, (r.x+15, r.centery), 7, True)
        titel = self.lokal(*eintrag.titel)
        label = self.lokal("Stadtereignis", "City event") + ": " + titel + "  (J)"
        _fit(d, b, label, (r.centerx+8, r.centery), 14, WEISS, r.w-40, True)
        if not self.modal:
            return

        fenster = EREIGNIS_FENSTER
        # Das Fenster ist opak unterlegt: selbst helle Sonnenflecken und
        # Partikel der Tagesbühne beeinträchtigen den Dialogkontrast nicht.
        pygame.draw.rect(b, (7, 23, 50), fenster, border_radius=12)
        _panel(b, fenster, GOLD, True)
        _fit(d, b, titel, (261, 173), 25, GOLD, 674)
        seite = self._dialog_zeile
        zeile = eintrag.zeilen[seite]
        d.text(b, self.lokal("Gespräch", "Conversation") + f"  {seite+1}/{len(eintrag.zeilen)}",
               (262, 207), 14, WEISS)
        d.taste(b, EREIGNIS_SCHLIESSEN, "×", a._hover(EREIGNIS_SCHLIESSEN), groesse=19)

        for i, typ in enumerate(eintrag.teilnehmer):
            rahmen = pygame.Rect(261+i*174, 245, 158, 158)
            spricht = typ == zeile.typ
            akzent = FARBEN_FIGUREN[typ] if spricht else (89, 134, 174)
            _panel(b, rahmen.inflate(10, 10), akzent, spricht)
            # Beide Köpfe bleiben sichtbar. Die aktiven Sprecher erhalten
            # ihren individuellen Farbton auch für Spieler mit deaktivierten
            # Bewegungen; der inaktive Rahmen bleibt deutlich zurückhaltend.
            d.portraet(b, rahmen, typ, a.zeit, reduziert=a.reduziert, standardkleidung=True)
            pygame.draw.rect(b, akzent, rahmen, 4 if spricht else 2, border_radius=4)
            _fit(d, b, a.uebersetzung("figur."+str(typ)), (rahmen.centerx, 422), 19,
                 FARBEN_FIGUREN[typ] if spricht else WEISS, rahmen.w, True)
            if spricht:
                d.text(b, self.lokal("Spricht", "Speaking"), (rahmen.centerx, 449), 14, GOLD, True)

        textfeld = EREIGNIS_TEXT
        _panel(b, textfeld.inflate(16, 16), FARBEN_FIGUREN[zeile.typ])
        d.text(b, a.uebersetzung("figur."+str(zeile.typ)), (textfeld.x+4, textfeld.y+3), 20,
               FARBEN_FIGUREN[zeile.typ])
        d.text_umgebrochen(b, self.lokal(*zeile.text), (textfeld.x+4, textfeld.y+43), textfeld.w-8, 21, WEISS)
        if seite:
            d.taste(b, EREIGNIS_ZURUECK, self.lokal("Zurück", "Previous"), a._hover(EREIGNIS_ZURUECK), groesse=17)
        if seite == len(eintrag.zeilen)-1:
            label = self.lokal("Beenden", "Finish")
        else:
            label = self.lokal("Weiter", "Next")
        d.taste(b, EREIGNIS_WEITER, label, a._hover(EREIGNIS_WEITER), groesse=18)
        d.text(b, self.lokal("← / →   ·   Esc: Schließen", "← / →   ·   Esc: Close"),
               (640, EREIGNIS_WEITER.centery), 15, WEISS, True)
