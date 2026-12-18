"""Lebendige Kapitelkarte, Startbildschirm und Avatar-/Missionsansichten."""
import math
import pygame
from spiel.darstellung import BREITE, HOEHE, CYAN, GOLD, WEISS, FARBEN_FIGUREN
from spiel.audio import WELTMUSIK
from spiel.fortschritt import ERFOLGE, TAGESZIELE, tagesstand, statis, spieler_xp, rang, rahmen_stufe

MENUE_TASTEN=(pygame.Rect(45,219,415,59),
    pygame.Rect(45,353,199,53),pygame.Rect(260,353,200,53),
    pygame.Rect(45,415,199,53),pygame.Rect(260,415,200,53),
    pygame.Rect(45,477,199,53),pygame.Rect(260,477,200,53),
    pygame.Rect(45,539,199,53),pygame.Rect(260,539,200,53),
    pygame.Rect(45,286,415,57))
MENUE_SCHLUESSEL=("menue.start","menue.weltkarte","menue.sammlung","menue.missionen_kurz",
                 "menue.shop","menue.bestliste","menue.einstellungen","modus.titel","menue.beenden","menue.stadt")
WELTFARBEN=((255,149,201),(111,237,164),(105,213,255),(159,205,255),(190,159,255))
WELTTHEMEN=("kirschblueten","wald","unterwasser","himmel","kosmos")
# Ankerpunkte liegen auf den fünf gemalten Inseln; rechteckige Klickzonen bleiben stabil.
KARTEN_PUNKTE=((95,459),(166,427),(236,451),(299,390),
               (308,250),(378,214),(451,232),(525,184),
               (501,450),(575,491),(651,486),(734,438),
               (717,239),(790,213),(863,232),(944,183),
               (1016,350),(1086,391),(1158,379),(1220,315))
LEVEL_TASTEN=tuple(pygame.Rect(x-30,y-30,60,67) for x,y in KARTEN_PUNKTE)
WELT_TITEL=((162,352),(422,140),(640,398),(830,140),(1118,266))
SAMMEL_TASTEN=tuple(pygame.Rect(40+i*173,145,164,202) for i in range(7))
SAMMLUNG_AVATAR=pygame.Rect(900,532,268,55)
ZURUECK=pygame.Rect(1080,635,155,48)
INTRO_OK=pygame.Rect(820,539,300,58)
MUSIK_TASTE=pygame.Rect(790,632,155,50)
MUSIK_WELTEN=(*WELTTHEMEN,"boss")
MUSIK_ZEILEN=tuple(pygame.Rect(70,117+i*83,1140,75) for i in range(6))
WELTMUSIK_DAUERN=("2:40","2:28","3:00","2:20","2:49","1:26")


def _fit(d,text,bild,position,groesse,farbe,breite,zentriert=False):
    while groesse>11 and d.schrift(groesse).size(text)[0]>breite: groesse-=1
    return d.text(bild,text,position,groesse,farbe,zentriert)


def _diamant(ziel,mitte,r,farbe,gefuellt=True):
    x,y=mitte
    pygame.draw.polygon(ziel,farbe,[(x,y-r),(x+r*.75,y),(x,y+r),(x-r*.75,y)],0 if gefuellt else 2)


def _rahmen(d,ziel,rect,typ,xp):
    farbe=(FARBEN_FIGUREN[typ],(160,226,245),GOLD)[rahmen_stufe(xp)]
    pygame.draw.rect(ziel,farbe,rect.inflate(6,6),3,border_radius=13)
    if rahmen_stufe(xp)>0:
        for x,y in (rect.topleft,rect.topright,rect.bottomleft,rect.bottomright):
            _diamant(ziel,(x,y),5,farbe)


def _menue_icon(b,i,x,y,c):
    """Kleine handgezeichnete Funktionszeichen statt unzuverlässiger Emoji-Glyphen."""
    if i==0:pygame.draw.polygon(b,c,[(x-7,y-12),(x+12,y),(x-7,y+12)])
    elif i==1:
        pygame.draw.lines(b,c,True,[(x-12,y-8),(x-4,y-12),(x+5,y-7),(x+13,y-12),(x+13,y+8),(x+5,y+12),(x-4,y+7),(x-12,y+11)],2)
        for dx in (-4,5):pygame.draw.line(b,c,(x+dx,y-9),(x+dx,y+9),1)
    elif i==2:
        for dx in (-7,7):
            pygame.draw.circle(b,c,(x+dx,y-5),5,2)
            pygame.draw.arc(b,c,(x+dx-7,y,14,14),0,math.pi,2)
    elif i==3:
        pygame.draw.rect(b,c,(x-10,y-12,20,24),2,border_radius=3)
        for j in range(3):pygame.draw.line(b,c,(x-5,y-5+j*5),(x+5,y-5+j*5),2)
    elif i==4:
        pygame.draw.rect(b,c,(x-11,y-6,22,18),2,border_radius=3);pygame.draw.arc(b,c,(x-6,y-15,12,16),0,math.pi,2)
    elif i==5:
        pygame.draw.polygon(b,c,[(x-10,y-11),(x+10,y-11),(x+6,y+1),(x,y+5),(x-6,y+1)],2)
        pygame.draw.line(b,c,(x,y+5),(x,y+12),2);pygame.draw.line(b,c,(x-7,y+12),(x+7,y+12),2)
    elif i==6:
        pygame.draw.circle(b,c,(x,y),10,2);pygame.draw.circle(b,c,(x,y),4,2)
        for j in range(8):
            w=j*math.tau/8;pygame.draw.line(b,c,(x+math.cos(w)*10,y+math.sin(w)*10),(x+math.cos(w)*14,y+math.sin(w)*14),3)
    elif i==7:
        _diamant(b,(x,y),12,c,False);_diamant(b,(x,y),5,c)
    elif i==9:
        pygame.draw.rect(b,c,(x-11,y-3,22,15),2);pygame.draw.polygon(b,c,[(x-14,y-3),(x,y-15),(x+14,y-3)],2);pygame.draw.rect(b,c,(x-3,y+3,6,9),2)
    else:
        pygame.draw.arc(b,c,(x-11,y-11,22,22),math.pi*.2,math.pi*1.8,2)
        pygame.draw.line(b,c,(x+1,y),(x+14,y),2);pygame.draw.lines(b,c,False,[(x+8,y-6),(x+14,y),(x+8,y+6)],2)

def zeichne_hauptmenue(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    daten=a.speicherung.daten
    d.hintergrund(b,a.zeit,a.reduziert,"kosmos")
    # Vollflächiges neues Ensemble-Motiv. Das ursprüngliche Cover bleibt unverändert.
    verschiebung=0 if a.reduziert else round(math.sin(a.zeit*.35)*5)
    d.ausschnitt(b,"hauptmenue.jpg",pygame.Rect(-8+verschiebung,-7,1296,734))
    if not a.reduziert:
        d.weltatmosphaere(b,a.zeit,"kirschblueten")
        for j in range(24):
            x=round((j*193+a.zeit*(11+j%5))%BREITE);y=round((j*137-a.zeit*8)%HOEHE)
            pygame.draw.circle(b,(220,244,255),(x,y),1+j%2)
    # Dunkler Verlauf statt eines undurchsichtigen Menüblocks.
    for j in range(55):
        schicht=pygame.Surface((10,HOEHE),pygame.SRCALPHA)
        schicht.fill((5,15,37,max(0,200-int(j*3.6))))
        b.blit(schicht,(j*10,0))
    cover=pygame.Rect(42,40,418,167)
    d.bild(b,"kizuna_cover.png",cover)
    for i,(rect,key) in enumerate(zip(MENUE_TASTEN,MENUE_SCHLUESSEL)):
        aktiv=i==a.fokus or a._hover(rect);akzent=GOLD if i in (0,9) else CYAN if aktiv else (120,170,208)
        d.glas(b,rect,akzent)
        if i in (0,9):
            innen=pygame.Surface(rect.size,pygame.SRCALPHA)
            pygame.draw.rect(innen,(33,127,158,105),innen.get_rect(),border_radius=14);b.blit(innen,rect)
            pygame.draw.rect(b,GOLD,rect,2,border_radius=14)
            if not a.reduziert:
                p=(a.zeit*.28)%1;leuchten=pygame.Surface(rect.size,pygame.SRCALPHA)
                x=round(p*(rect.w+80)-40)
                pygame.draw.polygon(leuchten,(255,255,255,30),[(x-30,rect.h),(x+5,0),(x+35,0),(x,rect.h)])
                b.blit(leuchten,rect)
        elif aktiv:pygame.draw.rect(b,CYAN,rect,2,border_radius=13)
        _menue_icon(b,i,rect.x+24,rect.centery,akzent)
        _fit(d,t(key),b,(rect.x+47,rect.centery-(13 if i==0 else 10)),25 if i in (0,9) else 17,WEISS,rect.w-58)
    # Charakterdialog bleibt erhalten, ohne das neue große Motiv zu verdecken.
    typ=int(a.zeit//9)%7 if not a.reduziert else daten["avatar"]
    farbe=FARBEN_FIGUREN[typ]
    r=pygame.Rect(680,596,554,104);d.glas(b,r,farbe)
    portr=pygame.Rect(694,609,78,78);d.portraet(b,portr,typ,a.zeit,reduziert=a.reduziert)
    _rahmen(d,b,portr,typ,daten["figuren_xp"][str(typ)])
    d.text(b,t(f"figur.{typ}"),(788,606),19,farbe)
    _fit(d,t(f"figur.rolle.{typ}"),b,(920,609),13,(192,223,243),295)
    d.text_umgebrochen(b,t(f"figur.dialog.{typ}"),(788,634),429,15,WEISS)
    # Profil, Rang und Ressourcen kompakt am oberen bzw. unteren Rand.
    xp=spieler_xp(daten);stufe,stand,ziel=rang(xp);stats=statis(daten)
    d.glas(b,pygame.Rect(45,617,415,82),CYAN)
    d.portraet(b,pygame.Rect(55,630,56,56),daten["avatar"],reduziert=True)
    d.text(b,t("profil.rang",stufe=stufe),(124,628),15,GOLD)
    d.fortschrittsbalken(b,pygame.Rect(124,656,152,8),stand/ziel,farbe)
    d.text(b,f"{stand}/{ziel} XP",(124,673),12,WEISS)
    d.stern(b,(300,637),9,True);d.text(b,f"{stats['sterne']}/60",(316,630),15,GOLD)
    _fit(d,t("menue.muenzen",muenzen=daten["muenzen"]),b,(294,662),15,GOLD,154)
    from spiel.anwendung import PROFIL_TASTE
    d.taste(b,PROFIL_TASTE,t("profil.aktuell",name=daten["spielername"]),a._hover(PROFIL_TASTE),groesse=17)
    a._sprache_taste()

def _pfadpunkte(start,ende):
    """Sanfte Bögen statt gerader Linien quer über das Kartenbild."""
    x,y=start;u,v=ende
    w=(u-x)*.12 if abs(v-y)>100 else 18
    return [(round(x+(u-x)*k/24),round(y+(v-y)*k/24-math.sin(math.pi*k/24)*w)) for k in range(25)]

def _schloss(b,x,y,c):
    pygame.draw.arc(b,c,(x-6,y-9,12,13),0,math.pi,2)
    pygame.draw.rect(b,c,(x-8,y-2,16,12),2,border_radius=2)
    pygame.draw.circle(b,c,(x,y+3),2)

def zeichne_weltkarte(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    daten=a.speicherung.daten;freigabe=daten["freigeschaltet"];s=statis(daten)
    d.hintergrund(b,a.zeit,a.reduziert,"kosmos")
    d.ausschnitt(b,"weltenkarte.jpg",pygame.Rect(0,0,BREITE,HOEHE))
    schicht=pygame.Surface((BREITE,HOEHE),pygame.SRCALPHA);schicht.fill((3,16,39,35));b.blit(schicht,(0,0))
    if not a.reduziert:
        for i in range(55):
            x=int((i*179+a.zeit*(5+i%5))%BREITE);y=int((i*83+math.sin(a.zeit*.65+i)*10)%HOEHE)
            pygame.draw.circle(b,(200,244,255),(x,y),1+i%2)
    d.glas(b,pygame.Rect(24,18,1232,86),CYAN)
    a._zeichne_kopfzeile(t("menue.weltkarte"),t("level.fortschritt",abgeschlossen=s["siege"]))
    d.stern(b,(1110,49),24,True);d.text(b,f"{s['sterne']}/60",(1144,35),25,GOLD)
    # Leuchtende freigeschaltete Reisewege, zurückhaltende gesperrte Pfade.
    for i in range(19):
        pts=_pfadpunkte(KARTEN_PUNKTE[i],KARTEN_PUNKTE[i+1])
        offen=freigabe>=i+2;farbe=WELTFARBEN[i//4]
        if offen:
            pygame.draw.lines(b,(12,41,71),False,pts,7)
            pygame.draw.lines(b,farbe,False,pts,3)
            if not a.reduziert:
                pos=pts[int((a.zeit*10+i*3)%len(pts))]
                pygame.draw.circle(b,GOLD,pos,5)
        else:
            for j in range(1,len(pts),3):
                pygame.draw.circle(b,(12,41,71),pts[j],3)
                pygame.draw.circle(b,(180,211,228),pts[j],1)
    for i,(x,y) in enumerate(WELT_TITEL):
        c=WELTFARBEN[i];offen=freigabe>=i*4+1
        r=pygame.Rect(x-111,y-14,222,31);d.glas(b,r,c if offen else (106,139,168))
        _fit(d,t(f"kapitel.{i+1}"),b,r.center,16,c if offen else WEISS,r.w-12,True)
    for i,(x,y) in enumerate(KARTEN_PUNKTE):
        nummer=i+1;welt=i//4;c=WELTFARBEN[welt];aktiv=nummer<=freigabe
        boss=i%4==3;sterne=daten["sterne"].get(str(nummer),0)
        fokus=a.level_fokus==i or a._hover(LEVEL_TASTEN[i])
        farbe=c if aktiv else (132,153,186)
        radius=25 if boss else 22
        if aktiv and nummer==freigabe and not a.reduziert:
            p=(math.sin(a.zeit*3)+1)/2
            pygame.draw.circle(b,GOLD,(x,y),radius+5+round(p*7),2)
        pygame.draw.circle(b,(9,24,49),(x,y+3),radius+4)
        pygame.draw.circle(b,(14,37,67),(x,y),radius)
        if boss:
            r=pygame.Rect(x-21,y-21,42,42)
            # Der Wächter ist als eigenes Siegel auf der Weltkarte erkennbar.
            d.ausschnitt(b,f"boss_{welt}.jpg",r)
            if not aktiv:
                maske=pygame.Surface(r.size,pygame.SRCALPHA);maske.fill((6,16,41,140));b.blit(maske,r)
            pygame.draw.rect(b,farbe,r,2,border_radius=4)
        pygame.draw.circle(b,GOLD if boss and aktiv else farbe,(x,y),radius+2,2)
        if fokus:pygame.draw.circle(b,WEISS,(x,y),radius+6,2)
        if not aktiv:
            _schloss(b,x,y-2,WEISS)
            d.text(b,str(nummer),(x,y+18),12,WEISS,True)
        elif boss:
            r=pygame.Rect(x-15,y+9,30,18);pygame.draw.rect(b,(12,24,44),r,border_radius=5)
            d.text(b,str(nummer),r.center,14,GOLD,True)
        else:d.text(b,str(nummer),(x,y),21,WEISS,True)
        # Sterne bleiben kompakt sichtbar, ein ausgefüllter Stern markiert den Erfolg.
        for j in range(3):d.stern(b,(x-14+j*14,y+radius+7),6,sterne>j)
    vorschau=next((i for i,r in enumerate(LEVEL_TASTEN) if a._hover(r)),a.level_fokus)
    level=a.level_liste[vorschau];rekord=daten["bestwerte"].get(str(level.nummer),0)
    d.glas(b,pygame.Rect(24,614,1232,88),CYAN)
    boss=level.nummer%4==0
    titel=t("spiel.level",nummer=level.nummer)+"  •  "+(t("hueter."+str((level.nummer-1)//4+1)) if boss else t(level.kapitel))
    _fit(d,titel,b,(45,626),20,GOLD if boss else WEISS,695)
    text=t("level.drei_sterne",punkte=level.sterne[2])+"  •  "+t("level.rekord",punkte=rekord)
    _fit(d,text,b,(45,659),15,WEISS,695)
    d.taste(b,MUSIK_TASTE,t("musik.player"),a._hover(MUSIK_TASTE),groesse=16)
    shop=pygame.Rect(955,632,135,50);zurueck=pygame.Rect(1100,632,135,50)
    d.taste(b,shop,t("menue.shop"),a._hover(shop),groesse=17)
    d.taste(b,zurueck,t("menue.zurueck"),a._hover(zurueck),groesse=17)
    if a.status_zeit>0 and a.status_schluessel:
        r=pygame.Rect(375,566,530,38);d.glas(b,r,GOLD)
        _fit(d,t(a.status_schluessel,**a.status_werte),b,r.center,15,GOLD,r.w-20,True)

def zeichne_sammlung(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    daten=a.speicherung.daten
    d.hintergrund(b,a.zeit,a.reduziert,"kosmos")
    a._zeichne_kopfzeile(t("menue.sammlung"),t("sammlung.untertitel"))
    for typ,rect in enumerate(SAMMEL_TASTEN):
        xp=daten["figuren_xp"][str(typ)];lvl,stand,ziel=rang(xp,90)
        farbe=FARBEN_FIGUREN[typ]
        d.glas(b,rect,farbe)
        portr=pygame.Rect(rect.x+19,rect.y+12,126,126)
        d.portraet(b,portr,typ,a.zeit,reduziert=a.reduziert)
        _rahmen(d,b,portr,typ,xp)
        d.text(b,t(f"figur.{typ}"),(rect.centerx,rect.y+153),18,farbe,True)
        d.text(b,t("profil.rang",stufe=lvl),(rect.centerx,rect.y+177),13,WEISS,True)
        if typ==daten["avatar"]:d.stern(b,(rect.right-15,rect.y+14),10,True)
        if typ==a.sammlung_fokus or a._hover(rect):
            pygame.draw.rect(b,CYAN,rect,3,border_radius=14)
    typ=a.sammlung_fokus;xp=daten["figuren_xp"][str(typ)];lvl,stand,ziel=rang(xp,90)
    d.glas(b,pygame.Rect(40,373,1190,232),FARBEN_FIGUREN[typ])
    portr=pygame.Rect(62,397,184,184);d.portraet(b,portr,typ,a.zeit,reduziert=a.reduziert);_rahmen(d,b,portr,typ,xp)
    d.text(b,t(f"figur.{typ}"),(276,397),29,FARBEN_FIGUREN[typ])
    d.text(b,t(f"figur.rolle.{typ}"),(278,439),18,CYAN)
    d.text_umgebrochen(b,t(f"figur.dialog.{typ}"),(278,473),540,17,WEISS)
    d.text(b,t("sammlung.band",xp=xp),(278,539),16,GOLD)
    d.fortschrittsbalken(b,pygame.Rect(278,567,505,13),stand/ziel,FARBEN_FIGUREN[typ])
    d.text(b,t("sammlung.rahmen",name=t("rahmen."+str(rahmen_stufe(xp)))),(856,405),17,GOLD)
    d.text_umgebrochen(b,t("sammlung.rahmen_hilfe"),(856,441),335,15,WEISS)
    d.taste(b,SAMMLUNG_AVATAR,t("sammlung.aktiv" if daten["avatar"]==typ else "sammlung.avatar"),a._hover(SAMMLUNG_AVATAR),daten["avatar"]==typ,groesse=17)
    from spiel.ausbauoberflaeche import TALENT_TASTE
    d.taste(b,TALENT_TASTE,t("talent.titel"),a._hover(TALENT_TASTE),groesse=17)
    from spiel.atelieroberflaeche import STORY_TASTE,KOSTUEM_TASTE
    d.taste(b,STORY_TASTE,t("story.titel"),a._hover(STORY_TASTE),groesse=17)
    key="kostuem.gesperrt" if xp<90 else "kostuem.standard" if typ in daten["kostueme"] else "kostuem.fest"
    d.taste(b,KOSTUEM_TASTE,t(key),a._hover(KOSTUEM_TASTE),xp<90,groesse=16)
    d.taste(b,ZURUECK,t("menue.zurueck"),a._hover(ZURUECK),groesse=17)


def zeichne_missionen(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    daten=a.speicherung.daten;mission=tagesstand(daten);werte=statis(daten)
    d.hintergrund(b,a.zeit,a.reduziert,"kosmos");a._zeichne_kopfzeile(t("menue.missionen"),t("mission.untertitel"))
    d.glas(b,pygame.Rect(40,130,482,470),CYAN)
    d.text(b,t("mission.taeglich"),(65,154),24,CYAN)
    for i,(k,ziel,bonus) in enumerate(TAGESZIELE):
        y=207+i*120;wert=min(ziel,mission[k]);fertig=k in mission["belohnt"]
        rect=pygame.Rect(62,y,438,100);d.glas(b,rect,GOLD if fertig else (75,151,192))
        d.text(b,t("mission."+k),(79,y+14),19,WEISS)
        d.text(b,f"{wert}/{ziel}",(419,y+16),17,CYAN)
        d.fortschrittsbalken(b,pygame.Rect(80,y+48,392,9),wert/ziel,GOLD if fertig else CYAN)
        d.text(b,t("mission.belohnt") if fertig else t("mission.bonus",muenzen=bonus),(79,y+67),16,GOLD)
    d.glas(b,pygame.Rect(546,130,684,470),(184,153,242))
    d.text(b,t("mission.erfolge"),(570,154),24,(218,183,255))
    for i,(name,typ,ziel) in enumerate(ERFOLGE):
        x=565+(i%2)*323;y=205+(i//2)*94
        wert=min(ziel,werte[typ]);rect=pygame.Rect(x,y,307,80)
        d.glas(b,rect,GOLD if wert>=ziel else (87,109,153))
        d.stern(b,(rect.x+28,rect.centery),18,wert>=ziel)
        _fit(d,t("erfolg."+name),b,(rect.x+54,y+9),16,WEISS,242)
        d.fortschrittsbalken(b,pygame.Rect(rect.x+54,y+38,219,8),wert/ziel,GOLD if wert>=ziel else CYAN)
        d.text(b,f"{wert}/{ziel}",(rect.x+54,y+53),12,GOLD if wert>=ziel else WEISS)
    d.taste(b,ZURUECK,t("menue.zurueck"),a._hover(ZURUECK),groesse=17)


def zeichne_intro(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    i=(a.level_nummer-1)//4
    if a.spiel and a.spiel.hueter_max:
        schicht=pygame.Surface((BREITE,HOEHE),pygame.SRCALPHA);schicht.fill((5,13,35,206));b.blit(schicht,(0,0))
        r=pygame.Rect(125,115,1030,503);farbe=WELTFARBEN[i];d.glas(b,r,farbe)
        ar=pygame.Rect(148,140,453,453);d.bild(b,f"boss_{i}.jpg",ar)
        pygame.draw.rect(b,farbe,ar,3,border_radius=13)
        if not a.reduziert:
            p=(math.sin(a.zeit*3.0)+1)/2
            for j in range(8):
                winkel=j*math.tau/8+a.zeit*.35
                _diamant(b,(round(ar.centerx+math.cos(winkel)*(ar.width*.49)),round(ar.centery+math.sin(winkel)*(ar.height*.49))),4+int(p*3),GOLD)
        d.text(b,t("hueter.kampf"),(635,163),20,GOLD)
        _fit(d,t(f"hueter.{i+1}"),b,(635,198),32,farbe,475)
        d.text_umgebrochen(b,t("hueter.intro."+str(i+1)),(635,247),467,19,WEISS)
        d.text_umgebrochen(b,t("hueter.schwach",name=t("figur."+str(a.spiel.hueter_typ))),(635,331),467,16,(194,223,248))
        d.text_umgebrochen(b,t("boss.intro_hilfe"),(635,392),467,16,WEISS)
        d.text(b,t("hueter.kraftbonus",name=t("spezial."+a.spiel.hueter_kraft)),(635,500),16,GOLD)
        d.taste(b,INTRO_OK,t("hueter.start"),True,groesse=20)
        return
    schicht=pygame.Surface((BREITE,HOEHE),pygame.SRCALPHA);schicht.fill((5,13,35,198));b.blit(schicht,(0,0))
    rect=pygame.Rect(125,115,1030,503);d.glas(b,rect,WELTFARBEN[i])
    d.ausschnitt(b,WELTTHEMEN[i]+".jpg",pygame.Rect(143,133,994,203))
    d.portraet(b,pygame.Rect(170,353,220,220),(2,5,0,1,3)[i],a.zeit,reduziert=a.reduziert)
    d.text(b,t(f"kapitel.{i+1}"),(420,354),30,WELTFARBEN[i])
    d.text(b,WELTMUSIK[WELTTHEMEN[i]][1],(422,397),17,GOLD)
    d.text_umgebrochen(b,t(f"geschichte.{i+1}"),(422,432),690,20,WEISS)
    d.taste(b,INTRO_OK,t("welt.weiter"),True,groesse=20)

def zeichne_soundtrack(a):
    """Alle fünf Weltstücke anhören, auch vor der Freischaltung einer Welt."""
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    d.hintergrund(b,a.zeit,a.reduziert, "kosmos" if a.musik_vorschau==5 else WELTTHEMEN[a.musik_vorschau])
    a._zeichne_kopfzeile(t("musik.player"),t("musik.player_hilfe"))
    for i,rect in enumerate(MUSIK_ZEILEN):
        thema=MUSIK_WELTEN[i];farbe=WELTFARBEN[i] if i<5 else GOLD
        aktiv=i==a.musik_vorschau
        d.glas(b,rect,farbe if aktiv else (80,134,170))
        d.ausschnitt(b,"boss_4.jpg" if i==5 else thema+".jpg",pygame.Rect(rect.x+9,rect.y+9,146,57))
        d.text(b,WELTMUSIK[thema][1],(rect.x+176,rect.y+10),21,farbe)
        d.text(b,t("hueter.kampf" if i==5 else f"kapitel.{i+1}"),(rect.x+177,rect.y+43),15,WEISS)
        d.text(b,WELTMUSIK_DAUERN[i],(rect.right-230,rect.y+26),19,WEISS)
        # Die Wiedergabeanzeige folgt dem tatsächlich geladenen Stück.
        spielt=aktiv and a.audio.musik_aktuell==thema and a.audio.musik_verfuegbar and not a.audio.stumm and a.audio.musik_lautstaerke>0 and not a.audio._musik_wechselt
        if spielt:
            for j in range(5):
                h=12 if a.reduziert else 8+round(15*(1+math.sin(a.zeit*4+j*1.6))/2)
                pygame.draw.rect(b,farbe,pygame.Rect(rect.right-160+j*8,rect.centery-h//2,5,h),border_radius=2)
            d.text(b,t("musik.spielt"),(rect.right-105,rect.y+27),15,farbe)
        else:
            x,y=rect.right-78,rect.centery
            pygame.draw.polygon(b,farbe,[(x-7,y-10),(x-7,y+10),(x+10,y)])
        if aktiv or a._hover(rect):
            pygame.draw.rect(b,farbe,rect,2,border_radius=14)
    d.text(b,t("musik.stumm") if a.audio.stumm or a.audio.musik_lautstaerke==0 else t("musik.loop_hilfe"),(70,652),16,WEISS)
    d.taste(b,ZURUECK,t("menue.zurueck"),a._hover(ZURUECK),groesse=17)
