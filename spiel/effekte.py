"""Bildschirmweite, zeitbasierte Anime-Effekte ohne Eingabesperre oder Spiellogik."""
from dataclasses import dataclass
import math
import random

import pygame

from spiel.animationen import Animationsschritt
from spiel.darstellung import BREITE, HOEHE, WEISS, FARBEN_FIGUREN, GOLD

# Jede Kraft hat eine eigene Farbpalette und eine sichtbare Bewegungsform.
PALETTEN = {
    "linie_h": ((28, 196, 255), (142, 255, 247)),
    "linie_v": ((54, 140, 255), (186, 233, 255)),
    "diagonal": ((38, 229, 171), (211, 255, 166)),
    "aura": ((248, 180, 39), (255, 246, 184)),
    "explosion": ((255, 75, 156), (255, 215, 237)),
    "kreuz": ((151, 92, 255), (228, 179, 255)),
    "nova": ((255, 116, 72), (255, 229, 151)),
    "kombo": ((128, 83, 255), (104, 246, 255)),
}

PRIORITAET = {name: i for i, name in enumerate(("linie_h", "linie_v", "diagonal", "explosion", "kreuz", "aura", "nova"))}
H_BREITE, H_HOEHE = BREITE // 2, HOEHE // 2


@dataclass(frozen=True)
class Funke:
    winkel: float
    tempo: float
    radius: float
    phase: float
    variante: int


@dataclass
class Astralereignis:
    art: str
    figuren_typ: int | None
    positionen: tuple[tuple[int, int, str], ...]
    erzeugt: bool
    kaskade: int
    punkte: int
    dauer: float
    funken: tuple[Funke, ...]
    zeit: float = 0.0
    teilnehmer: tuple[tuple[int, str], ...] = ()
    team: str = ""
    ultimate_typ: int = -1
    ultimate_felder: tuple[tuple[int,int], ...] = ()


def spezialteilnehmer(schritt: Animationsschritt) -> tuple[tuple[int, str], ...]:
    """Ermittelt echte Figuren anhand der unveränderlichen Trefferpositionen.

    Bei zwei bewusst getauschten Spezialfiguren haben diese Vorrang vor
    zusätzlichen ausgelösten Kettenkräften. Ohne direktes Paar werden bei
    einer Mehrfachaktivierung die ersten beiden tatsächlich aktiven Figuren
    gezeigt. Ein normaler Tauschpartner oder eine neu erzeugte Kraft zählt
    nie als zweite Aktivierung. Gleiche Figurentypen bleiben zwei verschiedene
    Teilnehmer, sofern sie auf unterschiedlichen Feldern ausgelöst wurden.
    """
    typ_an_position = {f.ziel: f.typ for f in schritt.figuren}
    aktiv = [p for p in schritt.spezial_aktiv if p in typ_an_position]
    direkt = tuple(dict.fromkeys(p for p in schritt.kombipartner if p in aktiv))
    if len(direkt) == 2:
        positionen = direkt
    elif len(aktiv) >= 2:
        positionen = tuple(aktiv[:2])
    elif aktiv:
        positionen = tuple(aktiv)
    else:
        neu = [p for p in schritt.spezial_neu if p in typ_an_position]
        positionen = (max(neu, key=lambda p: PRIORITAET[schritt.spezial_neu[p]]),) if neu else ()
    return tuple((typ_an_position[p], schritt.spezial_aktiv.get(p) or schritt.spezial_neu[p])
                 for p in positionen)


def _punkt(x, y):
    return round(x), round(y)


class Bildschirmeffekte:
    """Ein wiederverwendeter Halbflächen-Puffer hält Kosten und Partikelanzahl begrenzt."""

    def __init__(self):
        self.ereignis: Astralereignis | None = None
        self.schicht = pygame.Surface((H_BREITE, H_HOEHE), pygame.SRCALPHA, 32)
        self.vergroessert = pygame.Surface((BREITE, HOEHE), pygame.SRCALPHA, 32)
        # Weiche, vorgerenderte Lichtwolken; kein teurer Weichzeichner in der Hauptschleife.
        self.gluehen = {}
        for name,(farbe,licht) in PALETTEN.items():
            glow = pygame.Surface((360,360),pygame.SRCALPHA)
            for radius in range(178,0,-2):
                alpha = round(91*(1-radius/180)**2)
                pygame.draw.circle(glow,(*farbe,alpha),(180,180),radius)
            self.gluehen[name] = glow

    @property
    def aktiv(self):
        return self.ereignis is not None

    def zuruecksetzen(self):
        self.ereignis = None

    def starte(self, schritt: Animationsschritt, reduziert: bool = False):
        """Ereignisse kommen ausschließlich aus der tatsächlich ausgewerteten Trefferwelle."""
        if reduziert:
            self.zuruecksetzen()
            return
        if schritt.ultimate_typ >= 0:
            from spiel.ultimateoberflaeche import ULTIMATE_EFFEKT_DAUER
            self.ereignis = Astralereignis("ultimate", schritt.ultimate_typ, (), False,
                schritt.kaskade, schritt.punkte, ULTIMATE_EFFEKT_DAUER, (),
                ultimate_typ=schritt.ultimate_typ, ultimate_felder=tuple(sorted(schritt.ultimate_felder)))
            return
        spezial = {**schritt.spezial_neu, **schritt.spezial_aktiv}
        if not spezial and schritt.kaskade < 2 and schritt.kombinationen < 2:
            return
        if not spezial and self.ereignis and self.ereignis.art != "kombo" and self.ereignis.zeit < .72:
            # Eine nachfolgende Standard-Kaskade soll die gerade ausgelöste Kraft nicht verschlucken.
            return
        bevorzugt = schritt.spezial_aktiv or schritt.spezial_neu
        if bevorzugt:
            position = max(bevorzugt, key=lambda p: PRIORITAET.get(bevorzugt[p], -1))
            art = bevorzugt[position]
            typ = next((f.typ for f in schritt.figuren if f.ziel == position), None)
            # Mehrere ausgelöste Kräfte bleiben geometrisch sichtbar; Ressourcen sind begrenzt.
            andere = sorted((p for p in spezial if p!=position), key=lambda p: (-PRIORITAET.get(spezial[p],-1), p))
            positionen = tuple((z,s,spezial[(z,s)]) for z,s in [position,*andere[:3]])
        else:
            art = "kombo"
            position = min(schritt.treffer, default=(3, 3))
            typ = next((f.typ for f in schritt.figuren if f.ziel==position),None)
            positionen = ((*position, art),)
        zufall = random.Random((position[0]*8+position[1])*107 + schritt.kaskade*73 + schritt.punkte)
        anzahl = 108 if art != "kombo" else 70
        funken = tuple(Funke(zufall.uniform(0, math.tau), zufall.uniform(110, 340),
                             zufall.uniform(1.0, 3.8), zufall.random(), i % 4) for i in range(anzahl))
        dauer = 1.15 if art == "nova" else 1.02 if art != "kombo" else .85
        self.ereignis = Astralereignis(art, typ, positionen, bool(schritt.spezial_neu and not schritt.spezial_aktiv),
                                      schritt.kaskade, schritt.punkte, dauer, funken,
                                     teilnehmer=spezialteilnehmer(schritt), team=schritt.team)

    def update(self, delta: float, reduziert: bool = False):
        if reduziert:
            self.zuruecksetzen()
        elif self.ereignis:
            self.ereignis.zeit += max(0., delta)
            if self.ereignis.zeit >= self.ereignis.dauer:
                self.zuruecksetzen()

    @staticmethod
    def _ursprung(z, s, brett=(363, 108, 64)):
        # Beide Arenen verwenden ihre tatsächlichen Feldkoordinaten, skaliert
        # auf den wiederverwendeten 1:2-Effektpuffer.
        x, y, kachel = brett
        return (x + (s+.5)*kachel)/2, (y + (z+.5)*kachel)/2

    def _strahl(self, x, y, winkel, t, farbe, licht, staerke):
        richtung = math.cos(winkel), math.sin(winkel)
        laenge = 760 * min(1., .10 + t*3.4)
        a = _punkt(x-richtung[0]*laenge,y-richtung[1]*laenge)
        b = _punkt(x+richtung[0]*laenge,y+richtung[1]*laenge)
        for w, c, alpha in ((28,farbe,34),(15,farbe,78),(5,licht,175),(1,WEISS,220)):
            pygame.draw.line(self.schicht, (*c, max(0, round(alpha*staerke))), a, b, max(1, round(w*(1-.65*t))))
        # Parallel verlaufende Energiefäden lassen den Strahl optisch durch das ganze Fenster ziehen.
        for abstand in (-18, 18):
            versatz = (richtung[1]*abstand, -richtung[0]*abstand)
            pygame.draw.aaline(self.schicht, (*licht, round(105*staerke)),
                _punkt(a[0]+versatz[0], a[1]+versatz[1]), _punkt(b[0]+versatz[0],b[1]+versatz[1]))

    def _ringe(self, x, y, t, farbe, licht, staerke, art):
        for i in range(3 if art != "nova" else 5):
            phase = t*1.65-i*.12
            if phase <= 0:
                continue
            radius = round(12+phase*(285 if art == "nova" else 255))
            if radius <= 0:
                continue
            alpha = round(145*staerke*max(.15,1-phase*.65))
            pygame.draw.circle(self.schicht, (*farbe, alpha//3), _punkt(x,y), radius, 10)
            pygame.draw.circle(self.schicht, (*licht, alpha), _punkt(x,y), radius, 2)
            if radius>8:
                pygame.draw.circle(self.schicht, (*licht, alpha//2), _punkt(x,y), radius-6, 1)
        if art in ("aura","nova","kreuz","diagonal"):
            radius = 30+100*t
            anzahl = 8 if art == "nova" else 6
            punkte = [_punkt(x+math.cos(i*math.tau/anzahl+t*1.6)*radius,
                             y+math.sin(i*math.tau/anzahl+t*1.6)*radius) for i in range(anzahl)]
            pygame.draw.lines(self.schicht, (*licht, round(112*staerke)), True, punkte, 2)
            if anzahl>=6:
                pygame.draw.lines(self.schicht, (*farbe, round(110*staerke)), True, punkte[::2], 2)
                pygame.draw.lines(self.schicht, (*farbe, round(110*staerke)), True, punkte[1::2], 2)

    def zeichne(self, oberflaeche, darstellung, uebersetze, brett=(363, 108, 64)):
        e = self.ereignis
        if not e:
            return
        if e.ultimate_typ >= 0:
            from spiel.ultimateoberflaeche import zeichne_ultimate_effekt
            zeichne_ultimate_effekt(oberflaeche,darstellung,uebersetze,self.schicht,self.vergroessert,
                                   e.ultimate_typ,e.ultimate_felder,e.punkte,e.zeit,brett)
            return
        t = min(1., e.zeit/e.dauer)
        # Einmalig weich auf/abblenden, keine schnellen Vollbildblitze.
        anstieg = min(1., t/.10)
        abfall = min(1., max(0., (1-t)/.45))
        staerke = anstieg*abfall
        if staerke <= 0:
            return
        farbe, licht = PALETTEN[e.art]
        self.schicht.fill((0,0,0,0))
        # Dezente Vollbildtönung plus Leuchtkante. Text und Spielfeld bleiben erkennbar.
        self.schicht.fill((*farbe, round(24*staerke)))
        for i in range(16):
            alpha = round(90*staerke*(1-i/16)**2)
            pygame.draw.rect(self.schicht, (*farbe, alpha),
                             pygame.Rect(i,i,H_BREITE-2*i,H_HOEHE-2*i), 1, border_radius=18)
        z,s,_ = next((p for p in e.positionen if p[2]==e.art), e.positionen[0])
        x,y = self._ursprung(z,s,brett)
        glow=self.gluehen[e.art]
        glow.set_alpha(round(220*staerke))
        self.schicht.blit(glow,(round(x-180),round(y-180)))
        # Zusätzliche bildschirmweite, geschwungene Lichtbänder an den Rändern.
        for i in range(3):
            links=[_punkt(k*H_BREITE/24, 25+i*12+math.sin(k*.32+t*5+i*.4)*24) for k in range(25)]
            rechts=[_punkt(k*H_BREITE/24, H_HOEHE-25-i*12+math.sin(k*.32-t*5+i*.4)*24) for k in range(25)]
            for kurve in (links,rechts):
                pygame.draw.lines(self.schicht,(*farbe,round(46*staerke)),False,kurve,8)
                pygame.draw.aalines(self.schicht,(*licht,round(128*staerke)),False,kurve)
        # Anime-Speedlines vom Auslösepunkt bis an alle Bildschirmränder.
        for i in range(36):
            winkel = i*math.tau/36 + .05
            a = (x+math.cos(winkel)*(150+70*t), y+math.sin(winkel)*(150+70*t))
            b = (x+math.cos(winkel)*(400+120*t), y+math.sin(winkel)*(400+120*t))
            c = (x+math.cos(winkel+.013)*(400+120*t), y+math.sin(winkel+.013)*(400+120*t))
            pygame.draw.polygon(self.schicht, (*licht, round((32+i%3*12)*staerke)), [_punkt(*a),_punkt(*b),_punkt(*c)])
        for z,s,art in e.positionen:
            px,py = self._ursprung(z,s,brett)
            f,l = PALETTEN[art]
            winkel = {"linie_h": (0.,), "linie_v": (math.pi/2,), "diagonal": (math.pi/4,-math.pi/4),
                      "kreuz": (0.,math.pi/2)}.get(art, ())
            for richtung in winkel:
                self._strahl(px,py,richtung,t,f,l,staerke)
            self._ringe(px,py,t,f,l,staerke,art)
            if art == "nova":
                # Sternexplosion: radial ausbrechende Sonnenstrahlen.
                for i in range(8):
                    winkel = i*math.tau/8+t*.18
                    a = _punkt(px+math.cos(winkel)*30,py+math.sin(winkel)*30)
                    b = _punkt(px+math.cos(winkel)*(95+250*t),py+math.sin(winkel)*(95+250*t))
                    pygame.draw.line(self.schicht, (*l, round(110*staerke)),a,b,max(1,round(4*(1-t))))
        # Weit fliegende Lichtsplitter und glitzernde Blüten über der gesamten Oberfläche.
        for i in range(36):
            # Die Positionen sind deterministisch und laufen während des kurzen Effekts weiter.
            sx=(i*173+int(t*(65+i%6*27)))%H_BREITE
            sy=(i*83+int(t*(95+i%4*35)))%H_HOEHE
            r=2+(i%4)
            alpha=round((115+i%3*35)*staerke)
            if e.art=="explosion":
                winkel=i*.74+t*4
                p=[_punkt(sx+math.cos(winkel+j*math.tau/4)*r*(2 if j%2==0 else .7),
                           sy+math.sin(winkel+j*math.tau/4)*r*(2 if j%2==0 else .7)) for j in range(4)]
            else:
                p=[(sx,sy-r*2),(sx+r,sy),(sx,sy+r*2),(sx-r,sy)]
            pygame.draw.polygon(self.schicht,(*licht,alpha),p)
        if e.art in ("nova","aura"):
            # Eine zweite, sehr große magische Schockwelle überzieht auch beide Seitenleisten.
            radius=round(80+400*t)
            pygame.draw.circle(self.schicht,(*farbe,round(80*staerke)),(320,180),radius,10)
            pygame.draw.circle(self.schicht,(*licht,round(160*staerke)),(320,180),radius,2)
        # Sternenstaub beziehungsweise Blütenblätter, deterministisch und ohne Neuanlage pro Frame.
        for funke in e.funken:
            phase = max(0., t-funke.phase*.20)
            distanz = 14+phase*funke.tempo
            winkel = funke.winkel+(phase*.9 if e.art in ("explosion","aura","nova") else 0)
            sx,sy = x+math.cos(winkel)*distanz, y+math.sin(winkel)*distanz
            r = max(1, round(funke.radius*(1-.55*phase)))
            alpha = round(225*staerke*(1-.4*phase))
            c = licht if funke.variante%2 == 0 else farbe
            if e.art == "explosion":
                winkel2=winkel+phase*3
                p=[_punkt(sx+math.cos(winkel2+i*math.tau/4)*r*(2 if i%2==0 else .7),
                           sy+math.sin(winkel2+i*math.tau/4)*r*(2 if i%2==0 else .7)) for i in range(4)]
            else:
                p=[_punkt(sx,sy-r*2),_punkt(sx+r,sy),_punkt(sx,sy+r*2),_punkt(sx-r,sy)]
            pygame.draw.polygon(self.schicht, (*c, alpha),p)
            if funke.variante==0:
                pygame.draw.line(self.schicht, (*c,alpha//2),_punkt(sx,sy),_punkt(sx-math.cos(winkel)*12,sy-math.sin(winkel)*12),1)
        pygame.transform.smoothscale(self.schicht,(BREITE,HOEHE),self.vergroessert)
        oberflaeche.blit(self.vergroessert,(0,0))
        self._cutin(oberflaeche,darstellung,uebersetze,e,t,staerke)

    def _cutin(self, ziel, darstellung, uebersetze, e, t, staerke):
        """Ein kurz eingeblendetes Charakterportrait mit schräger Anime-Titelleiste."""
        farbe, licht = PALETTEN[e.art]
        # Obere Leiste bleibt außerhalb des eigentlichen Spielfelds und der Pausentaste.
        verso = round(78*(1-min(1.,t/.15))**2)
        breit, hoch = 824, 94
        flaeche = pygame.Surface((breit,hoch), pygame.SRCALPHA)
        pygame.draw.polygon(flaeche,(8,20,50,239),[(35,0),(breit-2,0),(breit-48,hoch-2),(0,hoch-2)])
        pygame.draw.polygon(flaeche,(*farbe,200),[(35,0),(breit-2,0),(breit-48,hoch-2),(0,hoch-2)],2)
        pygame.draw.polygon(flaeche,(*farbe,72),[(38,4),(breit-10,4),(breit-52,16),(30,16)])
        pygame.draw.polygon(flaeche,(*farbe,70),[(14,hoch-12),(breit-44,hoch-12),(breit-50,hoch-3),(7,hoch-3)])
        doppel = len(e.teilnehmer) == 2
        text_x = 153
        if doppel:
            text_x = 216
            for i,(typ,kraft) in enumerate(e.teilnehmer):
                r=pygame.Rect(35+i*82,8,76,76)
                # Beide realen Teilnehmer; bei identischem Typ unterscheidet
                # eine vorhandene authentische Zweitpose die beiden Felder.
                datei=f"figur_{typ}.jpg" if i==1 and typ==e.teilnehmer[0][0] else f"aktion_{typ}.jpg"
                if not darstellung.ausschnitt(flaeche,datei,r):
                    darstellung.portraet(flaeche,r,typ,reduziert=True)
                pygame.draw.rect(flaeche,FARBEN_FIGUREN[typ],r,2,border_radius=4)
                darstellung.spezialsymbol(flaeche,(r.right-10,r.bottom-10),13,kraft)
            darstellung.text(flaeche,"+",(114,39),19,GOLD,True)
        elif e.figuren_typ is not None:
            darstellung.portraet(flaeche, pygame.Rect(43,7,80,80),e.figuren_typ,reduziert=True)
            if e.art != "kombo":
                darstellung.spezialsymbol(flaeche,(128,73),14,e.art)
            else:
                darstellung.stern(flaeche,(128,73),14,True)
        else:
            darstellung.stern(flaeche,(87,46),30,True,True)
        if doppel:
            titel = uebersetze("team."+e.team) if e.team else " + ".join(uebersetze("spezial."+kraft) for _,kraft in e.teilnehmer)
            unter = " + ".join(uebersetze("figur."+str(typ)) for typ,_ in e.teilnehmer)
            if e.kaskade>=2:
                unter += "  /  "+uebersetze("spiel.kombos",anzahl=e.kaskade)
        elif e.art == "kombo":
            titel = uebersetze("spiel.mehrfach" if e.kaskade < 2 else f"spiel.kombi{min(4,e.kaskade)}")
            unter = uebersetze("spiel.kombos",anzahl=max(2,e.kaskade)) if e.kaskade>=2 else uebersetze("effekt.kombi")
        else:
            titel = uebersetze("spezial."+e.art)
            unter = uebersetze("effekt.erweckt" if e.erzeugt else "effekt.entfesselt")
            if e.kaskade>=2:
                unter += "  /  "+uebersetze("spiel.kombos",anzahl=e.kaskade)
        titel = titel.upper()
        textbreite = breit-170-text_x
        textgroesse = 31 if doppel else 33
        while darstellung.schrift(textgroesse).size(titel)[0]>textbreite and textgroesse>13:
            textgroesse-=1
        unter_groesse=16
        while darstellung.schrift(unter_groesse).size(unter)[0]>textbreite and unter_groesse>11:
            unter_groesse-=1
        darstellung.text(flaeche,titel,(text_x,18),textgroesse,licht)
        darstellung.text(flaeche,unter,(text_x,57),unter_groesse,WEISS)
        bonus = "+"+str(e.punkte)
        darstellung.text(flaeche,bonus,(breit-92,49),24,licht,True)
        flaeche.set_alpha(round(255*min(1.,staerke*1.6)))
        ziel.blit(flaeche,(256-verso,10))
