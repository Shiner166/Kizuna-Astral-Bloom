"""Living Bonds – geführte, lokale Begegnungen und sieben eigene Garderoben.

Die Oberfläche zeichnet nur den validierten Zustand. Eine Wahl wird erst mit
Abschluss des Dialoges atomar gespeichert; Abbruch verändert nichts.
"""

from functools import lru_cache
import math

import pygame

from spiel.bindungen import (GEFAEHRTEN, ROMANTIK_TYPEN, KOSTUEM_STUFE,
    begegnung_level, begegnung_status, begegnung_aenderbar,
    bindung_stufe, bindung_weg, kostuem_frei, kostuem_aktiv,
    aktives_kostuem, kostuem_bilddatei)
from spiel.bindungserzaehlung import Erzaehlzeile, erzaehlung
from spiel.darstellung import BREITE, HOEHE, CYAN, GOLD, WEISS, FARBEN_FIGUREN

# Gemeinsame Klick- und Zeichenkoordinaten, damit auch die Mausauflösung und
# Letterbox-Navigation der Anwendung unverändert funktionieren.
BINDUNG_ZURUECK = pygame.Rect(922, 23, 178, 46)
BINDUNG_SPRACHE = pygame.Rect(1110, 23, 124, 46)
BINDUNG_PORTRAET = pygame.Rect(28, 93, 510, 487)
BINDUNG_KARTE = pygame.Rect(553, 93, 699, 487)
BINDUNG_HELDEN = tuple(pygame.Rect(28 + typ*176, 598, 168, 102) for typ in range(7))
BINDUNG_SZENE = tuple(pygame.Rect(575, 190+65*i, 655, 59) for i in range(3))
BINDUNG_VORSCHAU = pygame.Rect(578, 510, 284, 47)
BINDUNG_KOSTUEM = pygame.Rect(874, 510, 352, 47)
BINDUNG_WEITER = pygame.Rect(1017, 507, 208, 49)
BINDUNG_VORHERIGE = pygame.Rect(1086, 143, 138, 32)
BINDUNG_ANTWORT = tuple(pygame.Rect(579, 406+i*67, 646, 58) for i in range(2))

_NACHT = (9, 24, 48)
_PANEL = (13, 35, 65)
_LEISE = (176, 203, 223)
_GRUEN = (132, 235, 187)
_ROSE = (255, 164, 205)
_GRAU = (117, 139, 165)
_GOLDLICHT = (255, 239, 191)

# Bildregie pro Figur und persönlichem Moment: Eröffnung, Frage, Antwort A/B.
# -1 ist das individuelle Grundmotiv, 0 und 1 die gezeichneten Ausdrücke.
# Die Mimik folgt der Szene, nicht einem für alle gleichen Lächeln-Zyklus.
_AUSDRUCKSREGIE = (
    ((0,0,-1,-1), (-1,0,1,-1), (-1,-1,-1,1)),  # Aoi: Sorge, Ruhe, Freude
    ((0,0,-1,1), (0,0,1,1), (-1,-1,1,1)),      # Yuki: prüfend, leises Lächeln
    ((1,1,0,0), (1,1,-1,0), (-1,-1,0,0)),     # Hana: beim Pflanzen konzentriert
    ((0,0,-1,-1), (0,0,1,-1), (1,-1,-1,1)),   # Luna: nachdenklich, staunend
    ((-1,-1,0,0), (-1,0,1,0), (0,1,-1,1)),    # Ren: Haltung, Verlegenheit, Einladung
    ((1,-1,0,0), (1,1,0,0), (1,-1,-1,0)),     # Kai: Naturstudium, trockener Humor
    ((0,0,1,-1), (0,-1,1,-1), (-1,-1,1,1)),    # Akio: Arbeit, Übermut, Lachen
)


def ausdruck_datei(typ, szene, abschnitt, antwort=None):
    """Wählt ein echtes vorhandenes Motiv passend zum Dialog und zur Antwort."""
    index = min(1, abschnitt) if abschnitt < 2 else 2 + int(antwort == 1)
    variante = _AUSDRUCKSREGIE[typ][szene][index]
    return f"bindung_{typ}.jpg" if variante == -1 else f"bindung_ausdruck_{typ}_{variante}.jpg"


def _polygon(r, ecke=16):
    return ((r.x+ecke, r.y), (r.right-ecke-1,r.y), (r.right-1,r.y+ecke),
            (r.right-1,r.bottom-ecke-1), (r.right-ecke-1,r.bottom-1),
            (r.x+ecke,r.bottom-1), (r.x,r.bottom-ecke-1), (r.x,r.y+ecke))


@lru_cache(maxsize=64)
def _rahmenbild(w, h, farbe, aktiv=False, deaktiviert=False):
    """Himmelblaues Ornament im Stil der neuen Kampf- und Heldenansichten."""
    bild = pygame.Surface((w, h), pygame.SRCALPHA)
    start = (20, 77, 114) if aktiv else (16, 44, 80)
    ende = (7, 40, 67) if aktiv else (8, 24, 49)
    if deaktiviert:
        start, ende = (34, 45, 65), (20, 31, 51)
    for y in range(h):
        p = y / max(1, h-1)
        c = tuple(round(a+(b-a)*p) for a,b in zip(start,ende))
        pygame.draw.line(bild, (*c, 244), (0,y), (w,y))
    e = min(16, h//4)
    maske = pygame.Surface((w,h), pygame.SRCALPHA)
    pygame.draw.polygon(maske, (255,255,255,255), _polygon(maske.get_rect(), e))
    bild.blit(maske, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
    pygame.draw.lines(bild, (*farbe, 244), True, _polygon(bild.get_rect(), e), 2)
    if h >= 42 and w >= 80:
        pygame.draw.lines(bild, (*farbe, 95), True, _polygon(bild.get_rect().inflate(-8,-8), max(5,e-3)), 1)
    return bild


def _rahmen(b, r, farbe, aktiv=False, deaktiviert=False):
    pygame.draw.polygon(b, (3,12,30), _polygon(r.move(0,3), min(16,r.h//4)))
    b.blit(_rahmenbild(r.w,r.h,farbe,aktiv,deaktiviert), r)


def _fit(d, b, text, ort, breite, groesse, farbe=WEISS, zentriert=False):
    while groesse > 12 and d.schrift(groesse).size(text)[0] > breite:
        groesse -= 1
    return d.text(b, text, ort, groesse, farbe, zentriert)


def _textblock(d, b, text, r, groesse=22, farbe=WEISS):
    """Sprachwechsel und längere Dialoge passen ohne Überlauf in dieselbe Karte."""
    while groesse >= 13:
        schrift = d.schrift(groesse)
        zeilen = []
        laufend = ""
        for wort in text.split():
            kandidat = f"{laufend} {wort}".strip()
            if laufend and schrift.size(kandidat)[0] > r.w:
                zeilen.append(laufend)
                laufend = wort
            else:
                laufend = kandidat
        if laufend:
            zeilen.append(laufend)
        if len(zeilen)*(groesse+5) <= r.h or groesse == 13:
            for i, z in enumerate(zeilen):
                d.text(b,z,(r.x,r.y+i*(groesse+5)),groesse,farbe)
            break
        groesse -= 1


def _funke(b, x, y, radius, farbe):
    pygame.draw.polygon(b, farbe, ((x,y-radius), (x+radius//4,y-radius//4),
                                 (x+radius,y),(x+radius//4,y+radius//4),
                                 (x,y+radius),(x-radius//4,y+radius//4),
                                 (x-radius,y),(x-radius//4,y-radius//4)))


@lru_cache(maxsize=2)
def _hintergrundschatten(w,h):
    bild = pygame.Surface((w,h), pygame.SRCALPHA)
    for y in range(h):
        alpha = 160 + round(42*(abs(y-h/2)/(h/2)))
        pygame.draw.line(bild,(4,16,39,alpha),(0,y),(w,y))
    return bild


@lru_cache(maxsize=32)
def _bild_fit(d, datei, w, h):
    """Ganze Kleidung und Körperhaltung zeigen – nie die Symbole strecken."""
    original = d._originalbild(datei)
    if original is None:
        return None
    ow, oh = original.get_size()
    skal = min(w/ow, h/oh)
    return pygame.transform.smoothscale(original, (max(1,round(ow*skal)), max(1,round(oh*skal))))


@lru_cache(maxsize=32)
def _bild_grund(d, datei, w, h):
    """Gedämpfter Ausschnitt als Hintergrund für ein voll sichtbares Porträt."""
    original = d._originalbild(datei)
    if original is None:
        return None
    ow, oh = original.get_size()
    skal = max(w/ow, h/oh)
    bild = pygame.transform.smoothscale(original, (max(w,round(ow*skal)), max(h,round(oh*skal))))
    bild = bild.subsurface(pygame.Rect((bild.get_width()-w)//2, (bild.get_height()-h)//2, w, h)).copy()
    schatten = pygame.Surface((w,h), pygame.SRCALPHA)
    schatten.fill((5,18,42,183))
    bild.blit(schatten,(0,0))
    return bild


class BindungsOberflaeche:
    """Ein bis drei optionale Begegnungen pro Individuum, inkl. Erinnerungsmodus."""

    def __init__(self, app, typ: int = 0, rueckkehr: str = "sammlung"):
        self.app = app
        self.typ = typ if type(typ) is int and 0 <= typ < 7 else 0
        self.rueckkehr = rueckkehr if rueckkehr in ("sammlung","menue","album") else "sammlung"
        self.szene: int | None = None
        self.abschnitt = 0
        self.seite = 0
        self.lesemodus = False
        self.antwort: int | None = None
        self.vorschau = False
        self.fokus = min(2, bindung_stufe(self.daten, self.typ))
        self.status: tuple[str, str] | None = None
        self.fehler = False

    @property
    def daten(self):
        return self.app.speicherung.daten

    @property
    def _d(self):
        return self.app.darstellung

    @property
    def _b(self):
        return self.app.zeichenflaeche

    def _l(self, de, en):
        return de if self.app.sprache.sprache == "de" else en

    def _t(self, paar):
        return self._l(*paar)

    @property
    def farbe(self):
        return FARBEN_FIGUREN[self.typ]

    @property
    def name(self):
        return self.app.uebersetzung(f"figur.{self.typ}")

    def _melde(self, de, en, fehler=False):
        self.status = (de,en)
        self.fehler = fehler

    def _waehle(self, typ):
        if self.szene is not None:
            return
        self.typ = typ % len(GEFAEHRTEN)
        self.app.sammlung_fokus = self.typ
        self.fokus = min(2, bindung_stufe(self.daten, self.typ))
        self.vorschau = False
        self.status = None
        self.fehler = False

    def _sprache(self):
        self.app._sprache_wechseln("en" if self.app.sprache.sprache == "de" else "de")

    def _szene_zuruecksetzen(self):
        self.szene = None
        self.abschnitt = 0
        self.seite = 0
        self.antwort = None
        self.lesemodus = False
        self.status = None
        self.fehler = False

    def _zurueck(self):
        if self.szene is not None:
            lesemodus = self.lesemodus
            self._szene_zuruecksetzen()
            if not lesemodus:
                return
        self.app.sammlung_fokus = self.typ
        self.app.screen = self.rueckkehr

    def _beginne(self, index):
        if self.szene is not None:
            return
        status = begegnung_status(self.daten,self.typ,index)
        self.fokus = index
        if status == "gesperrt":
            self._melde(f"Benötigt vorherigen Moment und freigeschaltetes Level {begegnung_level(self.typ,index)}.",
                        f"Requires the previous moment and unlocked level {begegnung_level(self.typ,index)}.")
            return
        self.szene = index
        self.app._charakter_ruf(self.typ, "begegnung")
        self.abschnitt = 0
        self.seite = 0
        self.antwort = None
        self.lesemodus = False
        self.vorschau = False
        self.status = None
        self.fehler = False

    def erinnerung_oeffnen(self, index: int) -> bool:
        """Abgeschlossenen Moment ausschließlich lesen, mit gespeicherter Antwort.

        Das Album kann keine Bindungsstufe vergeben oder eine Beziehung ändern.
        Nach Abschluss oder ESC kehrt man direkt zur aufrufenden Ansicht zurück.
        """
        if (self.szene is not None or type(index) is not int or not 0 <= index < 3
                or begegnung_status(self.daten,self.typ,index) != "abgeschlossen"):
            return False
        self._beginne(index)
        self.lesemodus = True
        self.antwort = self.daten["bindungen"][str(self.typ)]["antworten"][index]
        return True

    def zeilen(self, abschnitt=None):
        """Die vollständigen Sprecherzeilen eines Abschnitts (2 pro Leseseite)."""
        if self.szene is None:
            return ()
        abschnitt = self.abschnitt if abschnitt is None else abschnitt
        szene = GEFAEHRTEN[self.typ].begegnungen[self.szene]
        text = erzaehlung(self.typ,self.szene)
        regie = _AUSDRUCKSREGIE[self.typ][self.szene]
        if abschnitt == 0:
            return (Erzaehlzeile("erzaehlung",regie[0],szene.handlung),) + text.vor
        if abschnitt == 1:
            return (Erzaehlzeile("figur",regie[1],szene.dialog),)
        antwort = self.antwort if self.antwort in (0,1) else 0
        return ((Erzaehlzeile("figur",regie[2+antwort],szene.reaktionen[antwort]),)
                + text.danach[antwort] + text.abschluss)

    def seiten_anzahl(self, abschnitt=None) -> int:
        """Reine Anzeigegröße, ohne Einfluss auf gespeicherten Fortschritt."""
        anzahl = len(self.zeilen(abschnitt))
        return (anzahl+1)//2

    def aktuelle_zeilen(self):
        return self.zeilen()[self.seite*2:self.seite*2+2]

    def _vorherige(self):
        if self.szene is None:
            return
        if self.seite > 0:
            self.seite -= 1
        elif self.abschnitt > 0:
            self.abschnitt -= 1
            self.seite = max(0,self.seiten_anzahl()-1)
            if self.abschnitt == 1 and not self.lesemodus:
                self.antwort = None
        self.status = None
        self.fehler = False

    def _antwort(self, index):
        if self.szene is not None and self.abschnitt == 1 and not self.lesemodus and index in (0,1):
            self.antwort = index
            self.abschnitt = 2
            self.seite = 0
            self.status = None
            self.fehler = False

    def _weiter(self):
        if self.szene is None:
            return
        if self.abschnitt == 1:
            # In Erinnerungen wird die bereits gewählte Antwort gelesen. Im
            # normalen Moment darf Enter niemals unbemerkt eine Wahl treffen.
            if self.lesemodus:
                self.abschnitt = 2
                self.seite = 0
            return
        if self.seite + 1 < self.seiten_anzahl():
            self.seite += 1
            return
        if self.abschnitt == 0:
            self.abschnitt = 1
            self.seite = 0
            return
        if self.abschnitt != 2 or self.antwort is None:
            return
        if self.lesemodus:
            self._szene_zuruecksetzen()
            self.app.sammlung_fokus = self.typ
            self.app.screen = self.rueckkehr
            return
        vorher = bindung_stufe(self.daten,self.typ)
        aenderung = begegnung_aenderbar(self.daten,self.typ,self.szene,self.antwort)
        try:
            if aenderung:
                self.app.speicherung.bindung_abschliessen(self.typ,self.szene,self.antwort)
        except OSError:
            self._melde("Speichern fehlgeschlagen. Keine Bindungsänderung. Erneut versuchen.",
                        "Save failed. Bond unchanged. Try again.",True)
            return
        nachher = bindung_stufe(self.daten,self.typ)
        self._szene_zuruecksetzen()
        self.fokus = min(2,nachher)
        if vorher < KOSTUEM_STUFE <= nachher:
            self.vorschau = True
            self._melde("Neue Bindung und individuelles Kostüm freigeschaltet!",
                        "New bond stage and a unique outfit unlocked!")
        elif nachher > vorher:
            self._melde("Ein neuer gemeinsamer Moment wurde gespeichert.",
                        "A new shared moment has been saved.")
        elif aenderung:
            self._melde("Deine Beziehungsauswahl wurde gespeichert.",
                        "Your relationship choice has been saved.")
        else:
            self._melde("Erinnerung erneut erlebt – ohne weiteren Fortschritt.",
                        "Memory revisited – no additional progress.")

    def _kostuem(self):
        if not kostuem_frei(self.daten,self.typ):
            self._melde("Das Kostüm wird mit zwei abgeschlossenen Momenten freigeschaltet.",
                        "The outfit unlocks after two completed moments.")
            return
        try:
            self.app.speicherung.bindung_kostuem_wechseln(self.typ)
        except OSError:
            self._melde("Speichern fehlgeschlagen. Kleidung wurde nicht geändert.",
                        "Save failed. Outfit unchanged.",True)
            return
        self.vorschau = False
        self.app.darstellung.kostueme_aus_spielstand(self.daten)
        if kostuem_aktiv(self.daten,self.typ):
            self._melde("Individuelles Bindungskostüm angelegt.", "Unique bond outfit equipped.")
        else:
            self._melde("Standardkleidung angelegt.", "Standard outfit equipped.")

    def mausklick(self, maus):
        if BINDUNG_ZURUECK.collidepoint(maus):
            self._zurueck()
        elif BINDUNG_SPRACHE.collidepoint(maus):
            self._sprache()
        elif self.szene is not None:
            if BINDUNG_VORHERIGE.collidepoint(maus):
                self._vorherige()
            elif self.abschnitt == 1 and not self.lesemodus:
                for i, r in enumerate(BINDUNG_ANTWORT):
                    if r.collidepoint(maus):
                        self._antwort(i)
                        return
            elif BINDUNG_WEITER.collidepoint(maus):
                self._weiter()
        else:
            for typ, r in enumerate(BINDUNG_HELDEN):
                if r.collidepoint(maus):
                    self._waehle(typ)
                    return
            for i,r in enumerate(BINDUNG_SZENE):
                if r.collidepoint(maus):
                    self._beginne(i)
                    return
            if BINDUNG_VORSCHAU.collidepoint(maus):
                self.vorschau = not self.vorschau
            elif BINDUNG_KOSTUEM.collidepoint(maus):
                self._kostuem()

    def tastendruck(self, taste):
        if taste == pygame.K_ESCAPE:
            self._zurueck()
        elif taste == pygame.K_TAB:
            self._sprache()
        elif self.szene is not None:
            if taste in (pygame.K_LEFT, pygame.K_BACKSPACE):
                self._vorherige()
            elif self.abschnitt == 1 and not self.lesemodus:
                # Keine Standardauswahl im romantischen Dialog: Die Entscheidung
                # ist ausdrücklich per Maus oder einer der beiden Zahlentasten.
                if taste in (pygame.K_1,pygame.K_KP1):
                    self._antwort(0)
                elif taste in (pygame.K_2,pygame.K_KP2):
                    self._antwort(1)
            elif taste in (pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_SPACE):
                self._weiter()
        elif taste in (pygame.K_LEFT, pygame.K_RIGHT):
            self._waehle(self.typ+(-1 if taste==pygame.K_LEFT else 1))
        elif taste in (pygame.K_UP, pygame.K_DOWN):
            self.fokus = (self.fokus+(-1 if taste==pygame.K_UP else 1))%3
        elif taste in (pygame.K_1,pygame.K_2,pygame.K_3):
            self._beginne(taste-pygame.K_1)
        elif taste in (pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_SPACE):
            self._beginne(self.fokus)
        elif taste == pygame.K_p:
            self.vorschau = not self.vorschau
        elif taste == pygame.K_c:
            self._kostuem()

    def _taste(self,r,text,farbe=GOLD,deaktiviert=False,primaer=False):
        d,b = self._d,self._b
        hover = self.app._hover(r) and not deaktiviert
        rand = _GRAU if deaktiviert else CYAN if hover else farbe
        _rahmen(b,r,rand,primaer or hover,deaktiviert)
        _fit(d,b,text,r.center,r.w-22,18,_GRAU if deaktiviert else WEISS,True)
        if primaer and not deaktiviert:
            _funke(b,r.x+13,r.centery,5,rand)
            _funke(b,r.right-13,r.centery,5,rand)

    def _portraet(self):
        d,b = self._d,self._b
        r = BINDUNG_PORTRAET
        _rahmen(b,r,self.farbe)
        bildr = pygame.Rect(r.x+9,r.y+9,r.w-18,r.h-112)
        # Die beiden neuen Ausdrücke sind absichtlich spezifisch für jede Figur.
        # Sie gehören zur erzählten Szene; außerhalb dieser zeigt das Bild nur
        # das gewählte Kostüm oder die freiwillige Vorschau des neuen Outfits.
        if self.szene is not None:
            zeilen = self.aktuelle_zeilen()
            # Die Mimik folgt der letzten Figurenzeile der sichtbaren Seite.
            # Gibt es nur Erzähler- oder Spielertext, gilt dessen eigene Regie.
            zeile = next((z for z in reversed(zeilen) if z.sprecher=="figur"),zeilen[-1])
            motiv = (f"bindung_{self.typ}.jpg" if zeile.ausdruck == -1 else
                     f"bindung_ausdruck_{self.typ}_{zeile.ausdruck}.jpg")
            dateien = [motiv,f"bindung_{self.typ}.jpg",f"aktion_{self.typ}.jpg"]
        elif self.vorschau:
            dateien = [f"bindung_{self.typ}.jpg", f"aktion_{self.typ}.jpg"]
        else:
            dateien = [kostuem_bilddatei(self.typ, aktives_kostuem(self.daten,self.typ), gross=True),
                       f"aktion_{self.typ}.jpg", f"figur_{self.typ}.jpg"]
        datei = next((name for name in dateien if d._originalbild(name) is not None), None)
        if datei is not None:
            grund = _bild_grund(d,datei,bildr.w,bildr.h)
            if grund is not None:
                b.blit(grund,bildr)
            bild = _bild_fit(d,datei,bildr.w,bildr.h)
            if bild is not None:
                b.blit(bild,bild.get_rect(center=bildr.center))
        else:
            d.portraet(b,bildr.inflate(-120,-30),self.typ,reduziert=True)
        pygame.draw.rect(b,self.farbe,bildr,1)
        for x,y in ((bildr.x+5,bildr.y+5),(bildr.right-6,bildr.y+5),
                    (bildr.x+5,bildr.bottom-6),(bildr.right-6,bildr.bottom-6)):
            _funke(b,x,y,6,self.farbe)
        if self.vorschau and self.szene is None:
            marke=pygame.Rect(bildr.x+9,bildr.y+9,184,30)
            _rahmen(b,marke,GOLD)
            _fit(d,b,self._l("Kostümvorschau","Outfit preview"),marke.center,marke.w-12,14,GOLD,True)
        _fit(d,b,self.name,(r.x+19,r.bottom-94),r.w-37,34,_GOLDLICHT)
        _fit(d,b,self.app.uebersetzung(f"figur.rolle.{self.typ}"),(r.x+22,r.bottom-52),r.w-41,19,self.farbe)
        ort=self._t(GEFAEHRTEN[self.typ].ort)
        _fit(d,b,ort,(r.x+22,r.bottom-25),r.w-41,15,_LEISE)

    def _uebersicht(self):
        d,b=self._d,self._b
        r=BINDUNG_KARTE
        stand=bindung_stufe(self.daten,self.typ)
        _rahmen(b,r,GOLD)
        _fit(d,b,self._l("Gemeinsame Momente","Shared moments"),(575,105),430,31,_GOLDLICHT)
        # Kein paralleles Rang-/XP-System – echte, einmalige Momente.
        status = (self._l("Eng vertraut","Deep trust") if stand==3 else
                  self._l("Vertrauen wächst","Trust growing") if stand==2 else
                  self._l("Bekanntschaft","Acquaintance") if stand==1 else
                  self._l("Erstes Kennenlernen","First meeting"))
        _fit(d,b,f"{stand}/3  ·  {status}",(914,145),310,17,self.farbe)
        _textblock(d,b,self._t(GEFAEHRTEN[self.typ].profil),pygame.Rect(576,143,327,44),16,_LEISE)
        for i,k in enumerate(BINDUNG_SZENE):
            status=begegnung_status(self.daten,self.typ,i)
            aktiv=status=="bereit"
            fertig=status=="abgeschlossen"
            deaktiviert=status=="gesperrt"
            hover=self.app._hover(k) and not deaktiviert
            rand=_GRAU if deaktiviert else _GRUEN if fertig else self.farbe
            _rahmen(b,k,CYAN if hover or self.fokus==i and not deaktiviert else rand,aktiv or hover,deaktiviert)
            mitte=(k.x+30,k.centery)
            pygame.draw.circle(b,rand,mitte,15,2)
            if fertig:
                x,y=mitte
                pygame.draw.lines(b,rand,False,((x-6,y),(x-2,y+5),(x+7,y-6)),3)
            else:
                d.text(b,str(i+1),mitte,17,rand,True)
            szene=GEFAEHRTEN[self.typ].begegnungen[i]
            _fit(d,b,self._t(szene.titel),(k.x+57,k.y+8),k.w-260,20,WEISS if not deaktiviert else _LEISE)
            if fertig:
                rechte = self._l("Erinnerung erleben","Revisit memory")
                if i==2 and self.typ in ROMANTIK_TYPEN:
                    rechte=self._l("Wahl erneut erleben","Revisit the choice")
            elif deaktiviert:
                rechte = self._l(f"Ab Level {begegnung_level(self.typ,i)}",f"From level {begegnung_level(self.typ,i)}")
            else:
                rechte=self._l("Begegnen","Meet now")
            _fit(d,b,rechte,(k.right-108,k.centery),195,15,rand,True)
            unter = (self._l("Abgeschlossen · wiederholbar", "Completed · replayable") if fertig else
                     self._l("Vorherige Momente + Level", "Previous moments + level") if deaktiviert else
                     self._l("Gemeinsam erleben", "Spend time together"))
            _fit(d,b,unter,(k.x+57,k.y+35),k.w-270,12,_LEISE)
        # Beziehungspfad ausdrücklich als optional anzeigen und bestehende
        # Aoi/Yuki-Story nicht durch eine Spielerromanze umschreiben.
        if stand == 3 and bindung_weg(self.daten,self.typ)=="romantik":
            pfad=self._l("Romantische Verabredung – freiwillig gewählt", "Romantic date – freely chosen")
            pfadfarbe=_ROSE
        elif stand==3 or self.typ not in ROMANTIK_TYPEN:
            pfad=self._l("Freundschaft", "Friendship")
            pfadfarbe=_GRUEN
        else:
            pfad=self._l("Freundschaft · später auf Wunsch eine Verabredung", "Friendship · an optional date later")
            pfadfarbe=_LEISE
        _fit(d,b,pfad,(577,392),645,17,pfadfarbe)
        pygame.draw.line(b,(86,125,158),(575,422),(1230,422),1)
        _fit(d,b,self._l("Individuelles Kostüm","Signature outfit"),(577,430),320,18,GOLD)
        _fit(d,b,self._t(GEFAEHRTEN[self.typ].kostuem),(577,457),430,25,WEISS)
        frei=kostuem_frei(self.daten,self.typ)
        aktiv=kostuem_aktiv(self.daten,self.typ)
        if aktiv:
            info=self._l("Angelegt","Equipped")
        elif frei:
            info=self._l("Freigeschaltet","Unlocked")
        else:
            info=self._l("Nach 2 Momenten","After 2 moments")
        _fit(d,b,info,(1122,471),205,16,_GRUEN if frei else _LEISE,True)
        self._taste(BINDUNG_VORSCHAU,self._l("Vorschau ausblenden (P)","Hide preview (P)") if self.vorschau else
                    self._l("Kostüm ansehen (P)","Preview outfit (P)"),self.farbe)
        self._taste(BINDUNG_KOSTUEM,self._l("Standardkleidung (C)","Standard outfit (C)") if aktiv else
                    self._l("Kostüm anlegen (C)","Equip outfit (C)"),GOLD,deaktiviert=not frei,primaer=frei and not aktiv)
        if self.status:
            # Die kleine Statusleiste ist ausschließlich Rückmeldung; sie liegt
            # innerhalb des Kartenrands und verdeckt keine Bedienflächen.
            _fit(d,b,self._t(self.status),(901,568),640,13,(255,151,151) if self.fehler else _GRUEN,True)

    def _dialogzeile(self, zeile, y):
        d,b=self._d,self._b
        if zeile.sprecher == "figur":
            name, farbe = self.name,self.farbe
            textfarbe = WEISS
        elif zeile.sprecher == "du":
            name, farbe = self._l("Du","You"),CYAN
            textfarbe = WEISS
        else:
            name, farbe = self._l("Astral Haven","Astral Haven"),_LEISE
            textfarbe = (213,228,239)
        _fit(d,b,name,(581,y),610,17,farbe)
        _textblock(d,b,self._t(zeile.text),pygame.Rect(581,y+27,637,98),22,textfarbe)

    def _dialog(self):
        d,b=self._d,self._b
        r=BINDUNG_KARTE
        szene=GEFAEHRTEN[self.typ].begegnungen[self.szene]
        replay=begegnung_status(self.daten,self.typ,self.szene)=="abgeschlossen"
        _rahmen(b,r,self.farbe)
        _fit(d,b,self._t(szene.titel),(576,110),650,30,_GOLDLICHT)
        if self.lesemodus:
            uebersicht=self._l("Album-Erinnerung · gespeicherte Wahl", "Album memory · saved choice")
        elif replay and self.szene==2 and self.typ in ROMANTIK_TYPEN:
            uebersicht=self._l("Erinnerung · Beziehungsauswahl ist änderbar",
                                "Memory · relationship choice can be changed")
        else:
            uebersicht=(self._l("Erinnerung","Memory") if replay else self._l("Begegnung","Encounter"))+f" {self.szene+1}/3"
        _fit(d,b,uebersicht,(578,151),499,15,_LEISE)
        self._taste(BINDUNG_VORHERIGE,self._l("Vorige Seite","Previous page"),self.farbe,
                    deaktiviert=self.abschnitt==0 and self.seite==0)
        pygame.draw.line(b,(105,163,193),(577,182),(1229,182),1)
        # Feiner Gesamtfortschritt, unabhängig von Beziehungsstufen und Save.
        teilseiten=tuple(self.seiten_anzahl(n) for n in range(3))
        gesamt=sum(teilseiten)
        nummer=sum(teilseiten[:self.abschnitt])+self.seite+1
        for i in range(gesamt):
            x1=578+i*649//gesamt
            x2=578+(i+1)*649//gesamt-5
            punkt=pygame.Rect(x1,190,x2-x1,6)
            pygame.draw.rect(b,self.farbe if i<nummer else (60,88,121),punkt,border_radius=3)
        seitenname=self._l(f"Seite {nummer} / {gesamt}",f"Page {nummer} / {gesamt}")
        if self.abschnitt==1:
            _fit(d,b,self.name,(581,220),640,23,self.farbe)
            _textblock(d,b,self._t(szene.dialog),pygame.Rect(581,262,642,128),26,WEISS)
            if self.lesemodus:
                _fit(d,b,self._l("Deine gespeicherte Antwort","Your saved answer"),(581,404),640,16,_GRUEN)
                karte=pygame.Rect(579,431,646,58)
                _rahmen(b,karte,_GRUEN)
                _fit(d,b,self._t(szene.fragen[self.antwort]),karte.center,karte.w-24,18,WEISS,True)
                _fit(d,b,seitenname,(581,524),410,15,_LEISE)
                self._taste(BINDUNG_WEITER,self._l("Weiter (Enter)","Continue (Enter)"),self.farbe,primaer=True)
            else:
                for i,r2 in enumerate(BINDUNG_ANTWORT):
                    self._taste(r2,f"{i+1}  ·  {self._t(szene.fragen[i])}",self.farbe,primaer=False)
                _fit(d,b,seitenname,(581,550),600,15,_LEISE)
            return
        for i,zeile in enumerate(self.aktuelle_zeilen()):
            self._dialogzeile(zeile,220+i*136)
        if len(self.aktuelle_zeilen())==2:
            pygame.draw.line(b,(70,117,151),(581,346),(1221,346),1)
        letzte=self.abschnitt==2 and self.seite+1>=teilseiten[2]
        if self.status:
            _textblock(d,b,self._t(self.status),pygame.Rect(581,510,425,50),15,(255,145,145) if self.fehler else _GRUEN)
        else:
            _fit(d,b,seitenname,(581,510),425,15,_LEISE)
            if letzte:
                if self.lesemodus:
                    hinweis=self._l("Erinnerung · keine Änderungen","Memory · no changes")
                elif not replay:
                    hinweis=self._l("Abschluss speichert den Moment.","Finishing saves the moment.")
                elif self.szene==2 and self.typ in ROMANTIK_TYPEN:
                    hinweis=self._l("Abschluss bestätigt deine jetzige Wahl.","Finishing confirms your present choice.")
                else:
                    hinweis=self._l("Erinnerung · kein neuer Fortschritt","Memory · no further progress")
                _fit(d,b,hinweis,(581,534),425,14,_LEISE)
        if letzte:
            beschriftung=(self._l("Zum Album (Enter)","To album (Enter)") if self.lesemodus and self.rueckkehr=="album"
                           else self._l("Abschließen (Enter)","Finish (Enter)"))
        else:
            beschriftung=self._l("Weiter (Enter)","Continue (Enter)")
        self._taste(BINDUNG_WEITER,beschriftung,GOLD if letzte else self.farbe,primaer=True)

    def zeichne(self):
        d,b=self._d,self._b
        b.fill(_NACHT)
        if not d.ausschnitt(b,"stadt.jpg",pygame.Rect(0,0,BREITE,HOEHE)):
            d.hintergrund(b,self.app.zeit,self.app.reduziert,"himmel")
        b.blit(_hintergrundschatten(BREITE,HOEHE),(0,0))
        if not self.app.reduziert:
            for i in range(20):
                x=round((i*121+19+self.app.zeit*(6+i%3))%BREITE)
                y=round((i*89+5-self.app.zeit*(3+i%2))%HOEHE)
                _funke(b,x,y,round(2+abs(math.sin(i+self.app.zeit*.9))),self.farbe if i%4==0 else _LEISE)
        _fit(d,b,self._l("Lebendige Bindungen","Living Bonds"),(29,19),840,36,_GOLDLICHT)
        _fit(d,b,self._l("Freundschaft, gemeinsame Momente und individuelle Kostüme",
                         "Friendship, shared moments and signature outfits"),(31,61),865,15,_LEISE)
        self._taste(BINDUNG_ZURUECK,self._l("Moment verlassen","Leave moment") if self.szene is not None else self._l("Zurück (Esc)","Back (Esc)"),GOLD)
        hover=self.app._hover(BINDUNG_SPRACHE)
        _rahmen(b,BINDUNG_SPRACHE,CYAN if hover else GOLD,hover)
        d.flagge(b,pygame.Rect(BINDUNG_SPRACHE.x+15,BINDUNG_SPRACHE.y+12,31,20),self.app.sprache.sprache)
        d.text(b,self.app.sprache.sprache.upper(),(BINDUNG_SPRACHE.x+81,BINDUNG_SPRACHE.centery),18,WEISS,True)
        self._portraet()
        if self.szene is None:
            self._uebersicht()
        else:
            self._dialog()
        for typ,r in enumerate(BINDUNG_HELDEN):
            aktiv=typ==self.typ
            farbe=FARBEN_FIGUREN[typ]
            _rahmen(b,r,GOLD if aktiv else farbe if self.app._hover(r) and self.szene is None else _GRAU,aktiv,self.szene is not None and not aktiv)
            p=pygame.Rect(r.x+9,r.y+13,72,72)
            d.portraet(b,p,typ,self.app.zeit,reduziert=self.app.reduziert)
            pygame.draw.rect(b,farbe,p,2,border_radius=4)
            _fit(d,b,self.app.uebersetzung(f"figur.{typ}"),(r.x+87,r.y+20),r.w-93,17,WEISS)
            stand=bindung_stufe(self.daten,typ)
            _fit(d,b,f"{stand}/3",(r.x+88,r.y+48),r.w-96,14,farbe)
            for i in range(3):
                pygame.draw.circle(b,farbe if i<stand else (72,94,122),(r.x+94+i*17,r.y+76),5,0 if i<stand else 1)
            if aktiv:
                _funke(b,r.centerx,r.y-1,8,GOLD)
