"""Eigenständige Arena mit großem Gegner, Kampfphasen und lesbaren Angriffssignalen."""
import math
import pygame
from spiel.darstellung import BREITE, HOEHE, GOLD, WEISS, CYAN, FARBEN_FIGUREN

KAMPFFARBEN=((255,116,169),(107,235,135),(65,222,255),(255,211,124),(200,129,255))
GEFAHR=(255,104,121)

def _text(d,b,inhalt,pos,groesse,farbe=WEISS,breite=999,mitte=False):
    while groesse>11 and d.schrift(groesse).size(inhalt)[0]>breite: groesse-=1
    d.text(b,inhalt,pos,groesse,farbe,mitte)

def _balken(d,b,rect,anteil,farbe):
    pygame.draw.rect(b,(19,26,47),rect,border_radius=7)
    d.fortschrittsbalken(b,rect.inflate(-4,-4),anteil,farbe)
    pygame.draw.rect(b,farbe,rect,1,border_radius=7)

def _angriffsbild(a,index,farbe):
    """Fünf unterschiedliche Energieformen, keine schnellen Stroboskopblitze."""
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    s=a.boss_info
    if not s or a.boss_info_zeit<=0:return
    p=max(0.,min(1.,1-a.boss_info_zeit/1.2))
    farbe=CYAN if s.boss_abwehr else farbe
    if not a.reduziert:
        schicht=pygame.Surface((BREITE,HOEHE),pygame.SRCALPHA)
        staerke=math.sin(math.pi*p)
        schicht.fill((*farbe,round(35*staerke)))
        start=(1034,310);ziel=(300,374)
        k=min(1.,p*1.65)
        x=round(start[0]+(ziel[0]-start[0])*k);y=round(start[1]+(ziel[1]-start[1])*k)
        if index==0:
            # Sicheln aus Sakura-Dornen.
            for j in range(10):
                w=j*math.tau/10+p*4;rad=round(40+165*k)
                punkt=(round(x+math.cos(w)*rad),round(y+math.sin(w)*rad*.58))
                pygame.draw.polygon(schicht,(*farbe,175),[punkt,(punkt[0]-36,punkt[1]+14),(punkt[0]-8,punkt[1]+29)])
        elif index==1:
            # Dunkle Ranken hexen sich über das Feld.
            for j in range(6):
                pts=[(round(1050-i*150*k),round(210+j*56+math.sin(i*1.8+p*5+j)*35)) for i in range(6)]
                pygame.draw.lines(schicht,(*farbe,190),False,pts,7)
        elif index==2:
            for j in range(4):
                pts=[(round(x+math.cos(w*.25+j)*160),round(y+math.sin(w*.25+j)*100)) for w in range(26)]
                pygame.draw.lines(schicht,(*farbe,155),False,pts,9)
        elif index==3:
            for j in range(5):
                pts=[(1010,95+j*80),(850,180+j*68),(740,130+j*80),(570,290+j*40),(x,y)]
                pygame.draw.lines(schicht,(*farbe,220),False,pts,3)
        else:
            for j in range(5):
                r=round(20+k*(90+j*52))
                pygame.draw.circle(schicht,(*farbe,170),(x,y),r,4)
        # Leuchtende Energiekugel mit weichem Halo, Kometenschweif und reflektiertem Licht.
        for j in range(8,0,-1):
            pygame.draw.circle(schicht,(*farbe,round((10+j*3)*staerke)),(x,y),j*10)
        pygame.draw.circle(schicht,(*farbe,round(225*staerke)),(x,y),max(3,round(22*staerke)))
        for j in range(36):
            w=j*2.399963;dist=(28+j%8*18)*k
            px=round(x+math.cos(w+p*3)*dist);py=round(y+math.sin(w+p*3)*dist)
            pygame.draw.line(schicht,(*farbe,round(195*staerke)),(px,py),(round(px+math.cos(w)*20),round(py+math.sin(w)*20)),2+j%3)
        for j in range(3):
            r=round(28+k*(100+j*62))
            pygame.draw.circle(schicht,(*farbe,round(60*staerke)),ziel,r,12)
            pygame.draw.circle(schicht,(*farbe,round(220*staerke)),ziel,r,3)
        if s.boss_abwehr:
            pygame.draw.circle(schicht,(*CYAN,190),ziel,210,8)
        b.blit(schicht,(0,0))
    rect=pygame.Rect(280,284,720,127)
    d.glas(b,rect,farbe)
    _text(d,b,t(f"boss.angriff.{index}"),(640,313),24,farbe,675,True)
    _text(d,b,t("boss.abgewehrt_punkte",punkte=s.punkte) if s.boss_abwehr else t("boss.schaden",lp=s.boss_schaden),(640,367),35,WEISS,670,True)

def zeichne_bossarena(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    s=a.spiel;level=s.level;i=s.hueter_index;c=KAMPFFARBEN[i]
    d.hintergrund(b,a.zeit,a.reduziert,level.hintergrund)
    dunkel=pygame.Surface((BREITE,HOEHE),pygame.SRCALPHA);dunkel.fill((5,11,29,152));b.blit(dunkel,(0,0))
    # Die Arena trennt das Spielfeld klar vom Gegner. Der Wächter dominiert die rechte Hälfte.
    d.glas(b,pygame.Rect(27,22,541,85),CYAN)
    _text(d,b,t("boss.welle",nummer=level.nummer),(44,31),17,CYAN,310)
    _text(d,b,t("spiel.zuege",zuege=s.zuege),(447,43),18,GOLD,220,True)
    _text(d,b,t("boss.bindung"),(44,59),14,WEISS)
    lp_anzeige=s.bindung_lp
    if a.animationsschritte:
        lp_anzeige+=sum(x.boss_schaden for x in a.animationsschritte)
        if a.animationsschritte[0].art=="bossangriff":
            lp_anzeige-=round(a.animationsschritte[0].boss_schaden*min(1,a.animationszeit/.65))
    lp_anzeige=min(s.bindung_max,lp_anzeige)
    _balken(d,b,pygame.Rect(44,81,420,15),lp_anzeige/s.bindung_max,CYAN if lp_anzeige>30 else GEFAHR)
    _text(d,b,f"{lp_anzeige}/{s.bindung_max}",(515,88),16,WEISS,85,True)

    d.glas(b,pygame.Rect(582,22,655,85),c)
    _text(d,b,t(f"hueter.{i+1}"),(598,30),29,c,505)
    _text(d,b,t("boss.lp"),(600,63),12,WEISS,150)
    pause=pygame.Rect(1112,28,122,48)
    d.taste(b,pause,t("spiel.pause"),a._hover(pause),groesse=15)
    lp=s.hueter_lp+sum(x.hueter_schaden for x in a.animationsschritte)
    if a.animationsschritte and a.animationsschritte[0].art=="treffer":
        lp-=round(a.animationsschritte[0].hueter_schaden*min(1,a.animationszeit/.22))
    lp=min(s.hueter_max,lp)
    _balken(d,b,pygame.Rect(600,82,501,17),lp/s.hueter_max,c if s.hueter_phase==1 else GEFAHR)
    _text(d,b,f"{lp}/{s.hueter_max}",(1167,90),17,WEISS,112,True)

    a._zeichne_brett()
    # Visuelles Gegnerporträt mit dezenter Atmung, Trefferreaktion und Vorstoß.
    art=pygame.Rect(854,118,383,423)
    d.glas(b,art,c)
    maske=b.get_clip();b.set_clip(art.inflate(-4,-4))
    zauber=a.boss_info_zeit>0
    treffer=a.popup_schritt and a.popup_zeit>0 and a.popup_schritt.hueter_schaden
    verschiebung=0 if a.reduziert else round(math.sin(a.zeit*1.5)*3)
    if zauber and not a.reduziert:verschiebung+=round(12*math.sin(math.pi*a.boss_info_zeit/1.2))
    if treffer and not a.reduziert:verschiebung+=round(math.sin(a.zeit*39)*4*a.popup_zeit)
    bild=art.inflate(14,14).move(verschiebung,0)
    if not d.ausschnitt(b,f"boss_wandel_{i}.jpg" if s.hueter_phase==2 else f"boss_{i}.jpg",bild):d.ausschnitt(b,f"hueter_{i}.jpg",bild)
    if s.hueter_schild and s.hueter_lp>0:
        schild=pygame.Surface(art.size,pygame.SRCALPHA)
        mitte=(art.w//2,art.h//2)
        for rad in (137,153):
            pygame.draw.circle(schild,(*c,100),mitte,rad,3)
        w=0 if a.reduziert else a.zeit*.35
        punkte=[(round(mitte[0]+math.cos(w+j*math.tau/6)*150),round(mitte[1]+math.sin(w+j*math.tau/6)*150)) for j in range(6)]
        pygame.draw.polygon(schild,(*c,24),punkte)
        pygame.draw.polygon(schild,(*c,170),punkte,3);b.blit(schild,art)
    if s.hueter_lp==0:
        abdunkeln=pygame.Surface(art.size,pygame.SRCALPHA);abdunkeln.fill((7,13,31,140));b.blit(abdunkeln,art)
    if not a.reduziert and s.hueter_lp:
        for j in range(24):
            x=art.x+int((j*91+9*a.zeit)%art.width)
            y=art.y+int((j*53-a.zeit*(13+j%4*5))%art.height)
            pygame.draw.circle(b,c,(x,y),2+j%3)
        if s.hueter_phase==2:
            for j in range(3):
                pygame.draw.ellipse(b,GEFAHR,pygame.Rect(art.x+18+j*11,art.bottom-100-j*13,art.width-36-j*22,80+j*8),2)
    b.set_clip(maske)
    pygame.draw.rect(b,GEFAHR if s.hueter_phase==2 else c,art,3,border_radius=12)
    if treffer:
        _text(d,b,f"−{a.popup_schritt.hueter_schaden}",(art.centerx,art.y+48),42,GOLD,250,True)
    if s.hueter_lp==0:
        d.glas(b,pygame.Rect(art.x+28,art.centery-25,art.width-56,60),GOLD)
        _text(d,b,t("boss.besiegt"),(art.centerx,art.centery+3),24,GOLD,art.width-75,True)

    # Telegraphiert Schaden, Phasenwechsel und eine konkrete Verteidigungsoption.
    info=pygame.Rect(581,118,261,423);d.glas(b,info,c)
    gefahr=s.hueter_lp>0 and s.hueter_angriff_zaehler==1
    _text(d,b,t("boss.besiegt") if s.hueter_lp==0 else t("boss.phase",phase=s.hueter_phase),(598,132),18,GEFAHR if s.hueter_phase==2 else c,228)
    if s.hueter_lp:
        if s.hueter_phase==2:_text(d,b,t("boss.wut"),(598,157),16,GEFAHR,225)
        _text(d,b,t("boss.angriff."+str(i)),(598,185),19,c,228)
        warnt=pygame.Rect(595,214,233,66)
        pygame.draw.rect(b,(79,28,49) if gefahr else (19,42,66),warnt,border_radius=10)
        pygame.draw.rect(b,GEFAHR if gefahr else c,warnt,2,border_radius=10)
        _text(d,b,t("boss.naechster_ein" if gefahr else "boss.naechster",zahl=s.hueter_angriff_zaehler),(711,229),15,WEISS,220,True)
        _text(d,b,t("boss.drohschaden",lp=s.hueter_angriffsschaden),(711,259),20,GEFAHR if gefahr else c,220,True)
        if gefahr and not a.reduziert:
            pygame.draw.rect(b,(255,160,169),warnt.inflate(6,6),1+int(2*(1+math.sin(a.zeit*4))),border_radius=12)
        d.text(b,t("boss.abwehr"),(598,295),16,GOLD)
        d.portraet(b,pygame.Rect(599,322,48,48),s.hueter_typ,reduziert=True)
        _text(d,b,t("figur."+str(s.hueter_typ)),(656,327),18,FARBEN_FIGUREN[s.hueter_typ],170)
        _text(d,b,t("boss.schwaeche"),(656,349),12,WEISS,170)
        d.text_umgebrochen(b,t("boss.abwehr_hilfe"),(598,380),228,14,WEISS)
        d.spezialsymbol(b,(609,469),12,s.hueter_kraft)
        _text(d,b,t("spezial."+s.hueter_kraft),(630,460),14,GOLD,199)
        if s.hueter_felder:
            _text(d,b,t("boss.fluch_aktiv",zahl=len(s.hueter_felder)),(598,484),12,(221,157,255),226)
        if s.hueter_schild:
            _text(d,b,t("boss.schild"),(598,505),15,CYAN,226)
        else:_text(d,b,t("boss.offen"),(598,505),15,c,226)
    else:
        d.text_umgebrochen(b,t("boss.restziele"),(598,188),230,19,WEISS)

    # Ziele und Inventar bleiben während des gesamten Kampfes sichtbar.
    d.glas(b,pygame.Rect(27,641,541,59),CYAN)
    _text(d,b,t("spiel.punkte"),(43,650),14,WEISS)
    _text(d,b,f"{s.punkte}/{level.punkteziel}",(43,671),19,GOLD,155)
    for j,schwelle in enumerate(level.sterne):
        x=249+j*115;d.stern(b,(x,656),10,s.ziel_erreicht and s.punkte>=schwelle)
        _text(d,b,str(schwelle),(x,679),14,WEISS,105,True)
    d.glas(b,pygame.Rect(581,550,207,150),CYAN)
    _text(d,b,t("boss.ziele"),(596,559),17,CYAN,180)
    y=587
    for typ,menge in level.sammelziele.items():
        _text(d,b,t("spiel.sammeln",name=t("figur."+str(typ)),aktuell=s.gesammelt.get(typ,0),ziel=menge),(596,y),14,FARBEN_FIGUREN[typ],181);y+=22
    if level.hindernisziel:
        _text(d,b,t("spiel.hindernisse",aktuell=s.entfernte_hindernisse,ziel=level.hindernisziel),(596,y),14,CYAN,181);y+=22
    _text(d,b,t("boss.besiegt" if s.hueter_lp==0 else "boss.besiege"),(596,y),14,GOLD,181)
    from spiel.anwendung import POWERUPS
    for j,produkt in enumerate(POWERUPS):
        r=pygame.Rect(802+j*137,550,128,62)
        d.glas(b,r,GOLD if a._hover(r) or (a.hammer_zielauswahl and produkt=="hammer") else CYAN)
        d.powerup_symbol(b,pygame.Rect(r.x+8,r.y+12,38,38),produkt)
        _text(d,b,t("powerup.kurz."+produkt),(r.x+49,r.y+12),13,WEISS,74)
        _text(d,b,f"{j+1}  ×{a.speicherung.daten['inventar'][produkt]}",(r.x+49,r.y+35),14,GOLD,73)
    if s.ziel_erreicht and not s.beendet:
        d.taste(b,a.abschluss_rechteck,t("spiel.abschliessen"),True,bool(a.animationsschritte),groesse=17)
    else:
        _text(d,b,t("boss.sternhilfe"),(1014,644),15,GOLD,418,True)
        _text(d,b,t("boss.plan",punkte=level.punkteziel//4),(1014,670),14,WEISS,418,True)
    if a.status_zeit>0 and a.status_schluessel:
        _text(d,b,t(a.status_schluessel,**a.status_werte),(640,709),14,GOLD,1240,True)
    a._zeichne_spieloverlays()
    if not a.kapitel_intro and not a.boss_tutorial_sichtbar and a.screen=="spiel" and not a.wandel_zeit and not a.cutin_zeit:
        _angriffsbild(a,i,c)
