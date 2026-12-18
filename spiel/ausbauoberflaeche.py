"""Interaktive Stadt, Talentbaum und neue filmische Kampfszenen."""
import math
import pygame
from spiel.darstellung import CYAN,GOLD,WEISS,FARBEN_FIGUREN
from spiel.ausbau import GEBAEUDE,RESSOURCEN,TALENTE,bau_status,stadt_kosten,talent_status,talentpunkte
from spiel.weltoberflaeche import ZURUECK,_fit

STADT_ANKER=((247,270),(477,270),(726,270),(239,489),(477,489),(736,489))
STADT_FELDER=tuple(pygame.Rect(x-87,y-150,174,174) for x,y in STADT_ANKER)
STADT_BAU=pygame.Rect(960,551,280,53)
TALENT_TASTE=pygame.Rect(40,635,245,48)
TALENT_KARTEN=(pygame.Rect(620,114,420,155),pygame.Rect(400,341,405,198),pygame.Rect(825,341,405,198))
TALENT_LINKS=pygame.Rect(44,555,55,48)
TALENT_RECHTS=pygame.Rect(315,555,55,48)
BT_SKIP=pygame.Rect(190,580,205,49)
BT_NEXT=pygame.Rect(892,580,205,49)
BT_WAHL=(pygame.Rect(565,364,526,61),pygame.Rect(565,438,526,61))
FARBEN=((211,164,103),(111,221,255),(223,147,255))

def ressourcenleiste(a,werte,x,y,abstand=160,plus=False):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    for i,k in enumerate(RESSOURCEN):
        px=x+i*abstand;c=FARBEN[i]
        # Gezeichnete Symbole bleiben auch auf Systemen ohne Emoji-Schrift sichtbar.
        if i==0:
            pygame.draw.rect(b,c,(px,y+3,23,17),border_radius=4)
            pygame.draw.ellipse(b,(121,80,54),(px+15,y+3,10,17),2)
        elif i==1:
            pygame.draw.polygon(b,c,[(px+12,y),(px+23,y+9),(px+12,y+23),(px+2,y+9)])
            pygame.draw.line(b,WEISS,(px+12,y),(px+12,y+20),1)
        else:
            d.stern(b,(px+12,y+11),12,True)
        _fit(d,('+' if plus else '')+str(werte.get(k,0))+' '+t('stadt.res.'+k),b,(px+30,y+2),16,c,abstand-32)

def _status(a,x,y,breite):
    if a.status_zeit>0 and a.status_schluessel:
        _fit(a.darstellung,a.uebersetzung(a.status_schluessel,**a.status_werte),a.zeichenflaeche,(x,y),16,GOLD,breite,True)

def zeichne_stadt(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    daten=a.speicherung.daten['stadt'];stufen=daten['gebaeude']
    d.hintergrund(b,a.zeit,a.reduziert,'himmel')
    d.text(b,t('stadt.titel'),(24,18),32,GOLD)
    d.text(b,t('stadt.untertitel'),(25,60),17,WEISS)
    d.glas(b,pygame.Rect(710,20,545,63),CYAN)
    ressourcenleiste(a,daten['ressourcen'],725,40,175)
    karte=pygame.Rect(20,101,910,512)
    d.ausschnitt(b,'stadt.jpg',karte)
    pygame.draw.rect(b,CYAN,karte,2,border_radius=8)
    alt=b.get_clip();b.set_clip(karte)
    for i,(x,y) in enumerate(STADT_ANKER):
        k=GEBAEUDE[i];stufe=stufen[k];fokus=i==a.stadt_fokus
        farbe=GOLD if fokus else CYAN
        pygame.draw.ellipse(b,farbe,(x-70,y-22,140,38),3 if fokus else 1)
        if stufe:
            breite=122+stufe*13
            d.bild(b,f'gebaeude_{i}.png',pygame.Rect(x-breite//2,y-breite,breite,breite))
            if not a.reduziert:
                for j in range(stufe*3):
                    px=x-55+(j*39)%110;py=y-int((j*23+a.zeit*15)%118)
                    pygame.draw.circle(b,GOLD,(px,py),2)
        else:
            r=pygame.Rect(x-26,y-52,52,52);d.glas(b,r,farbe)
            pygame.draw.line(b,farbe,(x-12,y-26),(x+12,y-26),3)
            pygame.draw.line(b,farbe,(x,y-38),(x,y-14),3)
        r=pygame.Rect(x-86,y+4,172,43);d.glas(b,r,farbe)
        _fit(d,t('stadt.name.'+k),b,(x,y+15),14,WEISS,164,True)
        for j in range(3):d.stern(b,(x-15+j*15,y+34),6,j<stufe)
    b.set_clip(alt)
    i=a.stadt_fokus;k=GEBAEUDE[i];stufe=stufen[k];status=bau_status(daten,k)
    d.glas(b,pygame.Rect(945,101,310,512),GOLD)
    _fit(d,t('stadt.name.'+k),b,(1100,129),24,GOLD,290,True)
    d.bild(b,f'gebaeude_{i}.png',pygame.Rect(1020,150,160,160))
    d.text(b,t('stadt.stufe',stufe=stufe),(1100,320),17,CYAN,True)
    d.text_umgebrochen(b,t('stadt.effekt.'+k),(962,351),276,17,WEISS)
    kosten=stadt_kosten(k,stufe)
    if kosten:
        d.text(b,t('stadt.kosten'),(962,416),16,GOLD)
        for j,ress in enumerate(RESSOURCEN):
            farbe=FARBEN[j] if daten['ressourcen'][ress]>=kosten[ress] else (255,125,133)
            d.text(b,t('stadt.res.'+ress),(964,446+j*27),15,farbe)
            d.text(b,str(kosten[ress]),(1204,446+j*27),15,farbe)
    d.taste(b,STADT_BAU,t(status),a._hover(STADT_BAU),status not in ('stadt.bauen','stadt.ausbauen'),groesse=17)
    d.taste(b,ZURUECK,t('menue.zurueck'),a._hover(ZURUECK),groesse=17)
    d.glas(b,pygame.Rect(20,630,1040,54),CYAN)
    _fit(d,t('stadt.hilfe'),b,(36,648),16,WEISS,1010)
    _status(a,640,692,1050)

def zeichne_talente(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    typ=a.sammlung_fokus;daten=a.speicherung.daten;c=FARBEN_FIGUREN[typ]
    d.hintergrund(b,a.zeit,a.reduziert,'kosmos')
    schicht=pygame.Surface((1280,720),pygame.SRCALPHA);schicht.fill((5,12,30,125));b.blit(schicht,(0,0))
    d.text(b,t('talent.titel'),(35,21),33,GOLD)
    d.text(b,t('talent.hilfe'),(36,65),16,WEISS)
    d.glas(b,pygame.Rect(35,111,343,503),c)
    d.ausschnitt(b,f'aktion_{typ}.jpg',pygame.Rect(48,126,317,317))
    d.text(b,t('figur.'+str(typ)),(206,467),26,c,True)
    d.text(b,t('talent.punkte',punkte=talentpunkte(daten,typ)),(206,505),19,GOLD,True)
    d.taste(b,TALENT_LINKS,'‹',a._hover(TALENT_LINKS),groesse=27)
    d.taste(b,TALENT_RECHTS,'›',a._hover(TALENT_RECHTS),groesse=27)
    if daten['avatar']==typ:d.text(b,t('sammlung.aktiv'),(206,578),15,CYAN,True)
    for i in (1,2):
        r=TALENT_KARTEN[i];root=TALENT_KARTEN[0]
        pygame.draw.lines(b,c,False,[root.midbottom,(root.centerx,305),(r.centerx,305),r.midtop],3)
    for i,k in enumerate(TALENTE):
        r=TALENT_KARTEN[i];rang=daten['talente'][str(typ)][k];status=talent_status(daten,typ,k)
        d.glas(b,r,GOLD if a.talent_fokus==i else c)
        d.text(b,t('talent.name.'+k),(r.x+20,r.y+13),21,c)
        d.text(b,f'{rang}/2',(r.right-57,r.y+15),17,GOLD)
        key='talent.effekt.'+k+('.'+str(typ) if k=='sigill' else '')
        d.text_umgebrochen(b,t(key),(r.x+20,r.y+49),r.w-40,16,WEISS)
        taste=pygame.Rect(r.x+18,r.bottom-48,r.w-36,37)
        d.taste(b,taste,t(status),a._hover(r),status!='talent.lernen',groesse=15)
    d.glas(b,pygame.Rect(400,549,830,62),CYAN)
    _fit(d,t('talent.aktiv_hilfe'),b,(416,571),16,WEISS,800)
    d.taste(b,ZURUECK,t('menue.zurueck'),a._hover(ZURUECK),groesse=17)
    _status(a,640,685,1050)

def zeichne_boss_tutorial(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    dunkel=pygame.Surface((1280,720),pygame.SRCALPHA);dunkel.fill((5,10,30,225));b.blit(dunkel,(0,0))
    p=a.boss_tutorial_seite
    d.glas(b,pygame.Rect(160,63,960,592),GOLD)
    d.ausschnitt(b,'boss_0.jpg',pygame.Rect(182,86,352,458))
    d.text(b,t('bt.titel'),(558,91),28,GOLD)
    d.text(b,t('bt.seite',zahl=p+1),(558,131),16,CYAN)
    d.text(b,t(f'bt.kopf.{p}'),(558,177),23,WEISS)
    d.text_umgebrochen(b,t(f'bt.text.{p}'),(558,219),536,19,WEISS)
    if p==1:
        for i,r in enumerate(BT_WAHL):
            d.taste(b,r,t(f'bt.wahl.{i}'),a._hover(r) or (i==0 and a.boss_quiz==1),groesse=17)
        if a.boss_quiz:
            _fit(d,t('bt.richtig' if a.boss_quiz==1 else 'bt.falsch'),b,(828,526),16,CYAN if a.boss_quiz==1 else GOLD,520,True)
    d.taste(b,BT_SKIP,t('bt.skip'),a._hover(BT_SKIP),groesse=17)
    d.taste(b,BT_NEXT,t('bt.fertig' if p==2 else 'bt.weiter'),a._hover(BT_NEXT),p==1 and a.boss_quiz!=1,groesse=17)

def zeichne_cutins(a):
    if a.reduziert or a.screen!='spiel':return
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    if a.wandel_zeit>0:
        u=a.wandel_zeit/1.35;c=(255,113,151);i=a.spiel.hueter_index
        d.ausschnitt(b,f'boss_wandel_{i}.jpg',pygame.Rect(0,0,1280,720))
        schleier=pygame.Surface((1280,720),pygame.SRCALPHA);schleier.fill((7,4,22,155));b.blit(schleier,(0,0))
        bild=pygame.Rect(285,8,710,710)
        d.bild(b,f'boss_wandel_{i}.jpg',bild)
        pygame.draw.rect(b,c,bild,3)
        r=pygame.Rect(0,530,1280,170)
        schicht=pygame.Surface(r.size,pygame.SRCALPHA);schicht.fill((14,5,32,220));b.blit(schicht,r)
        d.text(b,t('boss.wandel'),(640,568),38,c,True)
        d.text(b,t(f'hueter.{i+1}'),(640,632),30,GOLD,True)
        return
    if a.cutin_zeit<=0:return
    p=1-a.cutin_zeit/1.05;c=FARBEN_FIGUREN[a.cutin_typ]
    schicht=pygame.Surface((1280,720),pygame.SRCALPHA);schicht.fill((7,13,35,135));b.blit(schicht,(0,0))
    x=round(-340*max(0,1-p*6));r=pygame.Rect(x,135,440,440)
    d.ausschnitt(b,f'aktion_{a.cutin_typ}.jpg',r)
    pygame.draw.rect(b,c,r,4)
    for j in range(10):
        y=105+j*55
        pygame.draw.line(b,c,(450+int(p*100),y),(1180,y-30),1+j%2)
    d.glas(b,pygame.Rect(478,254,765,207),c)
    _fit(d,t('cutin.titel'),b,(858,292),23,GOLD,700,True)
    _fit(d,t('figur.'+str(a.cutin_typ)),b,(858,351),43,c,700,True)
    _fit(d,t('spezial.'+a.cutin_art),b,(858,412),29,WEISS,700,True)
