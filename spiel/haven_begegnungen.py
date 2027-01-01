"""Seltene, freiwillige persönliche Momente in Astral Haven.

Dieses zusätzliche Stadtgespräch ist von den drei bestehenden, dauerhaften
Bindungsbegegnungen getrennt. Es verändert keine Fortschrittsfelder, gibt
keine Belohnungen und verlangt weder tägliches Einloggen noch Zufallsgrind.
Die Zeit läuft ausschließlich im frei bedienbaren Hauptmenü weiter.
"""
from dataclasses import dataclass
import math
import random

import pygame

from spiel.bindungen import begegnung_level
from spiel.darstellung import FARBEN_FIGUREN, GOLD, WEISS
from spiel.haven_gruesse import begruessung_stufe
from spiel.havenatmosphaere import havenatmosphaere

PERSOENLICH_TASTE = pygame.Rect(850, 87, 236, 21)
PERSOENLICH_FENSTER = pygame.Rect(204, 139, 872, 442)
PERSOENLICH_SCHLIESSEN = pygame.Rect(1025, 151, 34, 30)
PERSOENLICH_ANTWORTEN = (pygame.Rect(510, 398, 535, 42), pygame.Rect(510, 448, 535, 42))
PERSOENLICH_FERTIG = pygame.Rect(871, 512, 174, 42)
ERSTE_WARTEZEIT = 20.
ANGEBOTSDAUER = 34.
RUHE_MIN = 58.
RUHE_MAX = 88.

Text = tuple[str, str]  # Deutsch, Englisch


@dataclass(frozen=True)
class PersoenlicherMoment:
    typ: int
    phasen: tuple[str, ...]
    bindung: int
    titel: Text
    ort: Text
    situation: Text
    dialog: Text
    antworten: tuple[Text, Text]
    reaktionen: tuple[Text, Text]
    ausdruck: str


MOMENTE = (
    PersoenlicherMoment(0, ("morgen", "abend"), 0,
        ("Wasser im ersten Licht", "The water catches the light"),
        ("Sternensteg", "Starlit pier"),
        ("Aoi sitzt am Steg. Kleine Lichtkreise wandern über die Wasseroberfläche.",
         "Aoi sits at the pier. Small rings of light drift across the water."),
        ("Ich kenne jeden Wasserweg hier. Aber ich vergesse oft, wie schön dieser eine ist. Bleibst du kurz?",
         "I know every waterway here, but I often forget how beautiful this one is. Will you stay a moment?"),
        (("Ja. Zeig mir deinen Lieblingsblick.", "Yes. Show me your favourite view."),
         ("Wir könnten einfach schweigen.", "We could just enjoy the silence.")),
        (("Dort, wo die Strömung um die Insel biegt. Ich mag es, dass alle Wege irgendwann zusammenlaufen. Danke fürs Mitsehen.",
          "Where the current curves around the island. I like how all paths meet eventually. Thank you for sharing the view."),
         ("Das ist eine gute Idee. Kein Auftrag, kein Ziel. Nur der Klang des Wassers.",
          "That's a good idea. No mission, no destination. Just the sound of the water.")), "sanft"),
    PersoenlicherMoment(1, ("abend", "nacht"), 1,
        ("Karte der stillen Sterne", "Map of the quiet stars"),
        ("Aussichtsterrasse", "Observatory terrace"),
        ("Yuki setzt ein kleines Kristallfernrohr auf das Geländer. Eine handgeschriebene Karte liegt daneben.",
         "Yuki rests a small crystal telescope on the railing. A handwritten map lies beside it."),
        ("Früher habe ich Sternkarten nur aus Büchern gekannt. Möchtest du versuchen, dieses Sternbild mit mir zu finden?",
         "I used to know star charts only from books. Would you like to try finding this constellation with me?"),
        (("Natürlich. Wo fangen wir an?", "Of course. Where do we start?"),
         ("Erzähl mir zuerst von der Karte.", "Tell me about the map first.")),
        (("Beginne mit dem hellsten Punkt. Nun die beiden links davon ... Sieh an. Gemeinsam fällt das leichter.",
          "Start with the brightest point. Now the two to its left... Look at that. It's easier together."),
         ("Ich habe sie selbst gezeichnet. Sie ist voller kleiner Fehler, aber genau das macht sie zu meiner. Schön, dass du fragst.",
          "I drew it myself. It's full of little mistakes, but that's what makes it mine. Thank you for asking.")), "entschlossen"),
    PersoenlicherMoment(2, ("morgen", "tag"), 0,
        ("Eine Blüte für Haven", "A blossom for Haven"),
        ("Blütenufer", "Blossom shore"),
        ("Hana hält zwei handgemachte Bänder an einen frischen Blütenzweig. Beide glitzern im Sonnenschein.",
         "Hana holds two handmade ribbons against a fresh flowering branch. Both glitter in the sunlight."),
        ("Ich möchte damit die Wege für die Kinder schmücken. Welches Band gefällt dir? Türkis oder Gold?",
         "I want to decorate the paths for the children. Which ribbon do you like? Turquoise or gold?"),
        (("Türkis! Das passt zum Wasser.", "Turquoise! It matches the water."),
         ("Gold! Wie die Sonne.", "Gold! Just like the sun.")),
        (("Jaaa! Dann sieht der Zweig aus, als würde er in einer kleinen Welle schwimmen. Das wird so hübsch!",
          "Yesss! The branch will look as if it's floating on a tiny wave. It'll be so pretty!"),
         ("Das funkelt bestimmt selbst im Schatten! Ich kann es kaum erwarten, die Kinder lächeln zu sehen.",
          "That will sparkle even in the shade! I can't wait to see the children's smiles.")), "erstaunt"),
    PersoenlicherMoment(3, ("abend", "nacht"), 1,
        ("Ein Licht ohne Vorhersage", "A light without prophecy"),
        ("Mondmarkt", "Moon market"),
        ("Luna dreht einen leeren Glasstern in ihren Händen. Heute hat sie ihre Sternkarten nicht mitgebracht.",
         "Luna turns an empty glass star in her hands. Today she hasn't brought her star charts."),
        ("Ein Händler wollte wissen, was ihm morgen widerfährt. Ich würde lieber wissen, worauf er sich heute freut. Was meinst du?",
         "A merchant wanted to know what tomorrow holds. I'd rather know what makes him happy today. What do you think?"),
        (("Nicht alles muss vorherbestimmt sein.", "Not everything needs to be foretold."),
         ("Man darf sich auch auf morgen freuen.", "It's okay to look forward to tomorrow.")),
        (("Du hast recht. Eine unbeschriebene Seite kann ein Geschenk sein. Vielleicht brauche auch ich diese Erinnerung.",
          "You're right. An unwritten page can be a gift. Perhaps I need that reminder myself."),
         ("Ja. Hoffnung ist etwas anderes als Gewissheit. Schön, dass du mich daran erinnerst.",
          "Yes. Hope is different from certainty. I'm glad you reminded me of that.")), "sanft"),
    PersoenlicherMoment(4, ("morgen", "tag"), 1,
        ("Runde ohne Auftrag", "A stroll without orders"),
        ("Rathausbrücke", "Hall bridge"),
        ("Ren hängt sein Übungsschwert an die Halterung. Für einen Moment bleibt der Trainingsplatz still.",
         "Ren hangs his practice sword on its rack. For a moment, the training ground falls quiet."),
        ("Seit der ersten Wachrunde habe ich keinen Spaziergang ohne Ziel gemacht. Hättest du Lust auf eine kleine Runde?",
         "I haven't taken a walk without a destination since my first watch. Would you care to walk a little?"),
        (("Am Fluss entlang.", "Let's follow the water."),
         ("Zeig mir eine ruhige Ecke.", "Show me somewhere quiet.")),
        (("Einverstanden. Kein fester Zeitplan. Ich glaube, genau das habe ich gebraucht.",
          "Agreed. No strict schedule. I think that's exactly what I needed."),
         ("Die alte Aussichtsterrasse. Heute muss ich von dort nicht alles überblicken. Heute reicht es, dort zu sein.",
          "The old terrace. Today I don't need to watch everything from there. Today it's enough to be there.")), "sanft"),
    PersoenlicherMoment(5, ("morgen", "tag", "abend"), 0,
        ("Der Duft einer Pause", "The scent of a quiet break"),
        ("Kräuterbeet", "Herb garden"),
        ("Kai stellt zwei kleine Tassen auf einen Stein und streicht über die frisch gepflückten Kräuter.",
         "Kai places two little cups on a stone and brushes the freshly picked herbs."),
        ("Heute wächst hier so viel Minze, dass ich gar nicht weiß, wohin damit. Möchtest du den Tee probieren? Mild oder kräftig?",
         "There's so much mint growing here today I don't know what to do with it all. Would you like some tea? Mild or strong?"),
        (("Lieber mild, wenn es geht.", "Mild, if you don't mind."),
         ("Kräftig klingt gut.", "Strong sounds good.")),
        (("Dann lasse ich ihn kürzer ziehen. Geduld heißt auch zu wissen, wann genug ist. Wohl bekomm's.",
          "I'll brew it a little less. Patience also means knowing when enough is enough. Enjoy."),
         ("Einverstanden. Ein kräftiger Duft, klare Gedanken. So lässt sich das nächste Abenteuer gut angehen.",
          "All right. A strong scent, clear thoughts. A fine way to begin the next adventure.")), "sanft"),
    PersoenlicherMoment(6, ("tag", "abend", "nacht"), 1,
        ("Die kleinste Flamme", "The tiniest flame"),
        ("Feuerplatz", "Fire pit"),
        ("Akio sitzt neben seinem kleinen Phönix. Statt großer Flammen funkelt nur ein winziger Funke in seiner Hand.",
         "Akio sits beside his little phoenix. Instead of great flames, one tiny spark gleams in his palm."),
        ("Siehst du das? Ich übe, ein Licht zu halten, ohne dass jemand erschrickt. Was machen wir damit?",
         "See this? I'm practising keeping a light without startling anyone. What shall we do with it?"),
        (("Lass den Phönix darum fliegen.", "Let the phoenix fly around it."),
         ("Erzähl mir eine Geschichte am Feuer.", "Tell me a story by the fire.")),
        (("Ha, gute Idee! Sieh nur, wie vorsichtig er geworden ist. Nicht jeder Trick braucht eine Explosion.",
          "Ha, good idea! See how careful he's become. Not every trick needs an explosion."),
         ("Dann bleibe ich schön sitzen. Wusstest du eigentlich, dass ich als Kind Angst vor Dunkelheit hatte? Heute teilen wir das Licht.",
          "Then I'll stay right here. Did you know I was afraid of the dark as a child? Tonight we'll share the light.")), "entschlossen"),
)


class HavenBegegnungen:
    """Ein bewusst unaufdringlicher Session-Zeitgeber für lokale Gespräche."""

    def __init__(self, a):
        self.a = a
        self._zufall = random.Random()
        self.reset()

    def reset(self):
        self._aktiv = None
        self._phase = 0.
        self._wartezeit = ERSTE_WARTEZEIT
        self._offen = False
        self._antwort = None
        self._angeboten = set()

    @property
    def aktiv(self):
        return self._aktiv

    @property
    def modal(self):
        return self._offen

    @property
    def antwort(self):
        return self._antwort

    def _andere_modal(self):
        a = self.a
        return (getattr(a, "abbruch_bestaetigen", False)
                or getattr(a, "kauf_auswahl", None) is not None
                or getattr(a, "_haven_fahrt", None) is not None
                or any(getattr(getattr(a, name, None), "modal", False)
                       for name in ("haven_interaktion", "haven_ereignisse", "haven_entwicklung", "haven_besuche")))

    def _menue_frei(self):
        return self.a.screen == "menue" and not self._andere_modal()

    def _tagesphase(self):
        a = self.a
        return havenatmosphaere(a.zeit, a.reduziert, getattr(a, "_haven_tageszeit", None)).phase

    def verfuegbar(self, phase=None):
        """Zeige nur bekannte Figuren und passende Tageszeiten/Bindungsgrade."""
        daten = self.a.speicherung.daten
        if phase is None:
            phase = self._tagesphase()
        level = daten.get("freigeschaltet", 1)
        return tuple(i for i, eintrag in enumerate(MOMENTE)
                     if phase in eintrag.phasen
                     and level >= begegnung_level(eintrag.typ, 0)
                     and begruessung_stufe(daten, eintrag.typ) >= eintrag.bindung)

    def _abklingen(self):
        self._aktiv = None
        self._phase = 0.
        self._offen = False
        self._antwort = None
        self._wartezeit = self._zufall.uniform(RUHE_MIN, RUHE_MAX)

    def update(self, delta):
        if (not self._menue_frei() or self.modal
                or not math.isfinite(delta) or delta <= 0):
            return
        if self.aktiv is not None:
            # Eine Einladung bleibt lange genug anklickbar, auch wenn gerade
            # eine neue Tagesphase anbricht. Sie beginnt jedoch nur in einer
            # passenden Phase und verschwindet ohne jede negative Folge.
            self._phase += delta
            if self._phase >= ANGEBOTSDAUER:
                self._abklingen()
            return
        self._phase = min(self._wartezeit, self._phase + delta)
        if self._phase < self._wartezeit:
            return
        moeglich = self.verfuegbar()
        if not moeglich:
            return  # Wenn sich das Tageslicht ändert, ist die nächste Einladung bereit.
        neue = tuple(i for i in moeglich if i not in self._angeboten)
        if not neue:
            # Erst andere geeignete Szenen anbieten, dann wiederholen.
            self._angeboten.difference_update(moeglich)
            neue = moeglich
        self._aktiv = self._zufall.choice(neue)
        self._angeboten.add(self._aktiv)
        self._phase = 0.

    def lokal(self, text):
        return text[0 if self.a.sprache.sprache == "de" else 1]

    def _oeffnen(self):
        if self.aktiv is None or not self._menue_frei():
            return False
        self._offen = True
        self._antwort = None
        # Der bestehende kurze japanische Gruß bleibt optional. Keine neue
        # Sprache, keine automatische Wiedergabe schon beim Erscheinen.
        self.a._charakter_ruf(MOMENTE[self.aktiv].typ, "gruss")
        return True

    def taste(self, taste):
        if self.modal:
            if taste in (pygame.K_ESCAPE, pygame.K_u):
                self._abklingen()
            elif self._antwort is None:
                if taste in (pygame.K_1, pygame.K_KP1):
                    self._antwort = 0
                elif taste in (pygame.K_2, pygame.K_KP2):
                    self._antwort = 1
            elif taste in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self._abklingen()
            return True
        return taste == pygame.K_u and self._oeffnen()

    def klick(self, maus):
        if self.modal:
            if PERSOENLICH_SCHLIESSEN.collidepoint(maus):
                self._abklingen()
            elif self._antwort is None:
                for i, rechteck in enumerate(PERSOENLICH_ANTWORTEN):
                    if rechteck.collidepoint(maus):
                        self._antwort = i
                        break
            elif PERSOENLICH_FERTIG.collidepoint(maus):
                self._abklingen()
            return True
        return PERSOENLICH_TASTE.collidepoint(maus) and self._oeffnen()

    def zeichnen(self):
        if not self._menue_frei() or self.aktiv is None:
            return
        from spiel.havenoberflaeche import _panel, _fit
        a, eintrag = self.a, MOMENTE[self.aktiv]
        d, b = a.darstellung, a.zeichenflaeche
        farbe = FARBEN_FIGUREN[eintrag.typ]
        name = a.uebersetzung("figur."+str(eintrag.typ))
        if not self.modal:
            r = PERSOENLICH_TASTE
            _panel(b, r, farbe, a._hover(r), True)
            d.stern(b, (r.x+14, r.centery), 7, True)
            _fit(d, b, self.lokal(("Moment mit ", "A moment with "))+name+"  (U)",
                 (r.centerx+8, r.centery), 14, WEISS, r.w-38, True)
            return
        # Eine ruhige Bühne mit bestehender Standardmimik. Der Textkasten
        # ist opak; die beiden Antwortoptionen haben eigene, feste Trefferzonen.
        r = PERSOENLICH_FENSTER
        pygame.draw.rect(b, (7, 23, 50), r, border_radius=12)
        _panel(b, r, farbe, True)
        _fit(d, b, self.lokal(eintrag.titel), (225, 156), 25, GOLD, 768)
        d.text(b, self.lokal(eintrag.ort), (226, 190), 15, WEISS)
        d.taste(b, PERSOENLICH_SCHLIESSEN, "×", a._hover(PERSOENLICH_SCHLIESSEN), groesse=19)
        bild = pygame.Rect(232, 228, 248, 248)
        mimik = eintrag.ausdruck if self._antwort is None else "sanft"
        _panel(b, bild.inflate(10, 10), farbe, True)
        if not d.bild(b, f"story_ausdruck_{eintrag.typ}_{mimik}.jpg", bild):
            d.portraet(b, bild, eintrag.typ, a.zeit, reduziert=a.reduziert, standardkleidung=True)
        pygame.draw.rect(b, farbe, bild, 2, border_radius=4)
        _fit(d, b, name, (bild.centerx, 499), 21, farbe, bild.w, True)
        _fit(d, b, self.lokal(("Persönlicher Moment", "Personal moment")),
             (bild.centerx, 529), 15, WEISS, bild.w, True)

        textfeld = pygame.Rect(510, 223, 535, 161 if self._antwort is None else 248)
        _panel(b, textfeld, farbe)
        if self._antwort is None:
            d.text_umgebrochen(b, self.lokal(eintrag.situation),
                               (521, 234), 513, 15, (190, 219, 234))
            d.text_umgebrochen(b, "„"+self.lokal(eintrag.dialog)+"“" if a.sprache.sprache == "de"
                               else "“"+self.lokal(eintrag.dialog)+"”",
                               (521, 295), 513, 19, WEISS)
            for i, rechteck in enumerate(PERSOENLICH_ANTWORTEN):
                # Die Tastennummer ist Teil des tatsächlich auswählbaren Buttons.
                label = str(i+1)+". "+self.lokal(eintrag.antworten[i])
                groesse = 19
                while groesse > 12 and d.schrift(groesse).size(label)[0] > rechteck.w - 24:
                    groesse -= 1
                d.taste(b, rechteck, label, a._hover(rechteck), groesse=groesse)
            d.text(b, self.lokal(("1 / 2 · Esc: Schließen", "1 / 2 · Esc: Close")),
                   (776, 539), 14, WEISS, True)
        else:
            d.text(b, self.lokal(("Deine Antwort", "Your reply")), (521, 236), 15, GOLD)
            d.text_umgebrochen(b, self.lokal(eintrag.antworten[self._antwort]),
                               (521, 260), 513, 17, WEISS)
            d.text(b, name, (521, 315), 17, farbe)
            d.text_umgebrochen(b, "„"+self.lokal(eintrag.reaktionen[self._antwort])+"“"
                               if a.sprache.sprache == "de" else "“"+self.lokal(eintrag.reaktionen[self._antwort])+"”",
                               (521, 344), 513, 19, WEISS)
            d.taste(b, PERSOENLICH_FERTIG, self.lokal(("Beenden", "Finish")),
                    a._hover(PERSOENLICH_FERTIG), groesse=19)
            d.text(b, "Enter / Esc", (690, 534), 14, WEISS, True)
