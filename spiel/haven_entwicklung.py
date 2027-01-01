"""Lebendiger Stadtausbau, besondere Besucher und sichtbare Kapitelspuren.

Alle Effekte sind rein kosmetisch. Weder ein Besuch noch dessen Gespräch
verändert Münzen, Ressourcen, Bindungswerte oder abgeschlossene Level.
Die bestehenden sechs Bauplätze und alle Klickflächen bleiben erhalten.
"""
from dataclasses import dataclass
from functools import lru_cache
import math

import pygame

from spiel.darstellung import GOLD, WEISS
from spiel.havenatmosphaere import lichtschein
from spiel.haven_bevoelkerung import (
    BEWOHNER_DATEI, VERKEHR_DATEI, _sprite, _ton, _schatten,
)

ALLTAG_DATEI = "haven_gebaeude_alltag.png"

# Kleinere, im bestehenden Stadtgrundriss abgestimmte Vorplatz-Anker.
# Personen stehen am Boden, neben den Fassaden, nicht auf den Namensschildern.
_ALLTAG_SEITEN = (-1, 1, 1, -1, -1, 1)
_ALLTAG_FARBEN = ((255, 202, 105), (110, 255, 211), (255, 173, 65),
                 (210, 190, 255), (255, 222, 133), (117, 230, 255))


@lru_cache(maxsize=6)
def _alltag_original(d, index):
    atlas = d._originalbild(ALLTAG_DATEI)
    if atlas is None or atlas.get_width() < 90 or atlas.get_height() < 60:
        return None
    w, h = atlas.get_size()
    s, z = index % 3, index // 3
    x1, x2 = round(w * s / 3), round(w * (s + 1) / 3)
    y1, y2 = round(h * z / 2), round(h * (z + 1) / 2)
    kachel = atlas.subsurface((x1, y1, x2 - x1, y2 - y1))
    rect = kachel.get_bounding_rect(min_alpha=96)
    if rect.width < 5 or rect.height < 5:
        return None
    return kachel.subsurface(rect).copy()


@lru_cache(maxsize=160)
def _alltag_sprite(d, index, hoehe, ton, gespiegelt=False):
    """Transparente Originalillustration für jede Berufsrolle, gecacht."""
    bild = _alltag_original(d, index)
    if bild is None:
        return None
    w, h = bild.get_size()
    neu = pygame.transform.smoothscale(bild, (max(1, round(w * hoehe / h)), hoehe))
    if gespiegelt:
        neu = pygame.transform.flip(neu, True, False)
    if ton != (255, 255, 255):
        neu.fill(ton, special_flags=pygame.BLEND_RGB_MULT)
    return neu


def _bodenfigur(b, bild, x, y):
    if bild is None:
        return
    schatten = _schatten(max(10, round(bild.get_width() * .65)))
    b.blit(schatten, schatten.get_rect(center=(round(x), round(y))))
    b.blit(bild, bild.get_rect(midbottom=(round(x), round(y))))


def _bewohner(d, b, typ, x, y, atmos, zeit, nach_links=False, hoehe=31):
    pose = 0 if not atmos.bewegung else int(zeit * 4.5) % 4
    bild = _sprite(d, BEWOHNER_DATEI, typ * 4 + pose, hoehe, nach_links, _ton(atmos))
    _bodenfigur(b, bild, x, y)


def _stern(b, x, y, radius, farbe):
    x, y = round(x), round(y)
    punkte = [(x, y-radius), (x+max(1,radius//3), y-1),
              (x+radius, y), (x+1, y+max(1,radius//3)),
              (x, y+radius), (x-1, y+1),
              (x-radius, y), (x-1, y-1)]
    pygame.draw.polygon(b, farbe, punkte)


def _bannerpfosten(b, x, y, farbe, atmos, hoehe=29):
    """Kleine nicht interaktive Standarte, fest auf dem Pflaster verankert."""
    x, y = round(x), round(y)
    pygame.draw.ellipse(b, (50, 54, 60), (x-4, y-3, 10, 4))
    pygame.draw.line(b, (100, 72, 43), (x, y), (x, y-hoehe), 2)
    pygame.draw.circle(b, GOLD, (x, y-hoehe), 2)
    wind = round(3*math.sin(atmos.zeit*1.35+x*.1)) if atmos.bewegung else 0
    pygame.draw.polygon(b, (56, 49, 88),
                        [(x+1, y-hoehe+3), (x+13+wind, y-hoehe+4),
                         (x+10+wind, y-hoehe+14), (x+1, y-hoehe+11)])
    pygame.draw.lines(b, farbe, False,
                      [(x+1, y-hoehe+3), (x+13+wind, y-hoehe+4),
                       (x+10+wind, y-hoehe+14), (x+1, y-hoehe+11)], 1)
    _stern(b, x+5+wind//2, y-hoehe+8, 3, farbe)


def _laterne(b, x, y, atmos, farbe=(255, 205, 109)):
    """Nicht schwebende kleine Gartenleuchte samt Lichtschein."""
    x, y = round(x), round(y)
    pygame.draw.ellipse(b, (63, 54, 54), (x-4, y-2, 9, 3))
    pygame.draw.line(b, (92, 60, 53), (x,y), (x,y-14), 2)
    pygame.draw.rect(b, (100,65,41), (x-4,y-15,9,10), border_radius=2)
    pygame.draw.rect(b, farbe, (x-2,y-13,5,6), border_radius=2)
    pygame.draw.polygon(b, (148,105,67), [(x-5,y-15),(x,y-18),(x+5,y-15)])
    if atmos.nacht > .1:
        lichtschein(b, farbe, (x,y-10), (14,13), .46+atmos.nacht*.42)


def gebaeude_alltag_zeichnen(d,b,index,stufe,x,y,atmos):
    """Jedes gebaute Haus bekommt Berufsalltag; mehr Ausbau, mehr Leben.

    Stufe 1: ein lokaler Beruf mit Arbeitsrequisit. Stufe 2: Besucher und
    individuelle Tätigkeit. Stufe 3: sichtbarer zusätzlicher Stadtstandard
    oder Gartenlicht. Bauplätze ohne Ausbau bleiben unbesetzt.
    """
    if not 0 <= index < 6 or stufe not in (1, 2, 3):
        return
    links = _ALLTAG_SEITEN[index]
    # Alle Elemente liegen vor der jeweiligen Gebäudefassade. Das
    # Namensschild beginnt erst unterhalb y.
    px, py = round(x+links*48), round(y-7)
    ton = _ton(atmos, .38)
    bild = _alltag_sprite(d,index,34+stufe*4,ton,links<0)
    if bild is None:
        bild = _sprite(d,BEWOHNER_DATEI,(index%3)*4+3,34,links<0,ton)
    _bodenfigur(b,bild,px,py)

    # Mit dem Ausbau steigt der Besucherverkehr sichtbar, nicht nur die
    # Anzahl der vorhandenen Gebäude-Funken.
    if stufe >= 2:
        t = atmos.zeit+index*2.7
        bewegung = math.sin(t*.8)*4. if atmos.bewegung else 0.
        _bewohner(d,b,(index+1)%3,x-links*(51+bewegung),y-6,atmos,
                 t,nach_links=links<0,hoehe=28)
        ex,ey = px-links*8,py-15
        farbe = _ALLTAG_FARBEN[index]
        # Rollenabhängige Miniaktivität am Arbeitsplatz.
        if index == 2:
            for j in range(3 if stufe==2 else 5):
                p = (t*1.1+j*.21)%1. if atmos.bewegung else .3+j*.12
                xp = round(ex+(j-2)*3*p)
                yp = round(ey-16*p)
                pygame.draw.circle(b,farbe,(xp,yp),1)
        elif index in (1,5):
            farbe = _ALLTAG_FARBEN[index]
            for j in range(3 if stufe==2 else 4):
                winkel=t*1.3+j*2.09 if atmos.bewegung else j*2.09
                xp=ex+round(math.cos(winkel)*8);yp=ey-4+round(math.sin(winkel)*5)
                _stern(b,xp,yp,2,farbe)
            lichtschein(b,farbe,(ex,ey-4),(13,10),.3)
        elif index == 3:
            _stern(b,ex,ey-8+round(2*math.sin(t)) if atmos.bewegung else ey-8,3,farbe)
        elif index == 4:
            lichtschein(b,farbe,(ex,ey),(12,9),.43)
        else:
            _stern(b,ex,ey-10,3,farbe)
    if stufe == 3:
        if index in (0,2,5):
            _bannerpfosten(b,x-links*67,y-3,_ALLTAG_FARBEN[index],atmos,23)
        else:
            _laterne(b,x-links*66,y-3,atmos,_ALLTAG_FARBEN[index])


# Das Öffnen eines Levels im Entwicklermenü ist kein Sieg. Nur tatsächlich
# bestandene Bosskapitel bauen diese sichtbaren Wegmarken auf.
KAPITEL_BOSSE = (4,8,12,16,20)


def kapitelspuren(daten):
    abgeschlossen = daten.get("abgeschlossen", ())
    if not isinstance(abgeschlossen, (list, tuple, set)):
        return ()
    return tuple(n for n in KAPITEL_BOSSE if n in abgeschlossen)


_KAPITEL_BOTSCHAFTEN = {
    0: ("Der Hafen wartet auf die erste sichere Verbindung zur Außenwelt.",
        "The harbour awaits its first safe connection to the world beyond."),
    4: ("Die erste Brücke bringt neue Wege und neue Gäste nach Haven.",
        "The first bridge brings new paths and new guests to Haven."),
    8: ("Kleine Lichter erinnern uns an den Weg durch den Wald.",
        "Little lights remind us of the path through the forest."),
    12: ("Erinnerungen aus fernen Hallen finden hier ein neues Zuhause.",
         "Memories from distant halls find a new home here."),
    16: ("Die Banner erinnern daran, einander zu vertrauen.",
         "The banners remind us to trust one another."),
    20: ("Zwei Laternen halten das Licht für alle Heimkehrenden wach.",
         "Two lanterns keep the light alive for everyone returning home."),
}


def _kapitel_zeichnen(d,b,atmos,daten):
    spuren=kapitelspuren(daten)
    if 4 in spuren:
        # Eine neue Reisende hat den unteren Marktpfad erreicht.
        _bewohner(d,b,1,307+round(5*math.sin(atmos.zeit*.4)) if atmos.bewegung else 307,
                 453,atmos,atmos.zeit,hoehe=27)
    if 8 in spuren:
        # Sichere Wegbeleuchtung an den unteren Brückenschultern.
        _laterne(b,538,484,atmos)
        _laterne(b,742,484,atmos)
    if 12 in spuren:
        # Besuch einer Gelehrten auf der breiten westlichen Treppe.
        _bewohner(d,b,2,514,281,atmos,atmos.zeit+2.7,hoehe=27)
    if 16 in spuren:
        _bannerpfosten(b,565,278,(130,230,253),atmos)
        _bannerpfosten(b,713,278,(212,182,255),atmos)
    if 20 in spuren:
        # Die beiden Lichter tragen das Abschlussmotiv der Geschichte weiter.
        _laterne(b,605,529,atmos,(244,183,120))
        _laterne(b,675,529,atmos,(130,220,255))
        if atmos.bewegung:
            for j in range(5):
                t=atmos.zeit*.65+j*1.2
                _stern(b,640+round(27*math.sin(t)),502+round(12*math.cos(t)),2,GOLD)


@dataclass(frozen=True)
class Stadtbesuch:
    titel: tuple[str,str]
    gast: tuple[str,str]
    zeilen: tuple[tuple[str,str],tuple[str,str]]
    boss: int
    farbe: tuple[int,int,int]


BESUCHE = (
    Stadtbesuch(("Besuch: reisender Markt","Visit: wandering market"),
                 ("Reisende Händlerin","Traveling merchant"),
                 (("Ich folge den Himmelswegen und bringe den Duft fremder Obstgärten mit. Heute möchte ich meine Geschichten mit den Bewohnern teilen.",
                   "I follow the skyways and carry the scent of faraway orchards. Today I'd like to share my stories with the people of Haven."),
                  ("Ein freundliches Wort ist das schönste Souvenir. Vielleicht führt mich der Wind eines Tages wieder hierher.",
                   "A friendly word is the finest souvenir. Perhaps the wind will bring me here again someday.")),
                 0,(255,205,121)),
    Stadtbesuch(("Besuch: Sternengelehrte","Visit: star scholar"),
                 ("Gelehrter der Himmelsakademie","Visiting star scholar"),
                 (("Die erste Brücke hat sich herumgesprochen. Ich bin gekommen, um zu erfahren, wie ihr die Astralkraft miteinander verbindet.",
                   "Word of the first bridge has spread. I've come to learn how you weave your astral powers together."),
                  ("Eine neue Erkenntnis beginnt oft mit einer Frage. Ich denke, Haven hat viele Antworten, die in keinem Lehrbuch stehen.",
                   "New discoveries often begin with a question. I think Haven has answers that never made it into a textbook.")),
                 4,(142,228,255)),
    Stadtbesuch(("Besuch: Himmelsfähre","Visit: sky ferry"),
                 ("Fährkapitän","Ferry captain"),
                 (("Der Wind hat gedreht. Unsere Fähre macht heute einen kurzen Halt an eurer Insel. Der Blick auf den Wasserfall ist wunderschön.",
                   "The wind has changed. Our ferry is stopping briefly at your island today. The view of the waterfall is beautiful."),
                  ("Wir nehmen keine Fracht auf – nur eine Erinnerung an dieses Licht. Bis wir uns wiedersehen, möge euch der Himmel freundlich sein.",
                   "We won't take on cargo, only a memory of this light. Until we meet again, may the skies be kind to you.")),
                 0,(237,208,142)),
    Stadtbesuch(("Besuch: kleine Feier","Visit: village celebration"),
                 ("Festgäste","Festival guests"),
                 (("Die Lichter haben uns zusammengeführt. Wir stellen ein paar Laternen auf und feiern heute, wie weit Haven bereits gekommen ist.",
                   "The lights brought us together. Let's set out a few lanterns and celebrate how far Haven has come."),
                  ("Keine großen Reden, kein Wettbewerb. Nur Musik aus der Ferne, warme Lichter und ein Augenblick, den wir miteinander teilen.",
                   "No big speeches, no contest. Just music from afar, warm lights, and a moment we can share.")),
                 8,(255,161,185)),
    Stadtbesuch(("Besuch: Sternenbogen","Visit: astral arc"),
                 ("Eine seltene Himmelserscheinung","A rare celestial sight"),
                 (("Über Haven sammeln sich kleine Astralfunken zu einem geschwungenen Sternenbogen. Selbst die Gelehrten halten kurz inne.",
                   "Tiny astral sparks gather into an arch above Haven. Even the scholars pause for a moment."),
                  ("Das Schauspiel vergeht, seine Erinnerung bleibt. Manchmal ist es genug, gemeinsam nach oben zu sehen.",
                   "The sight will fade, but the memory remains. Sometimes looking up together is enough.")),
                 12,(164,223,255)),
)

# Freier Streifen zwischen Stadtbezeichnung und dem vorhandenen Gruppenbanner.
BESUCH_TASTE = pygame.Rect(186,89,244,19)
BESUCH_FENSTER = pygame.Rect(278,155,724,404)
BESUCH_SCHLIESSEN = pygame.Rect(950,168,34,30)
BESUCH_WEITER = pygame.Rect(790,500,191,40)
BESUCH_ZURUECK = pygame.Rect(298,500,139,40)
BESUCH_ERSTE_RUHE = 12.
BESUCH_RUHE = 27.
BESUCH_DAUER = 26.


def _sternbogen(b,x,y,atmos,zeit,groesse=1.):
    # Lokaler transparenter Effekt über der Inselkante, kein Vollbild-Layer.
    farben=((120,224,255),(196,168,255),(255,224,154))
    for j in range(12):
        t = (j/11)*math.pi
        bewegte_phase = zeit*.5 + j if atmos.bewegung else j
        px = x+round(math.cos(t)*68*groesse)
        py = y-round(math.sin(t)*23*groesse)
        farbe=farben[j%3]
        r=round((2.2+.65*math.sin(bewegte_phase))*groesse)
        lichtschein(b,farbe,(px,py),(max(8,round(10*groesse)),max(8,round(10*groesse))),.55)
        _stern(b,px,py,max(2,r),farbe)


def _besuch_welt(d,b,atmos,index,zeit):
    ton=_ton(atmos,.4)
    if index == 0:
        bild=_alltag_sprite(d,4,43,ton)
        if bild is None:
            bild=_sprite(d,BEWOHNER_DATEI,5,37,False,ton)
        _bodenfigur(b,bild,307,431)
    elif index == 1:
        bild=_alltag_sprite(d,5,43,ton,True)
        if bild is None:
            bild=_sprite(d,BEWOHNER_DATEI,9,35,True,ton)
        _bodenfigur(b,bild,444,271)
        lichtschein(b,(142,228,255),(454,245),(12,14),.45)
    elif index == 2:
        # Eine eigene Besucherroute: Anflug von rechts, Aufenthalt am
        # unteren rechten Hafen, Abreise. Nicht die übliche Lastenfähre.
        t=zeit if atmos.bewegung else 11.
        auf= min(1.,max(0.,t/6.))
        aus= min(1.,max(0.,(t-20.)/6.))
        ein=auf*auf*(3-2*auf)
        weg=aus*aus*(3-2*aus)
        x=1260.-260*ein+260*weg
        y=505.+12*ein-12*weg
        if atmos.bewegung:
            y+=2*math.sin(t*1.2)
        bild=_sprite(d,VERKEHR_DATEI,4+int(t*.75)%2,100,False,ton)
        if bild is not None:
            b.blit(bild,bild.get_rect(center=(round(x),round(y))))
    elif index == 3:
        # Kurze Feier am vorderen Rathausplatz, im Gegensatz zum
        # permanenten Ausbau mit zusätzlichen Gästefiguren und zwei Lichtern.
        for j in range(2):
            x=592+j*85+round(math.sin(zeit*1.3+j)*3) if atmos.bewegung else 592+j*85
            _bewohner(d,b,j,x,282,atmos,zeit+j,hoehe=31)
        _laterne(b,570,274,atmos,(255,161,185))
        _laterne(b,705,274,atmos,(255,205,121))
    else:
        _sternbogen(b,817,140,atmos,zeit)


class HavenEntwicklung:
    """Optionales Besuchssystem; die Uhr läuft nur in der freien Stadt."""

    def __init__(self,a):
        self.a=a
        self.reset()

    def reset(self):
        self._aktiv=None
        self._zeit=0.
        self._naechster=0
        self._erstmals=True
        self._seite=None

    @property
    def aktiv(self):
        return self._aktiv

    @property
    def modal(self):
        return self._seite is not None

    @property
    def zeit(self):
        return self._zeit

    def verfuegbar(self):
        spuren=kapitelspuren(self.a.speicherung.daten)
        return tuple(i for i,b in enumerate(BESUCHE) if b.boss==0 or b.boss in spuren)

    def _andere_modal(self):
        a=self.a
        return (getattr(a,"_haven_fahrt",None) is not None
                or getattr(a,"abbruch_bestaetigen",False)
                or getattr(a,"kauf_auswahl",None) is not None
                or any(getattr(getattr(a,modul,None),"modal",False)
                       for modul in ("haven_interaktion","haven_ereignisse","haven_begegnungen")))

    def _menue_frei(self):
        return self.a.screen=="menue" and not self._andere_modal()

    def _waehlen(self,verfuegbar):
        for versatz in range(len(BESUCHE)):
            i=(self._naechster+versatz)%len(BESUCHE)
            if i in verfuegbar:
                self._naechster=(i+1)%len(BESUCHE)
                return i
        return None

    def update(self,delta):
        if (self.a.screen not in ("menue","rundgang") or self.modal
                or self._andere_modal() or not math.isfinite(delta) or delta<=0):
            return
        verfuegbar=self.verfuegbar()
        if self.aktiv is not None and self.aktiv not in verfuegbar:
            self._aktiv=None
            self._zeit=0.
        if not verfuegbar:
            return
        if self.a.reduziert:
            # Statischer Besuch bleibt erreichbar, auch wenn keine Bewegung
            # gewünscht ist. Die Auswahl wird nach dem Erscheinen eingefroren.
            if self._aktiv is None:
                grenze=BESUCH_ERSTE_RUHE if self._erstmals else BESUCH_RUHE
                self._zeit=min(grenze,self._zeit+delta)
                if self._zeit>=grenze:
                    self._aktiv=self._waehlen(verfuegbar)
                    self._erstmals=False
                    self._zeit=0.
            return
        # Auch eine übergroße Zeitscheibe bleibt in wenigen Schleifendurchläufen
        # handhabbar. Vollständige Rotationen ergeben dieselbe Auswahl.
        runde=len(verfuegbar)*(BESUCH_RUHE+BESUCH_DAUER)
        if delta>2*runde:
            delta=runde+delta%runde
        while delta>0.:
            grenze=(BESUCH_DAUER if self._aktiv is not None else
                    BESUCH_ERSTE_RUHE if self._erstmals else BESUCH_RUHE)
            rest=max(0.,grenze-self._zeit)
            if delta<rest:
                self._zeit+=delta
                return
            delta-=rest
            self._zeit=0.
            self._erstmals=False
            self._aktiv=(self._waehlen(verfuegbar) if self._aktiv is None else None)

    def lokal(self,de,en):
        return de if self.a.sprache.sprache=="de" else en

    def _oeffnen(self):
        if self.aktiv is not None and self._menue_frei():
            self._seite=0
            return True
        return False

    def _weiter(self):
        self._seite=1 if self._seite==0 else None

    def taste(self,taste):
        if not self._menue_frei():
            return False
        if self.modal:
            if taste in (pygame.K_ESCAPE,pygame.K_v):
                self._seite=None
            elif taste==pygame.K_LEFT:
                self._seite=0
            elif taste in (pygame.K_RETURN,pygame.K_RIGHT,pygame.K_SPACE,pygame.K_KP_ENTER):
                self._weiter()
            return True
        if taste==pygame.K_v:
            return self._oeffnen()
        return False

    def klick(self,maus):
        if not self._menue_frei():
            return False
        if self.modal:
            if BESUCH_SCHLIESSEN.collidepoint(maus):
                self._seite=None
            elif BESUCH_ZURUECK.collidepoint(maus):
                self._seite=0
            elif BESUCH_WEITER.collidepoint(maus):
                self._weiter()
            return True
        if BESUCH_TASTE.collidepoint(maus):
            return self._oeffnen()
        return False

    def welt_zeichnen(self,d,b,atmos):
        """Zeichnen ist lesend; diese Lage kommt vor den Helden/HUD."""
        _kapitel_zeichnen(d,b,atmos,self.a.speicherung.daten)
        if self.aktiv is not None:
            _besuch_welt(d,b,atmos,self.aktiv,self.zeit)

    def zeichnen(self):
        if self.aktiv is None or not self._menue_frei():
            return
        # Vermeidet zyklischen Modulimport.
        from spiel.havenoberflaeche import _panel,_fit
        from spiel.havenatmosphaere import havenatmosphaere
        a=self.a;d,b=a.darstellung,a.zeichenflaeche
        besuch=BESUCHE[self.aktiv]
        _panel(b,BESUCH_TASTE,besuch.farbe,self.modal or a._hover(BESUCH_TASTE))
        _fit(d,b,self.lokal(*besuch.titel)+" (V)",BESUCH_TASTE.center,
             13,WEISS,BESUCH_TASTE.w-12,True)
        if not self.modal:
            return
        r=BESUCH_FENSTER
        pygame.draw.rect(b,(7,23,50),r,border_radius=13)
        _panel(b,r,besuch.farbe,True)
        _fit(d,b,self.lokal(*besuch.titel),(300,176),24,GOLD,626)
        d.text(b,self.lokal("Stadtbesuch","City visit")+f"  {self._seite+1}/2",
               (302,210),14,WEISS)
        d.taste(b,BESUCH_SCHLIESSEN,"×",a._hover(BESUCH_SCHLIESSEN),groesse=18)

        # Original-Charakterkunst aus dem Berufsalltag, keine beliebigen
        # Stock-Porträts; das Motiv selbst ist identisch mit der Stadtszene.
        art=pygame.Rect(300,241,199,238)
        _panel(b,art,besuch.farbe,False)
        if self.aktiv==2:
            bild=_sprite(d,VERKEHR_DATEI,4,178,False,(255,255,255))
        elif self.aktiv==4:
            bild=None
            atm=havenatmosphaere(a.zeit,a.reduziert,"nacht")
            _sternbogen(b,art.centerx,art.centery,atm,self.zeit,1.1)
        else:
            i=(4,5,0,0)[self.aktiv]
            bild=_alltag_sprite(d,i,200,(255,255,255))
        if bild is not None:
            b.blit(bild,bild.get_rect(center=art.center))

        textfeld=pygame.Rect(517,241,465,166)
        _panel(b,textfeld,besuch.farbe,False)
        _fit(d,b,self.lokal(*besuch.gast),(531,251),18,besuch.farbe,438)
        d.text_umgebrochen(b,self.lokal(*besuch.zeilen[self._seite]),
                           (531,281),437,17,WEISS)

        # Die Reaktion spiegelt den tatsächlichen Kampagnenfortschritt.
        # Dabei wird die nächste Storysequenz niemals vorweggenommen.
        spuren=kapitelspuren(a.speicherung.daten)
        bot=_KAPITEL_BOTSCHAFTEN[max(spuren,default=0)]
        info=pygame.Rect(517,419,465,60)
        _panel(b,info,(112,174,197))
        d.text_umgebrochen(b,self.lokal(*bot),(531,428),435,15,(189,220,236))

        if self._seite:
            d.taste(b,BESUCH_ZURUECK,self.lokal("Zurück","Back"),a._hover(BESUCH_ZURUECK),groesse=15)
        label=self.lokal("Weiter","Continue") if self._seite==0 else self.lokal("Schließen","Close")
        d.taste(b,BESUCH_WEITER,label,a._hover(BESUCH_WEITER),groesse=17)
        d.text(b,"Esc", (653,520),14,WEISS,True)
