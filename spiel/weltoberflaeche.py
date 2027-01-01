"""Lebendige Kapitelkarte, Startbildschirm und Avatar-/Missionsansichten."""
import math
import pygame
from spiel.darstellung import BREITE, HOEHE, CYAN, GOLD, WEISS, FARBEN_FIGUREN
from spiel.audio import WELTMUSIK
from spiel.fortschritt import ERFOLGE, TAGESZIELE, tagesstand, statis, spieler_xp, rang, rahmen_stufe

MENUE_SCHLUESSEL=("menue.start","menue.weltkarte","menue.sammlung","menue.missionen_kurz",
                 "menue.shop","menue.bestliste","menue.einstellungen","modus.titel","menue.beenden","menue.stadt",
                 "menue.akademie","menue.archiv")
WELTFARBEN=((255,149,201),(111,237,164),(105,213,255),(159,205,255),(190,159,255))
WELTTHEMEN=("kirschblueten","wald","unterwasser","himmel","kosmos")
ZURUECK=pygame.Rect(1080,635,155,48)
INTRO_OK=pygame.Rect(820,539,300,58)
MUSIK_WELTEN=(*WELTTHEMEN,"boss","story_romantik","story_dramatik","akademie","festival_sakura","festival_sommer","festival_herbst","festival_winter")
MUSIK_ZEILEN=tuple(pygame.Rect(48+(i//7)*600,118+(i%7)*72,584,64) for i in range(len(MUSIK_WELTEN)))
WELTMUSIK_DAUERN=("2:40","2:28","3:00","2:20","2:49","1:26","1:47","1:30","1:43","0:59","0:59","0:59","0:59")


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
    elif i==14:
        # Kleiner Weg mit zwei Ortsmarkierungen: Stadtrundgang.
        pygame.draw.circle(b,c,(x-8,y+7),4,2)
        pygame.draw.lines(b,c,False,[(x-4,y+7),(x+2,y+7),(x+5,y+2),(x-2,y-2),(x-2,y-6),(x+4,y-8)],2)
        pygame.draw.circle(b,c,(x+7,y-8),5,2)
        pygame.draw.circle(b,c,(x+7,y-8),1)
    elif i==12:
        pygame.draw.circle(b,c,(x,y),12,2)
        pygame.draw.polygon(b,c,[(x+6,y-8),(x+3,y+3),(x-7,y+8),(x-3,y-3)],1)
        pygame.draw.circle(b,c,(x,y),2)
    elif i in (10,11,13):
        pygame.draw.rect(b,c,(x-12,y-11,24,22),2,border_radius=3)
        pygame.draw.line(b,c,(x,y-10),(x,y+10),2)
        for dy in (-5,1,7):pygame.draw.line(b,c,(x+3,y+dy),(x+8,y+dy),1)
        if i in (10,13):_diamant(b,(x-6,y-2),4,c)
    elif i==9:
        pygame.draw.rect(b,c,(x-11,y-3,22,15),2);pygame.draw.polygon(b,c,[(x-14,y-3),(x,y-15),(x+14,y-3)],2);pygame.draw.rect(b,c,(x-3,y+3,6,9),2)
    else:
        pygame.draw.arc(b,c,(x-11,y-11,22,22),math.pi*.2,math.pi*1.8,2)
        pygame.draw.line(b,c,(x+1,y),(x+14,y),2);pygame.draw.lines(b,c,False,[(x+8,y-6),(x+14,y),(x+8,y+6)],2)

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
    d.portraet(b,pygame.Rect(170,353,220,220),(2,5,0,1,3)[i],a.zeit,reduziert=a.reduziert,standardkleidung=True)
    d.text(b,t(f"kapitel.{i+1}"),(420,354),30,WELTFARBEN[i])
    d.text(b,WELTMUSIK[WELTTHEMEN[i]][1],(422,397),17,GOLD)
    d.text_umgebrochen(b,t(f"geschichte.{i+1}"),(422,432),690,20,WEISS)
    d.taste(b,INTRO_OK,t("welt.weiter"),True,groesse=20)

def zeichne_soundtrack(a):
    """Alle Welten, Storys und vier eigenständige Feststücke anhören."""
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    thema=MUSIK_WELTEN[a.musik_vorschau]
    d.hintergrund(b,a.zeit,a.reduziert, WELTTHEMEN[a.musik_vorschau] if a.musik_vorschau<5 else "kosmos",
                 thema[9:] if thema.startswith("festival_") else "")
    a._zeichne_kopfzeile(t("musik.player"),t("musik.player_hilfe"))
    for i,rect in enumerate(MUSIK_ZEILEN):
        thema=MUSIK_WELTEN[i];farbe=WELTFARBEN[i] if i<5 else GOLD
        aktiv=i==a.musik_vorschau
        d.glas(b,rect,farbe if aktiv else (80,134,170))
        if i>=9:
            bild=thema+".jpg";key="saison."+thema[9:]
        elif i<5:
            bild=thema+".jpg";key=f"kapitel.{i+1}"
        else:
            bild=("boss_4.jpg","stadt.jpg","kosmos.jpg","gebaeude_5.png")[i-5]
            key=("hueter.kampf","musik.romantik","musik.dramatik","menue.akademie")[i-5]
        d.ausschnitt(b,bild,pygame.Rect(rect.x+9,rect.y+7,107,50))
        _fit(d,WELTMUSIK[thema][1],b,(rect.x+128,rect.y+8),20,farbe,319)
        _fit(d,t(key),b,(rect.x+128,rect.y+36),15,WEISS,319)
        d.text(b,WELTMUSIK_DAUERN[i],(rect.right-100,rect.y+11),15,WEISS)
        spielt=aktiv and a.audio.musik_aktuell==thema and a.audio.musik_verfuegbar and not a.audio.stumm and a.audio.musik_lautstaerke>0 and not a.audio._musik_wechselt
        if spielt:
            for j in range(5):
                h=12 if a.reduziert else 8+round(15*(1+math.sin(a.zeit*4+j*1.6))/2)
                pygame.draw.rect(b,farbe,pygame.Rect(rect.right-95+j*10,rect.y+47-h//2,5,h),border_radius=2)
        else:
            x,y=rect.right-28,rect.centery
            pygame.draw.polygon(b,farbe,[(x-6,y-9),(x-6,y+9),(x+9,y)])
        if aktiv or a._hover(rect):
            pygame.draw.rect(b,farbe,rect,2,border_radius=14)
    d.text(b,t("musik.stumm") if a.audio.stumm or a.audio.musik_lautstaerke==0 else t("musik.loop_hilfe"),(48,652),16,WEISS)
    d.taste(b,ZURUECK,t("menue.zurueck"),a._hover(ZURUECK),groesse=17)


# Version 10: Die drei verbundenen Ansichten behalten die bisherige Import-Schnittstelle.
from spiel.havenoberflaeche import MENUE_TASTEN, zeichne_hauptmenue
from spiel.atlasoberflaeche import LEVEL_TASTEN, KARTEN_PUNKTE, WELT_TITEL, MUSIK_TASTE, zeichne_weltkarte
from spiel.heldenoberflaeche import SAMMEL_TASTEN, SAMMLUNG_AVATAR, zeichne_sammlung
