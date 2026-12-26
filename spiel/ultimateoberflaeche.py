"""HUD, filmische Angriffe und ein vom Spielstand getrenntes Ultimate-Training."""
import math
import pygame

from spiel.darstellung import BREITE, HOEHE, GOLD, WEISS, CYAN
from spiel.heldenoberflaeche import _rahmen, _fit
from spiel.ultimates import ULTIMATES, ULTIMATE_MAX_LADUNG, ULTIMATE_LIMIT, ULTIMATE_MODI, ultimate_felder

ULTIMATE_CUTIN_DAUER = .68
ULTIMATE_EFFEKT_DAUER = 1.08
ULTIMATE_AKADEMIE = pygame.Rect(28, 594, 244, 44)
ULTIMATE_TASTATUR = (pygame.K_F1, pygame.K_F2, pygame.K_F3, pygame.K_F4, pygame.K_F5, pygame.K_F6, pygame.K_F7)
NORMAL_TASTEN = tuple(pygame.Rect(351+i*77, 640, 73, 46) for i in range(7))
BOSS_TASTEN = tuple(pygame.Rect(825+i*61, 481, 58, 57) for i in range(7))


def sprache_index(a):
    return int(a.sprache.sprache != "de")


def ultimate_tasten(a):
    if not a.spiel or a.spiel.level.modus not in ULTIMATE_MODI:
        return ()
    return BOSS_TASTEN if a.bossarena else NORMAL_TASTEN


def zeichne_ultimate_hud(a):
    tasten = ultimate_tasten(a)
    if not tasten:
        return
    d,b,t,s = a.darstellung,a.zeichenflaeche,a.uebersetzung,a.spiel
    boss = a.bossarena
    titel = t("ultimate.budget",rest=s.ultimate_rest,limit=ULTIMATE_LIMIT)
    kopf = (pygame.Rect(tasten[0].x,tasten[0].y-23,tasten[-1].right-tasten[0].x,21)
            if boss else pygame.Rect(898,643,345,43))
    _rahmen(b,kopf,GOLD)
    _fit(d,b,titel,kopf.center,kopf.w-16,15 if not boss else 13,GOLD,True)
    fokus = next((i for i,r in enumerate(tasten) if a._hover(r)), None)
    for i,r in enumerate(tasten):
        kraft = ULTIMATES[i]
        verbraucht = i in s.ultimate_verbraucht
        bereit = s.ultimate_bereit(i)
        rand = kraft.farbe if bereit else (89,128,157)
        if bereit and not a.reduziert:
            p = .5+.5*math.sin(a.zeit*4+i*.5)
            rand = tuple(round(v+(255-v)*p*.42) for v in rand)
        _rahmen(b,r,rand,bereit or i==fokus,verbraucht or not s.ultimate_rest)
        p = pygame.Rect(r.x+3,r.y+3,31,31) if not boss else pygame.Rect(r.centerx-14,r.y+3,28,28)
        d.portraet(b,p,i,reduziert=True,standardkleidung=True)
        if boss:
            ort = (r.centerx,r.y+37)
            bar = pygame.Rect(r.x+4,r.bottom-9,r.w-8,5)
        else:
            _fit(d,b,t(f"figur.{i}"),(r.x+53,r.y+11),36,12,WEISS,True)
            ort = (r.x+53,r.y+27)
            bar = pygame.Rect(r.x+4,r.bottom-8,r.w-8,5)
        status = "×" if verbraucht or not s.ultimate_rest else t("ultimate.bereit_kurz") if bereit else str(s.ultimate_ladung[i])+"/12"
        _fit(d,b,status,ort,r.w-8 if boss else 41,12,kraft.farbe if bereit else WEISS,True)
        d.fortschrittsbalken(b,bar,s.ultimate_ladung[i]/ULTIMATE_MAX_LADUNG,kraft.farbe)
    # Nur die tatsächlichen künftigen Treffer hervorheben. Keine Vorschau auf
    # einem eingefrorenen Animationsschnappschuss.
    if fokus is not None and not a.animation_laeuft and a.screen=="spiel" and not a.tutorial_sichtbar:
        kraft=ULTIMATES[fokus];bereit=s.ultimate_bereit(fokus)
        if bereit and not a.hammer_zielauswahl:
            for z,sp in ultimate_felder(s.feld,fokus):
                r=pygame.Rect(a.brett_x+sp*64+3,a.brett_y+z*64+3,58,58)
                pygame.draw.rect(b,kraft.farbe,r,3,border_radius=8)
        r=pygame.Rect(825,398,424,57) if boss else pygame.Rect(898,643,345,56)
        _rahmen(b,r,kraft.farbe,True)
        _fit(d,b,f"F{fokus+1}  ·  {kraft.name[sprache_index(a)]}",(r.x+8,r.y+5),r.w-16,15,kraft.farbe)
        d.text_umgebrochen(b,kraft.beschreibung[sprache_index(a)],(r.x+8,r.y+25),r.w-16,12,WEISS)


def zeichne_ultimate_cutin(a):
    """Großer Filmstreifen ist ausschließlich VOR der Trefferanimation sichtbar."""
    typ=a.cutin_ultimate_typ
    if not 0 <= typ < len(ULTIMATES) or a.cutin_zeit<=0:
        return
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    kraft=ULTIMATES[typ]
    p=max(0.,min(1.,1-a.cutin_zeit/ULTIMATE_CUTIN_DAUER))
    rand=kraft.farbe
    schicht=pygame.Surface((BREITE,HOEHE),pygame.SRCALPHA)
    schicht.fill((5,11,30,190))
    b.blit(schicht,(0,0))
    y=round(89+20*(1-min(1.,p/.2)))
    r=pygame.Rect(109,y,1062,534)
    _rahmen(b,r,rand,True)
    ar=pygame.Rect(r.x+13,r.y+13,508,508)
    if not d.ausschnitt(b,f"ultimate_{typ}.jpg",ar):
        d.ausschnitt(b,f"aktion_{typ}.jpg",ar)
    pygame.draw.rect(b,rand,ar,3,border_radius=5)
    for i in range(10):
        x=r.x+545+i*50
        pygame.draw.line(b,rand,(x,y+25),(x+18,y+25),2)
    _fit(d,b,t("ultimate.entfesselt").upper(),(r.x+548,r.y+88),490,22,GOLD)
    _fit(d,b,t(f"figur.{typ}").upper(),(r.x+548,r.y+131),490,52,WEISS)
    _fit(d,b,kraft.name[sprache_index(a)],(r.x+548,r.y+208),490,40,rand)
    d.text_umgebrochen(b,kraft.beschreibung[sprache_index(a)],(r.x+548,r.y+275),460,25,WEISS)
    for i in range(7):
        x=r.x+568+i*65
        d.stern(b,(x,r.bottom-66),12,True)
    pygame.draw.line(b,rand,(r.x+542,r.bottom-42),(r.right-22,r.bottom-42),2)


def zeichne_ultimate_banner(ziel,d,t,typ,punkte,treffer):
    kraft=ULTIMATES[typ]
    r=pygame.Rect(280,10,720,82)
    _rahmen(ziel,r,kraft.farbe,True)
    ar=pygame.Rect(r.x+6,r.y+6,70,70)
    if not d.ausschnitt(ziel,f"ultimate_{typ}.jpg",ar):
        d.ausschnitt(ziel,f"aktion_{typ}.jpg",ar)
    # Sprache folgt dem Übersetzer; Name wird zusätzlich über den Textschlüssel geführt.
    _fit(d,ziel,t(f"ultimate.name.{typ}"),(r.x+88,r.y+10),493,29,kraft.farbe)
    _fit(d,ziel,t("ultimate.treffer",anzahl=treffer),(r.x+88,r.y+49),487,17,WEISS)
    _fit(d,ziel,f"+{punkte}",(r.right-85,r.centery),150,25,GOLD,True)


def zeichne_ultimate_effekt(ziel,d,t,schicht,puffer,typ,felder,punkte,zeit,brett):
    """Sieben Bewegungsmotive, echte Trefferfelder, ein wiederverwendeter Halbflächenpuffer."""
    if not felder:
        return
    p=min(1.,zeit/ULTIMATE_EFFEKT_DAUER)
    staerke=min(1.,p/.09)*min(1.,(1-p)/.32)
    if staerke<=0:
        return
    c=ULTIMATES[typ].farbe
    x,y,k=brett
    w,h=schicht.get_size()
    zentren=[((x+(s+.5)*k)/2,(y+(z+.5)*k)/2) for z,s in sorted(felder)]
    mx=sum(a for a,b in zentren)/len(zentren)
    my=sum(b for a,b in zentren)/len(zentren)
    schicht.fill((*c,round(25*staerke)))
    def linie(a,b,breit=2):
        pygame.draw.line(schicht,(*c,round(155*staerke)),a,b,breit+7)
        pygame.draw.line(schicht,(255,250,242,round(200*staerke)),a,b,breit)
    def punkt(a,b):
        return round(a),round(b)
    # Seitenspezifische, bildschirmweite Energieformen.
    if typ==0:
        for i in range(5):
            kurve=[punkt(w*j/45,my+(i-2)*24+math.sin(j*.28-p*10+i)*28) for j in range(46)]
            pygame.draw.lines(schicht,(*c,round(124*staerke)),False,kurve,12)
            pygame.draw.aalines(schicht,(210,255,255,round(215*staerke)),False,kurve)
    elif typ==1:
        for i,(px,py) in enumerate(zentren):
            radius=12+26*math.sin(p*math.pi)
            pol=[punkt(px+math.cos(j*math.pi/3+p)*radius,py+math.sin(j*math.pi/3+p)*radius) for j in range(6)]
            pygame.draw.polygon(schicht,(*c,round(125*staerke)),pol,2)
            for j in range(3):
                linie(pol[j],pol[j+3],1)
    elif typ==2:
        for j in range(8):
            winkel=j*math.tau/8+p*.85
            px,py=punkt(mx+math.cos(winkel)*(45+160*p),my+math.sin(winkel)*(45+160*p))
            r=round(31+38*p)
            pygame.draw.ellipse(schicht,(*c,round(118*staerke)),pygame.Rect(px-r,py-r//2,2*r,r),4)
        pygame.draw.circle(schicht,(*c,round(145*staerke)),punkt(mx,my),round(25+220*p),3)
    elif typ==3:
        pygame.draw.circle(schicht,(14,9,38,round(170*staerke)),punkt(mx,my),round(35+120*p))
        pygame.draw.circle(schicht,(*c,round(215*staerke)),punkt(mx,my),round(39+120*p),6)
        linie((0,my-mx),(w,my+w-mx),2)
        linie((0,my+mx),(w,my-w+mx),2)
    elif typ==4:
        linie((0,round(my)),(w,round(my)),4)
        linie((round(mx),0),(round(mx),h),4)
        for i in range(5):
            linie((0,round(my-100+i*36)),(w,round(my+100-i*36)),1)
    elif typ==5:
        for i in range(7):
            kurve=[punkt(mx+(j/26)*(w/2)*math.cos(i*math.tau/7)+math.sin(j*.35-p*9)*23,
                         my+(j/26)*(h/2)*math.sin(i*math.tau/7)+math.cos(j*.30-p*8)*19) for j in range(27)]
            pygame.draw.lines(schicht,(*c,round(150*staerke)),False,kurve,7)
            pygame.draw.aalines(schicht,(218,255,189,round(200*staerke)),False,kurve)
    else:
        for seite in (-1,1):
            for i in range(6):
                a=punkt(mx,my-42*p)
                end=punkt(mx+seite*(110+32*i)*p,my-(120-i*25)*p)
                linie(a,end,3)
        for i in range(3):
            pygame.draw.circle(schicht,(*c,round(118*staerke)),punkt(mx,my),round(20+(p+i*.16)*180),5)
    # Markierung folgt der echten aufgelösten Welle, auch bei Kettenkräften.
    for i,(px,py) in enumerate(zentren):
        r=round(8+9*math.sin(p*math.pi))
        pygame.draw.rect(schicht,(*c,round(215*staerke)),pygame.Rect(round(px-r),round(py-r),r*2,r*2),3,border_radius=6)
        pygame.draw.circle(schicht,(255,250,235,round(230*staerke)),punkt(px,py),3)
    for i in range(66):
        winkel=i*2.399+p*(1 if typ%2 else -1)
        radius=(45+i%12*16)+p*(80+i%7*17)
        px,py=punkt(mx+math.cos(winkel)*radius,my+math.sin(winkel)*radius)
        r=2+i%4
        pygame.draw.polygon(schicht,(*c,round(200*staerke)),[(px,py-r*2),(px+r,py),(px,py+r*2),(px-r,py)])
    pygame.transform.smoothscale(schicht,(BREITE,HOEHE),puffer)
    ziel.blit(puffer,(0,0))
    zeichne_ultimate_banner(ziel,d,t,typ,punkte,len(felder))


class UltimateTraining:
    """Sieben wiederholbare Übungen mit echtem Modell; keine Speicherung oder Belohnung."""
    FELD=pygame.Rect(338,110,448,448)
    KARTEN=tuple(pygame.Rect(29+i*174, 580, 164, 47) for i in range(7))
    START=pygame.Rect(822,490,420,53)
    ZURUECK=pygame.Rect(30,647,218,48)

    def __init__(self,app):
        from spiel.effekte import Bildschirmeffekte
        self.app=app
        self.effekte=Bildschirmeffekte()
        self.typ=0
        self.neu(0)

    def neu(self,typ):
        from spiel.level import Level
        from spiel.spielzustand import Spielzustand
        self.typ=typ
        kristalle=[{"zeile":z,"spalte":sp,"schichten":n} for z,sp,n in
                    ((1,1,1),(2,5,2),(5,2,1),(6,6,2))] if typ==1 else []
        self.modell=Spielzustand(Level(1,"kapitel.1",30,999999,{},len(kristalle),kristalle,
                                      (999999,1000000,1000001),"himmel"),zufallswert=400+typ)
        self.modell.ultimate_ladung[typ]=ULTIMATE_MAX_LADUNG
        self.schritt=None
        self.cutin_zeit=0.
        self.fertig=False
        self.zeit=0.
        self.effekte.zuruecksetzen()

    def starten(self):
        if self.cutin_zeit or self.effekte.aktiv:return
        if self.fertig:
            self.neu(self.typ)
            return
        if not self.modell.ultimate_aktivieren(self.typ):
            return
        self.schritt=next(s for s in self.modell.animationsschritte if s.ultimate_typ==self.typ)
        self.cutin_zeit=0. if self.app.reduziert else ULTIMATE_CUTIN_DAUER
        if not self.cutin_zeit:
            self.treffer()

    def treffer(self):
        self.app.audio.spiele(f"ultimate_{self.typ}")
        self.app.audio.stimme(f"ultimate_{self.typ}")
        self.effekte.starte(self.schritt,self.app.reduziert)
        self.fertig=True

    def update(self,delta):
        self.zeit+=delta
        if self.cutin_zeit:
            alt=self.cutin_zeit
            self.cutin_zeit=max(0.,alt-delta)
            if not self.cutin_zeit:
                self.treffer()
                self.effekte.update(max(0.,delta-alt),self.app.reduziert)
        else:
            self.effekte.update(delta,self.app.reduziert)

    def klick(self,maus):
        if self.ZURUECK.collidepoint(maus):
            self.app.audio.stimmen_zuruecksetzen()
            self.app.screen="akademie"
        elif not self.cutin_zeit and not self.effekte.aktiv:
            if self.START.collidepoint(maus):self.starten()
            else:
                for i,r in enumerate(self.KARTEN):
                    if r.collidepoint(maus):self.neu(i);break

    def taste(self,taste):
        if taste==pygame.K_ESCAPE:self.klick(self.ZURUECK.center)
        elif not self.cutin_zeit and not self.effekte.aktiv:
            if taste in ULTIMATE_TASTATUR:self.neu(ULTIMATE_TASTATUR.index(taste))
            elif taste in (pygame.K_LEFT,pygame.K_RIGHT):self.neu((self.typ+(1 if taste==pygame.K_RIGHT else -1))%7)
            elif taste in (pygame.K_RETURN,pygame.K_SPACE):self.starten()

    def zeichnen(self):
        a=self.app;d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
        d.hintergrund(b,a.zeit,a.reduziert,"himmel")
        kraft=ULTIMATES[self.typ]
        a._zeichne_kopfzeile(t("ultimate.training"),t("ultimate.training_hilfe"))
        r=pygame.Rect(30,110,299,448);_rahmen(b,r,kraft.farbe)
        if not d.ausschnitt(b,f"ultimate_{self.typ}.jpg",pygame.Rect(40,120,279,279)):
            d.ausschnitt(b,f"aktion_{self.typ}.jpg",pygame.Rect(40,120,279,279))
        _fit(d,b,t(f"figur.{self.typ}"),(50,413),259,27,WEISS)
        _fit(d,b,kraft.name[sprache_index(a)],(50,450),259,20,kraft.farbe)
        _fit(d,b,t("ultimate.bereit_kurz") if not self.fertig else t("ultimate.training_erfolg"),(50,493),259,17,GOLD)
        _rahmen(b,self.FELD.inflate(4,4),kraft.farbe)
        # Während des Cut-ins und der Angriffsphase bleibt der echte Vorher-
        # Schnappschuss erhalten. Danach sieht man das aufgelöste Modell.
        aktiv=self.cutin_zeit or self.effekte.aktiv
        figuren={(f.ziel):f for f in self.schritt.figuren} if aktiv and self.schritt else None
        felder=ultimate_felder(self.modell.feld,self.typ) if not self.schritt else set(self.schritt.ultimate_felder) if aktiv else set()
        for z in range(8):
            for s in range(8):
                r=pygame.Rect(self.FELD.x+s*56+1,self.FELD.y+z*56+1,54,54)
                f=figuren.get((z,s)) if figuren is not None else self.modell.feld.figuren[z][s]
                pygame.draw.rect(b,(12,32,63),r,border_radius=5)
                if f is not None:d.portraet(b,r,f.typ,reduziert=True,spezial=f.spezial,standardkleidung=True)
                hindernisse=self.schritt.hindernisse if aktiv and self.schritt else self.modell.feld.hindernisse
                if hindernisse[z][s]:d.kristall(b,r,hindernisse[z][s],self.zeit,a.reduziert)
                if (z,s) in felder:pygame.draw.rect(b,kraft.farbe,r,2,border_radius=5)
        r=pygame.Rect(804,110,450,448);_rahmen(b,r,GOLD)
        d.text_umgebrochen(b,kraft.beschreibung[sprache_index(a)],(825,133),405,25,WEISS)
        d.text_umgebrochen(b,t("ultimate.regeln"),(825,236),405,20,CYAN)
        d.text_umgebrochen(b,t("ultimate.training_erfolg" if self.fertig else "ultimate.training_aufgabe"),(825,405),405,19,GOLD)
        if self.fertig and self.schritt:
            _fit(d,b,t("ultimate.treffer",anzahl=len(self.schritt.ultimate_felder))+f"  ·  +{self.modell.punkte}",
                 (825,451),405,20,kraft.farbe)
        d.taste(b,self.START,t("ultimate.training_neu" if self.fertig else "ultimate.training_start"),a._hover(self.START),bool(aktiv),groesse=20)
        for i,r in enumerate(self.KARTEN):
            _rahmen(b,r,ULTIMATES[i].farbe,i==self.typ)
            d.portraet(b,pygame.Rect(r.x+5,r.y+5,37,37),i,reduziert=True,standardkleidung=True)
            _fit(d,b,t(f"figur.{i}")+f" · F{i+1}",(r.x+49,r.y+14),r.w-55,16,WEISS)
        d.taste(b,self.ZURUECK,t("menue.zurueck"),a._hover(self.ZURUECK))
        if self.effekte.aktiv:self.effekte.zeichne(b,d,t,(*self.FELD.topleft,56))
        elif self.cutin_zeit:
            from types import SimpleNamespace
            zeichne_ultimate_cutin(SimpleNamespace(cutin_ultimate_typ=self.typ,cutin_zeit=self.cutin_zeit,
                                darstellung=d,zeichenflaeche=b,uebersetzung=t,sprache=a.sprache))
