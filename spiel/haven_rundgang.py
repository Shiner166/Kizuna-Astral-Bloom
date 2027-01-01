"""Interaktiver, optionaler Stadtrundgang in der echten lebendigen 2,5D-Welt.

Der Rundgang nutzt dieselbe Stadtbühne, also auch Baustufen, Wetter,
Tageszeit, Bewohner, Wasser und Luftschiffe. Es werden keine statischen
Ersatzansichten oder neuen Spielstandeinträge für besuchte Orte benötigt.
"""
from dataclasses import dataclass
from functools import lru_cache

import pygame

from spiel.darstellung import BREITE, HOEHE, GOLD, WEISS, CYAN

_BUEHNE = pygame.Rect(0, 0, BREITE, HOEHE)
RUNDGANG_TASTEN = tuple(pygame.Rect(348 + i * 212, 23, 200, 57) for i in range(3))
RUNDGANG_ZURUECK = pygame.Rect(1014, 23, 242, 57)
RUNDGANG_LINKS = pygame.Rect(904, 638, 64, 46)
RUNDGANG_RECHTS = pygame.Rect(1182, 638, 64, 46)
RUNDGANG_DETAIL = pygame.Rect(974, 638, 202, 46)
RUNDGANG_INFO = pygame.Rect(897, 576, 344, 49)
_FARBE_LEISE = (182, 214, 233)


@dataclass(frozen=True)
class RundgangOrt:
    titel: tuple[str, str]
    kamera: tuple[int, int, int]        # Mittelpunkt und Breite auf der 1280×720-Bühne
    detailkamera: tuple[int, int, int]
    farbe: tuple[int, int, int]
    tag: tuple[str, str]
    nacht: tuple[str, str]
    detail: tuple[str, str]


# Orte beziehen sich auf die festen Inselkoordinaten der tatsächlichen
# Spielbühne. Alle Texte treffen auch bei noch unbebauten Bauplätzen zu.
ORTE = (
    RundgangOrt(
        ("Brunnenplatz", "Fountain Court"), (644, 310, 730), (642, 319, 556),
        (125, 232, 247),
        ("Zwischen den Treppen und kleinen Brücken plätschert das Wasser. Hier kreuzen sich die Wege, bevor sich die Gefährten wieder ihren Aufgaben widmen.",
         "Water ripples between the stairways and little bridges. Paths meet here before the companions return to their own pursuits."),
        ("Das Wasser fängt die Lichter der Insel ein. Der Platz ist ein ruhiger Ort, an dem selbst nach einem schweren Abenteuer Zeit zum Durchatmen bleibt.",
         "The water catches the island lights. Even after a difficult adventure, this little court offers a quiet place to breathe."),
        ("Betrachte die Bögen des Springbrunnens und die kleinen Lichtspuren auf dem Wasser. Die Stadt hat ihren eigenen ruhigen Rhythmus.",
         "Look at the fountain arcs and the tiny reflections drifting over the water. The city has a quiet rhythm of its own."),
    ),
    RundgangOrt(
        ("Blütenufer", "Blossom Gardens"), (380, 393, 704), (352, 372, 584),
        (255, 164, 213),
        ("Blüten, helle Steinbrücken und kleine Teiche säumen die Wege. Aus der Ferne hört man Wasser, das über den Inselrand in die Wolken fällt.",
         "Blossoms, pale stone bridges and little pools line the paths. Water pours over the island's edge into the clouds."),
        ("Die letzten Farben des Tages ruhen auf den Blüten. Jenseits der Becken öffnen sich der Himmel und die stille Weite unter der Insel.",
         "The last colours of the day settle over the blossoms. Beyond the pools lies the quiet expanse of sky below the island."),
        ("Am Ufer bilden sich feine Wellen. Junge Blätter bewegen sich im Wind, während der alte Blütenbaum den Weg überspannt.",
         "Fine ripples form along the banks. Young leaves stir in the breeze beneath the old flowering tree."),
    ),
    RundgangOrt(
        ("Kristallterrasse", "Crystal Terrace"), (914, 288, 728), (933, 314, 552),
        (204, 184, 255),
        ("Über den Terrassen wachsen blaue Kristalle aus dem Fels. Von hier sieht man die schwebenden Inseln und die Routen der Luftschiffe.",
         "Blue crystals rise from the rock above the terraces. Here you can see the floating islands and the routes taken by the skyships."),
        ("Im gedämpften Licht wirken die Kristalle wie Teile eines Sternbildes. Die Wege führen weiter hinauf zum freien Himmel.",
         "In the soft light the crystals resemble a little constellation. The paths continue upwards towards the open sky."),
        ("Die Kristallspitzen folgen keiner perfekten Ordnung. Zwischen den Felsen leuchten kühle Farben, über den Brücken ziehen die Wolken.",
         "The crystal tips follow no perfect pattern. Cool colours gleam between the rocks as clouds drift beyond the bridges."),
    ),
)


def _kamerarechteck(kamera):
    x, y, breite = kamera
    hoehe = round(breite * HOEHE / BREITE)
    return pygame.Rect(max(0, min(BREITE - breite, round(x - breite / 2))),
                       max(0, min(HOEHE - hoehe, round(y - hoehe / 2))),
                       breite, hoehe)


def _weich(anteil):
    a = max(0., min(1., anteil))
    return a*a*(3.-2.*a)


def _interpolieren(anfang, ende, anteil):
    """Jeder neue Zielwechsel beginnt exakt beim aktuell sichtbaren Ausschnitt."""
    p = _weich(anteil)
    r = pygame.Rect(*(round(x + (y - x) * p) for x, y in zip(anfang, ende)))
    return r.clamp(_BUEHNE)


@lru_cache(maxsize=24)
def _panelbild(breite, hoehe, randfarbe, aktiv=False):
    """Lesbare, ruhige Oberfläche über der hellen und dunklen Stadt."""
    bild = pygame.Surface((breite, hoehe), pygame.SRCALPHA)
    oben, unten = ((26, 91, 126), (12, 42, 75)) if aktiv else ((16, 44, 75), (8, 24, 48))
    for y in range(hoehe):
        p = y / max(1, hoehe-1)
        farbe = tuple(round(v + (w-v)*p) for v, w in zip(oben, unten))
        pygame.draw.line(bild, (*farbe, 244), (0,y), (breite,y))
    maske = pygame.Surface(bild.get_size(), pygame.SRCALPHA)
    pygame.draw.rect(maske, (255,255,255,255), maske.get_rect(), border_radius=13)
    bild.blit(maske, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
    pygame.draw.rect(bild, (*randfarbe, 245), bild.get_rect(), 2 if aktiv else 1, border_radius=13)
    return bild


def _panel(b, r, farbe, aktiv=False):
    b.blit(_panelbild(r.w,r.h,farbe,aktiv), r)


def _fit(d, b, text, ort, groesse, farbe, breite, zentriert=False):
    while groesse > 12 and d.schrift(groesse).size(text)[0] > breite:
        groesse -= 1
    return d.text(b, text, ort, groesse, farbe, zentriert)


def _raute(b, x, y, farbe, radius=5):
    pygame.draw.polygon(b, farbe, [(x,y-radius),(x+radius,y),(x,y+radius),(x-radius,y)])


def _pfeil(b, rechteck, richtung, farbe):
    x, y = rechteck.center
    pygame.draw.lines(b, farbe, False,
                      [(x-richtung*6,y-8),(x+richtung*4,y),(x-richtung*6,y+8)], 2)


class HavenRundgang:
    """Nur flüchtiger Ansichtsstatus. Der Spielstand ist stets Quelle, nicht Ziel."""
    FAHRT_DAUER = .92

    def __init__(self, a):
        self.a = a
        self.zuruecksetzen()

    def zuruecksetzen(self):
        self.offen = False
        self.ort = 0
        self.detail = False
        self._start = _BUEHNE.copy()
        self._ziel = _BUEHNE.copy()
        self.fahrt_zeit = 0.
        self.fahrt_dauer = 0.

    @property
    def in_fahrt(self):
        return self.fahrt_zeit < self.fahrt_dauer and not self.a.reduziert

    def auswahl_ausschnitt(self):
        ort = ORTE[self.ort]
        return _kamerarechteck(ort.detailkamera if self.detail else ort.kamera)

    def ausschnitt(self):
        if self.a.reduziert:
            return self.auswahl_ausschnitt()
        if not self.in_fahrt:
            return self._ziel.copy()
        return _interpolieren(self._start, self._ziel, self.fahrt_zeit/self.fahrt_dauer)

    def _fahren(self, start):
        self._start = start.copy()
        self._ziel = self.auswahl_ausschnitt()
        self.fahrt_zeit = 0.
        self.fahrt_dauer = 0. if self.a.reduziert or self._start == self._ziel else self.FAHRT_DAUER

    def oeffnen(self):
        self.zuruecksetzen()
        self.a.haven_interaktion.zuruecksetzen()
        self.offen = True
        self.a.screen = "rundgang"
        self._fahren(_BUEHNE)

    def schliessen(self):
        self.zuruecksetzen()
        self.a.screen = "menue"

    def ort_waehlen(self, index):
        index %= len(ORTE)
        if index == self.ort:
            return
        start = self.ausschnitt()
        self.ort = index
        self.detail = False
        self._fahren(start)

    def detail_wechseln(self):
        start = self.ausschnitt()
        self.detail = not self.detail
        self._fahren(start)

    def update(self, delta):
        if self.a.reduziert:
            self._ziel = self.auswahl_ausschnitt()
            self.fahrt_dauer = 0.
        self.fahrt_zeit = min(self.fahrt_dauer, self.fahrt_zeit + max(0., delta))

    def taste(self, taste):
        if taste in (pygame.K_ESCAPE, pygame.K_g):
            self.schliessen()
        elif taste in (pygame.K_LEFT, pygame.K_RIGHT):
            self.ort_waehlen(self.ort + (1 if taste == pygame.K_RIGHT else -1))
        elif taste in (pygame.K_1, pygame.K_2, pygame.K_3):
            self.ort_waehlen(taste - pygame.K_1)
        elif taste in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            if self.in_fahrt:
                self.fahrt_zeit = self.fahrt_dauer
            else:
                self.detail_wechseln()

    def klick(self, maus):
        if RUNDGANG_ZURUECK.collidepoint(maus):
            self.schliessen()
            return
        for index, bereich in enumerate(RUNDGANG_TASTEN):
            if bereich.collidepoint(maus):
                self.ort_waehlen(index)
                return
        if RUNDGANG_LINKS.collidepoint(maus):
            self.ort_waehlen(self.ort-1)
        elif RUNDGANG_RECHTS.collidepoint(maus):
            self.ort_waehlen(self.ort+1)
        elif RUNDGANG_DETAIL.collidepoint(maus):
            self.detail_wechseln()

    def lokal(self, texte):
        return texte[0] if self.a.sprache.sprache == "de" else texte[1]

    def szenentext(self, atmos):
        ort = ORTE[self.ort]
        # Kein dauernder Wortwechsel bei jedem Frame und kein Spoiler aus
        # einem späteren Handlungskapitel: nur Ort und Licht sind relevant.
        return self.lokal(ort.detail if self.detail else ort.nacht if atmos.phase in ("abend","nacht") else ort.tag)

    def zeichnen(self):
        from spiel.havenoberflaeche import zeichne_haven_welt
        a = self.a
        d, b = a.darstellung, a.zeichenflaeche
        atmos = a.haven_interaktion.atmos()
        # Eine einzige tatsächliche Weltzeichnung pro Frame; der Ausschnitt
        # übernimmt alle bewegten Objekte und die sichtbaren echten Baustufen.
        zeichne_haven_welt(a, atmos=atmos, namensschilder=False)
        r = self.ausschnitt()
        if r.size != b.get_size():
            b.blit(pygame.transform.smoothscale(b.subsurface(r), b.get_size()), (0,0))
        self._oberflaeche(d, b, atmos)

    def _oberflaeche(self,d,b,atmos):
        a = self.a
        ort = ORTE[self.ort]
        # Kopfbereich ohne übliche Ressourcenleiste: volle Konzentration auf
        # die Stadt. Ortswahl ist auch während einer Fahrt jederzeit möglich.
        kopf = pygame.Rect(24,16,309,71)
        _panel(b,kopf,ort.farbe)
        d.text(b, "ASTRAL HAVEN", (39,27), 14, GOLD)
        _fit(d,b,self.lokal(("Stadtrundgang","City Tour")),(39,43),26,WEISS,266)
        for nr,(taste,ortwahl) in enumerate(zip(RUNDGANG_TASTEN, ORTE)):
            aktiv = nr == self.ort
            _panel(b,taste,ortwahl.farbe if aktiv else (104,172,196),aktiv or a._hover(taste))
            _raute(b,taste.x+18,taste.centery,ortwahl.farbe)
            _fit(d,b,self.lokal(ortwahl.titel),(taste.centerx+7,taste.centery),18,
                 WEISS if aktiv else _FARBE_LEISE,taste.w-49,True)
        _panel(b,RUNDGANG_ZURUECK,(125,200,219),a._hover(RUNDGANG_ZURUECK))
        _fit(d,b,self.lokal(("Zur Stadt (Esc)","Back to Haven (Esc)")),
             RUNDGANG_ZURUECK.center,19,WEISS,RUNDGANG_ZURUECK.w-18,True)

        karte = pygame.Rect(24,553,1232,151)
        _panel(b,karte,ort.farbe)
        pygame.draw.line(b,ort.farbe,(46,569),(875,569),1)
        _raute(b,48,591,ort.farbe,6)
        _fit(d,b,self.lokal(ort.titel),(64,577),26,ort.farbe,784)
        d.text_umgebrochen(b,self.szenentext(atmos),(48,617),824,20,WEISS)
        pygame.draw.line(b,(65,126,150),(887,572),(887,686))
        phase = {"morgen":("Morgen","Dawn"),"tag":("Tag","Day"),
                 "abend":("Abend","Dusk"),"nacht":("Nacht","Night")}[atmos.phase]
        wetter = {"klar":("Klar","Clear"),"wind":("Blütenwind","Petal breeze"),
                  "regen":("Regen","Rain")}[atmos.wetter]
        # Kleine Standortinformation gibt zeitlichem Licht und Ortswechsel einen
        # sichtbaren Kontext, ohne auf der vergrößerten Welt Beschriftungen zu kleben.
        _fit(d,b,self.lokal(phase)+" · "+self.lokal(wetter),
             (RUNDGANG_INFO.centerx,RUNDGANG_INFO.centery-9),17,WEISS,332,True)
        for i in range(len(ORTE)):
            _raute(b,RUNDGANG_INFO.centerx+(i-1)*23,RUNDGANG_INFO.centery+13,
                   ORTE[i].farbe if i == self.ort else (68,112,147),5 if i==self.ort else 4)
        for taste,richtung in ((RUNDGANG_LINKS,-1),(RUNDGANG_RECHTS,1)):
            _panel(b,taste,ort.farbe,a._hover(taste))
            _pfeil(b,taste,richtung,WEISS)
        _panel(b,RUNDGANG_DETAIL,ort.farbe,a._hover(RUNDGANG_DETAIL))
        beschriftung = ("Übersicht","Wider view") if self.detail else ("Näher ansehen","Look closer")
        _fit(d,b,self.lokal(beschriftung),RUNDGANG_DETAIL.center,18,WEISS,RUNDGANG_DETAIL.w-14,True)
