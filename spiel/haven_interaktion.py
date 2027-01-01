"""Bedienung der lebendigen Stadt: Tageszeit, Begegnungen und Kamerafahrten.

Die interaktive Oberfläche ändert keine Quest-, Bindungs- oder Bauregeln.
Nur ausdrücklich gewählte Anzeige-/Audioeinstellungen werden gespeichert.
"""
from dataclasses import dataclass
import pygame

from spiel.darstellung import BREITE, HOEHE, GOLD, WEISS, CYAN, FARBEN_FIGUREN
from spiel.havenatmosphaere import havenatmosphaere

ZEIT_TASTE = pygame.Rect(550, 574, 330, 36)
DIALOG_TASTE = pygame.Rect(24, 674, 90, 22)
ZEIT_FENSTER = pygame.Rect(550, 283, 330, 283)
ZEIT_OPTIONEN = ("auto", "morgen", "tag", "abend", "nacht")
ZEIT_ZEILEN = tuple(pygame.Rect(566, 326 + i * 36, 298, 31) for i in range(5))
ZEIT_KLANG = pygame.Rect(566, 516, 298, 36)
ZEIT_SCHLIESSEN = pygame.Rect(832, 291, 35, 29)
GESPRACH_FENSTER = pygame.Rect(307, 385, 666, 222)
GESPRACH_FRAGE = pygame.Rect(465, 551, 153, 40)
GESPRACH_PROFIL = pygame.Rect(626, 551, 145, 40)
GESPRACH_BINDUNG = pygame.Rect(779, 551, 177, 40)
GESPRACH_SCHLIESSEN = pygame.Rect(926, 395, 35, 30)
_ZEIT_NAMEN = {
    "auto": ("Automatischer Tageslauf", "Automatic cycle"),
    "morgen": ("Morgengrauen", "Dawn"), "tag": ("Tag", "Day"),
    "abend": ("Abend", "Dusk"), "nacht": ("Nacht", "Night"),
}
_WETTER_NAMEN = {"klar": ("Klar", "Clear"), "wind": ("Blütenwind", "Petal breeze"),
                 "regen": ("Regenschauer", "Rain shower")}

# Eigenständige kurze Gespräche ohne Hauptstory-Spoiler. Die zweite Zeile
# beantwortet eine Rückfrage; Abend- und Nachtansichten haben eigene Texte.
_DIALOGE = (
    (("Ich übe, das Wasser so leicht wie eine Blüte schweben zu lassen. Möchtest du zusehen?",
      "I am practicing how to make water float as lightly as a petal. Want to watch?"),
     ("Manchmal genügt eine sanfte Bewegung. Versuchen wir es gemeinsam?",
      "Sometimes a gentle motion is all it takes. Shall we try it together?"),
     ("Wenn der Himmel dunkel wird, sehen selbst die kleinsten Wellen wie Sterne aus.",
      "When the sky darkens, even the smallest ripples look like stars."),
     ("Bleib ruhig noch eine Weile. Heute müssen wir nirgendwohin eilen.",
      "Stay a little longer. Tonight there is no need to hurry.")),
    (("Ich lese alte Kristallchroniken. Manche Geschichten wurden im Eis bewahrt.",
      "I'm reading the old crystal chronicles. Some stories were preserved in ice."),
     ("Auf dieser Seite geht es um eine Brücke aus Licht. Möchtest du mitlesen?",
      "This page tells of a bridge made of light. Would you like to read with me?"),
     ("Abends kann ich mich ganz in die Chroniken vertiefen. Die Stille hilft mir.",
      "In the evening I can lose myself in the chronicles. The quiet helps me."),
     ("Du musst nichts sagen. Gesellschaft ohne Worte ist manchmal das Schönste.",
      "You don't need to say anything. Quiet company can be the loveliest thing.")),
    (("Sieh mal, die neuen Knospen öffnen sich! Ich möchte heute alle Wege verschönern.",
      "Look, the new buds are opening! I want to brighten every little path today."),
     ("Ich habe eine Blüte für dich aufgehoben. Sie passt bestimmt zu deinem Lieblingsplatz.",
      "I saved a blossom for you. I'm sure it will suit your favorite spot."),
     ("Die Laternen machen unseren Garten zu einem ganz anderen Ort, findest du nicht?",
      "The lanterns make our garden feel like a different place, don't they?"),
     ("Morgen pflanze ich noch mehr. Aber jetzt genießen wir erst einmal das Licht.",
      "Tomorrow I'll plant some more. For now, let's enjoy the light.")),
    (("Ich notiere die Bewegung der Sterne. Auch am Tag verraten sie mir einiges.",
      "I'm recording the paths of the stars. Even in daylight they tell me things."),
     ("Vielleicht finden wir eines Tages eine Konstellation, die nur wir beide kennen.",
      "Perhaps one day we'll find a constellation that only we know."),
     ("Da oben wandert gerade ein besonders heller Stern. Möchtest du ihn mit mir suchen?",
      "A particularly bright star is passing overhead. Want to look for it with me?"),
     ("Ich mag diese Stunde. Alles wirkt grenzenlos, und doch sind wir hier zusammen.",
      "I love this hour. Everything feels endless, and yet we're here together.")),
    (("Ich halte hier Wache. Ein ruhiger Trainingsplatz ist genauso wichtig wie eine gute Klinge.",
      "I'm keeping watch. A quiet training ground matters as much as a good blade."),
     ("Mach dir keine Sorgen um die Insel. Ich passe auf, während du dich ausruhst.",
      "Don't worry about the island. I'll keep watch while you rest."),
     ("Die letzten Schritte meiner Runde. Dann sind die Wege für heute gesichert.",
      "The last steps of my patrol. Then the paths are safe for tonight."),
     ("Du kannst dich auf mich verlassen. Und wenn du reden willst, höre ich zu.",
      "You can count on me. And if you want to talk, I'll listen.")),
    (("Die Pflanzen brauchen weniger Zauber als Geduld. Ich zeige dir, woran man das erkennt.",
      "Plants need less magic than patience. I'll show you how to tell."),
     ("Gieß lieber langsam. Selbst ein kleiner Same hat seinen eigenen Rhythmus.",
      "Water slowly. Even the smallest seed has a rhythm of its own."),
     ("Ich prüfe noch, ob die Erde feucht genug ist, bevor der Garten zur Ruhe kommt.",
      "I'm checking the soil before the garden settles down for the night."),
     ("Setz dich zu mir. Der Duft der Kräuter ist jetzt besonders schön.",
      "Sit with me. The scent of the herbs is especially lovely now.")),
    (("Ha! Mein kleiner Phönix schafft heute schon eine ganze Runde. Siehst du ihn?",
      "Ha! My little phoenix can already fly a whole lap today. Can you see him?"),
     ("Keine Sorge, ich verbrenne nichts. Na gut, zumindest nichts Wichtiges!",
      "Don't worry, I won't burn anything. Well, nothing important, at least!"),
     ("Ein bisschen Feuer hält uns abends warm. Aber ich versuche, nicht die Sterne zu überstrahlen.",
      "A little fire keeps us warm at night. I'll try not to outshine the stars."),
     ("Wenn du willst, wärmen wir uns die Hände und erzählen uns Geschichten.",
      "If you like, we can warm our hands and trade stories.")),
)


@dataclass
class HavenFahrt:
    """Kurze, echte Fahrt vom Gesamtblick zum angeklickten Bauwerk.

    Die Grafik wird aus der fertig gerenderten Stadt (vor dem HUD) gezogen.
    Eingaben bleiben bis zur Ankunft gesperrt, statt unsichtbare Hitboxen
    zu hinterlassen. Die Zielposition entspricht dem realen Bauplatz.
    """
    index: int
    ziel: tuple[int, int]
    zeit: float = 0.
    dauer: float = .86
    rueckwaerts: bool = False

    @property
    def fertig(self):
        return self.zeit >= self.dauer

    def aktualisieren(self, delta):
        self.zeit = min(self.dauer, self.zeit + max(0., delta))

    def ausschnitt(self, breite=BREITE, hoehe=HOEHE):
        p = min(1., self.zeit / self.dauer)
        if self.rueckwaerts:
            p = 1. - p
        p = p*p*(3.-2.*p)
        zoom = 1. + 1.20*p
        w, h = round(breite/zoom), round(hoehe/zoom)
        x = breite/2 + (self.ziel[0] - breite/2)*p
        y = hoehe/2 + (self.ziel[1] - hoehe/2)*p
        return pygame.Rect(max(0,min(breite-w,round(x-w/2))),
                           max(0,min(hoehe-h,round(y-h/2))), w,h)

    def zeichne(self, b, zeit=None):
        r = self.ausschnitt(*b.get_size())
        if r.size != b.get_size():
            b.blit(pygame.transform.smoothscale(b.subsurface(r),b.get_size()),(0,0))


class HavenInteraktion:
    """Sessionzustand der Stadt. Keine Dialogdaten landen im Spielstand."""
    def __init__(self, a):
        self.a = a
        self.gruss_varianten = [0]*7
        self.zuruecksetzen()

    def zuruecksetzen(self):
        self.zeit_offen = False
        self.typ = None
        self.dialog_nr = 0
        self.phase = "tag"
        self.a._haven_fahrt = None

    @property
    def modal(self):
        return self.zeit_offen or self.typ is not None or self.a._haven_fahrt is not None

    def lokal(self, deutsch, englisch):
        return deutsch if self.a.sprache.sprache == "de" else englisch

    def atmos(self):
        return havenatmosphaere(self.a.zeit, self.a.reduziert, self.a._haven_tageszeit)

    def gespraech(self, typ):
        self.zeit_offen = False
        self.typ = typ
        self.dialog_nr = 0
        self.phase = self.atmos().phase
        self.gruss_variante = self.gruss_varianten[typ]
        self.gruss_varianten[typ] += 1
        self.a._charakter_ruf(typ,"gruss")

    def zeile(self):
        if self.dialog_nr == 0:
            from spiel.haven_gruesse import begruessung
            return begruessung(self.a.speicherung.daten, self.typ,
                              self.a.sprache.sprache, self.phase, self.gruss_variante)
        nacht = self.phase in ("abend", "nacht")
        return self.lokal(*_DIALOGE[self.typ][2*int(nacht)+self.dialog_nr])

    def zur_stadt(self, index):
        self.a.stadt_fokus = index
        if self.a.reduziert:
            self.a._haven_stadt_fahrt = False
            self.a._menue_aktion(9)
            return
        from spiel.havenoberflaeche import HAVEN_ANKER
        x,y = HAVEN_ANKER[index]
        self.a._haven_fahrt = HavenFahrt(index,(x,y-45))

    def aus_stadt(self):
        """Die Rückfahrt beginnt an dem zuletzt betrachteten Gebäude."""
        index = self.a.stadt_fokus
        self.a.screen = "menue"
        if not self.a.reduziert:
            from spiel.havenoberflaeche import HAVEN_ANKER
            x,y = HAVEN_ANKER[index]
            self.a._haven_fahrt = HavenFahrt(index,(x,y-45),rueckwaerts=True)

    def ankunft(self):
        fahrt = self.a._haven_fahrt
        self.a._haven_fahrt = None
        if fahrt and not fahrt.rueckwaerts:
            self.a.stadt_fokus = fahrt.index
            self.a._menue_aktion(9)
            self.a._haven_stadt_fahrt = True

    def update(self, delta):
        fahrt = self.a._haven_fahrt
        if fahrt:
            fahrt.aktualisieren(delta)
            if fahrt.fertig or self.a.reduziert:
                self.ankunft()

    def _profil(self):
        typ = self.typ
        self.typ = None
        self.a._menue_aktion(2)
        self.a.sammlung_fokus = typ

    def _bindung(self):
        typ = self.typ
        self.typ = None
        self.a._bindung_oeffnen(typ, "menue")

    def taste(self, taste):
        if self.a._haven_fahrt:
            if taste in (pygame.K_ESCAPE,pygame.K_RETURN,pygame.K_SPACE):
                # Esc bricht eine Hinfahrt ab, Enter beendet sie am Ziel.
                if taste == pygame.K_ESCAPE:
                    self.a._haven_fahrt = None
                else:
                    self.ankunft()
            return True
        if self.typ is not None:
            if taste == pygame.K_ESCAPE:
                self.typ = None
            elif taste in (pygame.K_SPACE, pygame.K_i):
                self.dialog_nr = 1 - self.dialog_nr
            elif taste in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._profil()
            elif taste == pygame.K_b:
                self._bindung()
            return True
        if self.zeit_offen:
            if taste in (pygame.K_ESCAPE,pygame.K_t):
                self.zeit_offen = False
            elif taste in (pygame.K_1,pygame.K_2,pygame.K_3,pygame.K_4,pygame.K_5):
                self.a._speichere_einstellung("haven_tageszeit",ZEIT_OPTIONEN[taste-pygame.K_1])
            return True
        if taste == pygame.K_t:
            self.zeit_offen = True
            return True
        if taste == pygame.K_i:
            self.gespraech(self.a.speicherung.daten["avatar"])
            return True
        return False

    def klick(self, maus):
        if self.a._haven_fahrt:
            return True
        if self.typ is not None:
            if GESPRACH_SCHLIESSEN.collidepoint(maus) or not GESPRACH_FENSTER.collidepoint(maus):
                self.typ = None
            elif GESPRACH_FRAGE.collidepoint(maus):
                self.dialog_nr = 1 - self.dialog_nr
            elif GESPRACH_PROFIL.collidepoint(maus):
                self._profil()
            elif GESPRACH_BINDUNG.collidepoint(maus):
                self._bindung()
            return True
        if self.zeit_offen:
            if ZEIT_SCHLIESSEN.collidepoint(maus) or not ZEIT_FENSTER.collidepoint(maus):
                self.zeit_offen = False
                return True
            for i,r in enumerate(ZEIT_ZEILEN):
                if r.collidepoint(maus):
                    self.a._speichere_einstellung("haven_tageszeit", ZEIT_OPTIONEN[i])
                    return True
            if ZEIT_KLANG.collidepoint(maus):
                wert = self.a.speicherung.daten["einstellungen"]["haven_atmosphaere"]
                self.a._speichere_einstellung("haven_atmosphaere", not wert)
            return True
        if DIALOG_TASTE.collidepoint(maus):
            typ = self.a.speicherung.daten["avatar"] if self.a.reduziert else int(self.a.zeit//9)%7
            self.gespraech(typ)
            return True
        if ZEIT_TASTE.collidepoint(maus):
            self.zeit_offen = True
            return True
        return False

    def zeichnen(self):
        a = self.a
        d,b = a.darstellung,a.zeichenflaeche
        from spiel.havenoberflaeche import _panel, _fit
        atmos = self.atmos()
        _panel(b,DIALOG_TASTE,GOLD,a._hover(DIALOG_TASTE),True)
        _fit(d,b,self.lokal("Reden","Talk"),DIALOG_TASTE.center,13,WEISS,DIALOG_TASTE.w-10,True)
        r = ZEIT_TASTE
        farbe = (205,185,252) if atmos.nacht>.5 else GOLD
        _panel(b,r,farbe,self.zeit_offen or a._hover(r))
        modus = a.speicherung.daten["einstellungen"]["haven_tageszeit"]
        label = self.lokal(*_ZEIT_NAMEN[atmos.phase]) + " · " + self.lokal(*_WETTER_NAMEN[atmos.wetter])
        if modus != "auto":
            label += " · " + self.lokal("Fix","Fixed")
        _fit(d,b,label,(r.centerx-10,r.centery),15,WEISS,r.w-68,True)
        x,y=r.right-24,r.centery
        pygame.draw.lines(b,farbe,False,[(x-5,y-3),(x,y+3),(x+5,y-3)],2)
        # Beim laufenden Kameraflug bleibt der Zielname lesbar.
        if a._haven_fahrt:
            from spiel.ausbau import GEBAEUDE
            ziel = a.uebersetzung("stadt.name."+GEBAEUDE[a._haven_fahrt.index])
            banner=pygame.Rect(431, 106, 418, 52)
            _panel(b,banner,GOLD,True)
            d.text(b, a.uebersetzung("stadt.titel") if a._haven_fahrt.rueckwaerts else ziel, (640,121),20,WEISS,True)
            d.text(b,self.lokal("Enter: Überspringen","Enter: Skip"),(640,143),12,GOLD,True)
        if self.zeit_offen:
            pygame.draw.rect(b,(12,32,55),ZEIT_FENSTER,border_radius=12)
            _panel(b,ZEIT_FENSTER,GOLD,True)
            d.text(b,self.lokal("Tageszeit & Atmosphäre","Time & ambience"),(566,298),17,GOLD)
            d.taste(b,ZEIT_SCHLIESSEN,"×",a._hover(ZEIT_SCHLIESSEN),groesse=18)
            for i,(r,k) in enumerate(zip(ZEIT_ZEILEN,ZEIT_OPTIONEN)):
                _panel(b,r,GOLD if k==modus else CYAN,k==modus or a._hover(r))
                _fit(d,b,f"{i+1}   "+self.lokal(*_ZEIT_NAMEN[k]),(r.x+11,r.y+6),15,WEISS,r.w-48)
                if k==modus:
                    pygame.draw.lines(b,GOLD,False,[(r.right-22,r.centery),(r.right-17,r.centery+4),(r.right-9,r.centery-5)],2)
            an = a.speicherung.daten["einstellungen"]["haven_atmosphaere"]
            label = self.lokal("Umgebungsgeräusche: ","Ambience: ") + self.lokal("An" if an else "Aus","On" if an else "Off")
            d.taste(b,ZEIT_KLANG,label,a._hover(ZEIT_KLANG),groesse=15)
        if self.typ is not None:
            typ=self.typ; c=FARBEN_FIGUREN[typ]
            pygame.draw.rect(b,(12,32,55),GESPRACH_FENSTER,border_radius=12)
            _panel(b,GESPRACH_FENSTER,c,True)
            d.portraet(b,pygame.Rect(322,401,128,128),typ,a.zeit,reduziert=a.reduziert)
            pygame.draw.rect(b,c,pygame.Rect(322,401,128,128),2,border_radius=9)
            _fit(d,b,a.uebersetzung("figur."+str(typ)),(386,549),19,c,125,True)
            _fit(d,b,a.uebersetzung("figur.rolle."+str(typ)),(386,576),12,WEISS,125,True)
            # Die Tätigkeit im Text stimmt mit dem sichtbaren Stadtleben überein.
            from spiel.haven_tagesablauf import tagesablauf_text
            akt=tagesablauf_text(typ,a.sprache.sprache,self.phase)
            _fit(d,b,akt,(465,409),17,c,444)
            d.text_umgebrochen(b,self.zeile(),(465,443),478,19,WEISS)
            d.taste(b,GESPRACH_SCHLIESSEN,"×",a._hover(GESPRACH_SCHLIESSEN),groesse=18)
            d.taste(b,GESPRACH_FRAGE,self.lokal("Weiterreden","Keep talking"),a._hover(GESPRACH_FRAGE),groesse=15)
            d.taste(b,GESPRACH_PROFIL,self.lokal("Held ansehen","View hero"),a._hover(GESPRACH_PROFIL),groesse=15)
            d.taste(b,GESPRACH_BINDUNG,self.lokal("Begegnungen","Encounters"),a._hover(GESPRACH_BINDUNG),groesse=15)
