"""Räumliche, mehrlagige Bühne für Astral Haven.

Die zentrale Insel ist die ruhende Bezugsfläche, sodass alle vorhandenen
Gebäude-, Gefährten- und Navigations-Klickbereiche exakt gültig bleiben.
Der virtuelle Blickpunkt bewegt die Himmelskulisse und die Vordergrund-
wolken aufgrund ihrer unterschiedlichen Tiefen in entgegengesetzte
Richtungen. Der Renderer arbeitet in logischen Pixeln, unabhängig von
Fenstergröße, Auflösungsfaktor und Bildwiederholrate.
"""
from dataclasses import dataclass
import math
from functools import lru_cache

import pygame

from spiel.darstellung import BREITE, HOEHE
from spiel.havenatmosphaere import HavenAtmosphaere, lichtschein, himmel_zeichnen

# Die bestehende sechs Grundstücke umfassende Insel hat diese
# Referenzfläche. Die freigestellte Ebene benutzt das gleiche Koordinatensystem.
INSEL_REFERENZ = pygame.Rect(0, 70, BREITE, HOEHE-70)
# Im Gegensatz zum alten Vollbild-Haven ist die Insel jetzt freischwebend.
# 960 × 540 bewahrt das ursprüngliche 16:9 der Illustration.
INSEL_BEREICH = pygame.Rect(160, 90, 960, 540)
INSEL_X = INSEL_BEREICH.w / INSEL_REFERENZ.w
INSEL_Y = INSEL_BEREICH.h / INSEL_REFERENZ.h


def insel_punkt(x, y):
    """Überführt die Original-Anker in die aktuelle, stabile Spielbühne."""
    return (INSEL_BEREICH.x + round((x-INSEL_REFERENZ.x)*INSEL_X),
            INSEL_BEREICH.y + round((y-INSEL_REFERENZ.y)*INSEL_Y))


def insel_rechteck(r):
    """Dieselbe Geometrie für Sprites, Hover und echte Klickflächen."""
    x,y=insel_punkt(r.x,r.y)
    rechts,unten=insel_punkt(r.right,r.bottom)
    return pygame.Rect(x,y,rechts-x,unten-y)
HIMMEL_DATEI = "haven_tiefe_himmel.png"
INSEL_DATEI = "haven_tiefe_insel.png"
WOLKEN_DATEI = "haven_tiefe_wolken.png"

@dataclass
class HavenKamera:
    """Sanfte zeitbasierte Nachführung des Mauszeigers ohne Klickverschiebung."""
    x: float = 0.
    y: float = 0.
    letzte_zeit: float | None = None

    def aktualisieren(self, zeit: float, maus: tuple[int, int], bewegt: bool):
        zeit = max(0., zeit)
        if not bewegt:
            self.x = self.y = 0.
            self.letzte_zeit = None
            return self.x, self.y
        # Kamerafahrten richten sich nach dem relativen Mausort. Springende
        # Zeit (z. B. Rückkehr aus einer Partie) lässt den Blick nicht springen.
        if self.letzte_zeit is None or zeit < self.letzte_zeit:
            delta = 0.
        else:
            delta = min(.12, zeit - self.letzte_zeit)
        self.letzte_zeit = zeit
        mx = max(-1., min(1., (maus[0]-BREITE/2)/(BREITE/2)))
        my = max(-1., min(1., (maus[1]-HOEHE/2)/(HOEHE/2)))
        ziel_x = 25. * mx
        ziel_y = 13. * my
        faktor = 1.-math.exp(-delta*3.0)
        self.x += (ziel_x-self.x)*faktor
        self.y += (ziel_y-self.y)*faktor
        return self.x, self.y


def ebenen_positionen(x: float, y: float, zeit: float, bewegt: bool):
    """Echte disjunkte Tiefen: entfernt, ruhender Spielboden und nah.

    Die weiträumigere Vordergrundverschiebung gegenüber dem Himmel und die
    unabhängigen Driftgeschwindigkeiten machen den räumlichen Effekt sichtbar,
    ohne die logischen Buttonpositionen zu verändern.
    """
    if not bewegt:
        x = y = zeit = 0.
        drift_x = drift_y = wolken_x = wolken_y = 0.
    else:
        drift_x = 8.*math.sin(zeit*.095)
        drift_y = 3.*math.sin(zeit*.13)
        wolken_x = 13.*math.sin(zeit*.17 + .2)
        wolken_y = 6.*math.sin(zeit*.21)
    # Opaque Himmelsszene mit ausreichendem Overscan: kein schwarzer Rand.
    himmel = (-52+round(x*.8+drift_x), -33+round(y*.65+drift_y))
    insel = INSEL_BEREICH.topleft
    wolken = (-48-round(x*1.6)+round(wolken_x), -24-round(y*1.5)+round(wolken_y))
    return himmel, insel, wolken


@lru_cache(maxsize=3)
def _effektflaeche(breite, hoehe):
    return pygame.Surface((breite, hoehe), pygame.SRCALPHA)


@lru_cache(maxsize=1)
def _wasser_strahl():
    """Kleine weiche Lichtspur; ein Cache statt neuer Sprites pro Tropfen."""
    s = pygame.Surface((9, 41), pygame.SRCALPHA)
    for i in range(41):
        alpha = round(80*math.sin(math.pi*i/40)**1.4)
        pygame.draw.line(s, (192,250,255,alpha//3),(2,i),(6,i))
        pygame.draw.line(s, (218,254,255,alpha),(4,i),(4,i))
    return s


# Koordinaten der gemalten Wasserabstürze an der originalen Insel. Fünf
# ausgewählte Ströme – in der Mitte bleiben die Grundstücke frei.
_WASSERFAELLE = ((107,245,21,111), (1189,259,22,92),
                 (397,608,34,106), (729,611,31,104), (875,594,31,120))


def wasser_zeichnen(b, atmos: HavenAtmosphaere):
    """Mehrere beleuchtete Strömungen und aufsteigender Gischtnebel.

    Keine gleichförmigen langen Strichregen: jedes Wasserband hat eigene
    Breite, Zeitphase und Geschwindigkeit. Die Pinselstruktur des Gemäldes
    bleibt sichtbar.
    """
    if not atmos.bewegung:
        return
    t = atmos.zeit
    spur = _wasser_strahl()
    # Nur die tatsächlich von den fünf Kaskaden belegte Fläche
    # wird neu gefüllt und alpha-geblittet; keine Vollbildpartikelschicht.
    rahmen=pygame.Rect(211,198,875,429)
    s = _effektflaeche(*rahmen.size)
    s.fill((0,0,0,0))
    staerke = .40 + .60*(1-atmos.nacht)
    for j,(x,y,breite,hoehe) in enumerate(_WASSERFAELLE):
        x,y=insel_punkt(x,y)
        breite,hoehe=max(1,round(breite*INSEL_X)),max(1,round(hoehe*INSEL_Y))
        # Lichtspuren fallen mit leicht variierenden Geschwindigkeiten
        # entlang der im Bild gemalten Wasserkaskaden.
        for i in range(8):
            phase = (t*(.68+.12*(i%3)) + i*.147 + j*.167)%1.
            xx = round(x+(i*19 % breite)-breite/2 + math.sin(phase*2+i)*1.5)
            yy = round(y + phase*hoehe)
            alpha = round((.55+.45*math.sin(phase*math.pi))*staerke*165)
            spur.set_alpha(alpha)
            s.blit(spur,(xx-4-rahmen.x, yy-19-rahmen.y))
        for i in range(7):
            phase = (t*.47 + i*.149 + j*.367)%1
            xx = round(x+math.sin(i*1.4+t*.6)*breite*.55*phase)
            yy = round(y+hoehe-13+19*phase)
            radius=1+(i%3==0)
            alpha=round(96*math.sin(math.pi*phase)*staerke)
            pygame.draw.circle(s,(194,248,255,alpha),(xx-rahmen.x,yy-rahmen.y),radius)
    b.blit(s,rahmen.topleft)


def astrallicht_zeichnen(b, atmos: HavenAtmosphaere):
    """Der Kristall in der Stadtmitte leuchtet sanft aus seiner Fassung.

    Eine Handvoll tiefengestaffelter Lichtfunken steigt aus der Fontäne;
    die vorhandenen, klickbaren Bewohner werden danach darüber gezeichnet.
    """
    if not atmos.bewegung:
        return
    t = atmos.zeit
    staerke = .15 + .24*atmos.nacht + .04*math.sin(t*1.4)
    lichtschein(b,(89,231,255),insel_punkt(639,321),(49,49),staerke)
    # Nicht nur die zentrale Fontäne: die auf den Originalklippen gemalten
    # Kristalladern nehmen nachts etwas eigenes Licht an. Kein greller Flash.
    for i,(x,y) in enumerate(((284,616),(1026,324),(1147,594),(832,176),(128,313))):
        licht=staerke*(.30+.7*atmos.nacht)*(.84+.16*math.sin(t*.75+i*.81))
        lichtschein(b,(85,218,255),insel_punkt(x,y),(25,32),licht)
    rahmen=pygame.Rect(568,220,147,145)
    s = _effektflaeche(*rahmen.size); s.fill((0,0,0,0))
    for j in range(14):
        phase = (t*(.14+.027*(j%3))+j*.071)%1
        radius = 15 + phase*46
        x=round(640+math.cos(j*2.39+t*(.4+j%4*.06))*radius)
        y=round(346-phase*85 + math.sin(j*2.1+t*.3)*12)
        al=round((.50+.50*atmos.nacht)*math.sin(phase*math.pi)*155)
        groesse = 2 if j%5==0 else 1
        xx,yy=insel_punkt(x,y)
        pygame.draw.circle(s,(164,249,255,al),(xx-rahmen.x,yy-rahmen.y),groesse)
    b.blit(s,rahmen.topleft)


@lru_cache(maxsize=12)
def _lichtton(bild, ton):
    """Färbt jede Tiefenlage, behält die ursprüngliche PNG-Transparenz.

    Tages- und Nachtphasen haben überwiegend konstantes Licht. Ein kleiner
    begrenzter Cache vermeidet die gleiche Farbtransformation pro Frame.
    """
    if ton == (255,255,255):
        return bild
    arbeit=bild.copy()
    arbeit.fill(ton,special_flags=pygame.BLEND_RGB_MULT)
    return arbeit


def zeichne_tiefenbuehne(a, atmos: HavenAtmosphaere) -> bool:
    """Drei Original-Bildebenen; optional auch ohne die Wolkenebene.

    Für fehlende oder beschädigte notwendige Assets übernimmt der Aufrufer
    den sicheren Original-Hintergrund. Die Spielwelt wird nicht verändert.
    """
    d,b=a.darstellung,a.zeichenflaeche
    himmel=d._bildgroesse(HIMMEL_DATEI,BREITE+104,HOEHE+66)
    insel=d._bildgroesse(INSEL_DATEI,*INSEL_BEREICH.size)
    if himmel is None or insel is None:
        return False
    wolken=d._bildgroesse(WOLKEN_DATEI,BREITE+96,HOEHE+48)
    if not hasattr(a,"_haven_kamera"):
        a._haven_kamera=HavenKamera()
    x,y=a._haven_kamera.aktualisieren(atmos.zeit,a.maus,atmos.bewegung)
    positionen=ebenen_positionen(x,y,atmos.zeit,atmos.bewegung)
    # Der Himmel wird immer deckend gezeichnet (auch bei Alpha-Rundung
    # durch die pygame-Skalierung). Kein Bildaufbau auf alten Pixeln.
    himmel.set_alpha(None)
    # Durch begrenzte Zweier-Schritte im RGB-Wert (maximal 1 von 255
    # Abweichung) werden nahezu identische Übergangsbilder wiederverwendet.
    # So entfallen teure Vollbild-Multiplikationen bei konstantem Licht.
    ton=tuple(min(255,((wert+1)//2)*2) for wert in atmos.ton)
    himmelbild=_lichtton(himmel,ton)
    himmelbild.set_alpha(None)
    b.blit(himmelbild,positionen[0])
    # Himmelskörper und Sternenglanz liegen räumlich HINTER der Insel.
    himmel_zeichnen(b,atmos,faerben=False)
    # Lokaler Import wegen gemeinsam genutzter Inselgeometrie.
    from spiel.havenleben import himmelschiff_zeichnen, insel_leben_zeichnen, stadtluftschiff_zeichnen
    from spiel.haven_bevoelkerung import himmelsverkehr_zeichnen, hafenverkehr_zeichnen
    himmelsverkehr_zeichnen(d,b,atmos)
    himmelschiff_zeichnen(d,b,atmos)
    b.blit(_lichtton(insel,ton),positionen[1])
    insel_leben_zeichnen(b,atmos)
    stadtluftschiff_zeichnen(d,b,atmos)
    hafenverkehr_zeichnen(d,b,atmos)
    if wolken is not None:
        # Transparente Wolken bleiben vor den Klippen, aber hinter der
        # interaktiven Stadt und dem HUD. Keine Einblicke in Hitbox-Logik.
        farbig=_lichtton(wolken,ton)
        farbig.set_alpha(104)
        b.blit(farbig,positionen[2])
        farbig.set_alpha(255)
    return True
