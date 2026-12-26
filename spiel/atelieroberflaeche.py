"""Lokale Spielmodi: Endlos, vier Festivals und interaktives Levelatelier."""
import pygame
from spiel.darstellung import CYAN,GOLD,WEISS,FARBEN_FIGUREN
from spiel.spielmodi import WELTEN,SAISONEN,SAISON_WELTEN,TEAMS
from spiel.weltoberflaeche import ZURUECK, WELTFARBEN

MODUS_TASTEN=tuple(pygame.Rect(42+i*402,142,388,445) for i in range(3))
FEST_TASTEN=tuple(pygame.Rect(42+i*304,140,292,443) for i in range(4))
TEAM_TASTE=pygame.Rect(45,628,245,52)
ATELIER_BRETT=pygame.Rect(65,145,480,480)
ATELIER_OPTIONS=tuple(pygame.Rect(620,172+i*80,552,65) for i in range(3))
ATELIER_SAVE=pygame.Rect(620,453,264,54)
ATELIER_TEST=pygame.Rect(902,453,270,54)
ATELIER_CLEAR=pygame.Rect(620,520,552,49)
ATELIER_WERTE=("welt","zuege","ziel")
from spiel.heldenoberflaeche import HELDEN_STORY as STORY_TASTE, HELDEN_KOSTUEM as KOSTUEM_TASTE
STORY_OK=pygame.Rect(880,560,250,52)
ENDLOS_WELT=pygame.Rect(560,628,435,52)
ENDLOS_LISTE=pygame.Rect(306,628,240,52)

def zeichne_modi(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    d.hintergrund(b,a.zeit,a.reduziert,"kosmos")
    a._zeichne_kopfzeile(t("modus.titel"),t("modus.untertitel"))
    for i,(rect,modus,thema) in enumerate(zip(MODUS_TASTEN,("endlos","festival","atelier"),(WELTEN[a.endlos_welt],"kirschblueten","wald"))):
        c=WELTFARBEN[(4,0,1)[i]]
        d.glas(b,rect,c)
        d.ausschnitt(b,"festival_sakura.jpg" if modus=="festival" else thema+".jpg",pygame.Rect(rect.x+10,rect.y+10,rect.width-20,170))
        d.text(b,t("modus."+modus),(rect.centerx,rect.y+212),27,c,True)
        d.text_umgebrochen(b,t("modus."+modus+"_hilfe"),(rect.x+20,rect.y+248),rect.width-40,19,WEISS)
        if modus=="endlos":
            d.text(b,t("modus.rekord",punkte=a.speicherung.daten["zusatzrekorde"].get("endlos",0)),(rect.x+20,rect.y+344),18,GOLD)
        elif modus=="festival":
            d.text(b,t("modus.festival_anzahl"),(rect.x+20,rect.y+344),18,GOLD)
        else:
            d.text(b,t("atelier.lokal"),(rect.x+20,rect.y+344),17,GOLD)
        r=pygame.Rect(rect.x+20,rect.bottom-64,rect.width-40,48)
        d.taste(b,r,t("welt.spielen") if i==0 else t("modus.oeffnen"),a._hover(rect) or i==a.modus_fokus,groesse=19)
    d.taste(b,TEAM_TASTE,t("team.titel"),a._hover(TEAM_TASTE),groesse=18)
    d.taste(b,ENDLOS_LISTE,t("modus.endlosliste"),a._hover(ENDLOS_LISTE),groesse=17)
    d.taste(b,ENDLOS_WELT,t("modus.endloswelt",welt=t("kapitel."+str(a.endlos_welt+1))),a._hover(ENDLOS_WELT),groesse=16)
    d.taste(b,ZURUECK,t("menue.zurueck"),a._hover(ZURUECK),groesse=18)

def zeichne_feste(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    d.hintergrund(b,a.zeit,a.reduziert,"kirschblueten")
    a._zeichne_kopfzeile(t("modus.festival"),t("modus.festival_hilfe"))
    for i,(rect,saison,thema) in enumerate(zip(FEST_TASTEN,SAISONEN,SAISON_WELTEN)):
        farbe=((255,158,205),(93,231,245),(255,179,93),(220,237,255))[i]
        d.glas(b,rect,farbe)
        ar=pygame.Rect(rect.x+8,rect.y+8,rect.width-16,180);d.ausschnitt(b,"festival_"+saison+".jpg",ar)
        if not a.reduziert:
            for j in range(12):
                x=ar.x+(j*83+int(16*a.zeit))%ar.width;y=ar.y+(j*49+int(10*a.zeit))%ar.height
                pygame.draw.circle(b,farbe,(x,y),2+j%3)
        d.text(b,t("saison."+saison),(rect.centerx,rect.y+214),22,farbe,True)
        d.text_umgebrochen(b,t("saison."+saison+"_hilfe"),(rect.x+15,rect.y+249),rect.width-30,16,WEISS)
        bonus=saison in a.speicherung.daten["festival_belohnt"]
        d.text(b,t("mission.belohnt") if bonus else t("mission.bonus",muenzen=75),(rect.centerx,rect.y+345),16,GOLD,True)
        d.text(b,t("modus.rekord",punkte=a.speicherung.daten["zusatzrekorde"].get("festival."+saison,0)),(rect.centerx,rect.y+371),15,WEISS,True)
        d.taste(b,pygame.Rect(rect.x+12,rect.bottom-46,rect.width-24,36),t("welt.spielen"),a._hover(rect) or i==a.fest_fokus,groesse=17)
    d.taste(b,ZURUECK,t("menue.zurueck"),a._hover(ZURUECK),groesse=17)

def zeichne_atelier(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung;cfg=a.atelier_daten
    d.hintergrund(b,a.zeit,a.reduziert,WELTEN[cfg["welt"]])
    a._zeichne_kopfzeile(t("modus.atelier"),t("atelier.hilfe"))
    d.glas(b,ATELIER_BRETT.inflate(18,18),CYAN)
    kristalle={(z,s):n for z,s,n in cfg["kristalle"]}
    for z in range(8):
        for s in range(8):
            r=pygame.Rect(ATELIER_BRETT.x+s*60+2,ATELIER_BRETT.y+z*60+2,56,56)
            pygame.draw.rect(b,(28,67,103) if (s+z)%2 else (19,45,83),r,border_radius=10)
            if (z,s) in kristalle:d.kristall(b,r,kristalle[z,s],a.zeit,a.reduziert)
            else:
                pygame.draw.circle(b,(53,99,131),r.center,4)
            if a._hover(r):pygame.draw.rect(b,GOLD,r,2,border_radius=10)
    d.glas(b,pygame.Rect(600,145,590,472),(151,185,238))
    labels=(t("atelier.welt")+": "+t("kapitel."+str(cfg["welt"]+1)),t("atelier.zuege")+f": {cfg['zuege']}",t("atelier.punkteziel")+f": {cfg['ziel']}")
    for i,r in enumerate(ATELIER_OPTIONS):
        d.glas(b,r,(119,180,210))
        d.taste(b,pygame.Rect(r.x+5,r.y+6,53,53),"-",a._hover(pygame.Rect(r.x+5,r.y+6,53,53)),groesse=22)
        d.taste(b,pygame.Rect(r.right-58,r.y+6,53,53),"+",a._hover(pygame.Rect(r.right-58,r.y+6,53,53)),groesse=22)
        d.text(b,labels[i],r.center,19,WEISS,True)
    d.text(b,t("atelier.kristalle",anzahl=len(kristalle)),(620,421),17,CYAN)
    for r,key in ((ATELIER_SAVE,"atelier.speichern"),(ATELIER_TEST,"atelier.test"),(ATELIER_CLEAR,"atelier.leeren")):
        d.taste(b,r,t(key),a._hover(r),groesse=18)
    d.text(b,t("modus.rekord",punkte=a.speicherung.daten["zusatzrekorde"].get("atelier",0)),(620,586),16,GOLD)
    if a.status_zeit and a.status_schluessel:d.text(b,t(a.status_schluessel,**a.status_werte),(60,650),16,GOLD)
    d.taste(b,ZURUECK,t("menue.zurueck"),a._hover(ZURUECK),groesse=17)

def zeichne_teams(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    d.hintergrund(b,a.zeit,a.reduziert,"kosmos");a._zeichne_kopfzeile(t("team.titel"),t("team.hilfe"))
    for i,((typ1,typ2),name) in enumerate(TEAMS.items()):
        r=pygame.Rect(42+(i%2)*606,145+(i//2)*219,590,203)
        farbe=FARBEN_FIGUREN[typ1];d.glas(b,r,farbe)
        d.portraet(b,pygame.Rect(r.x+15,r.y+26,115,115),typ1,a.zeit,reduziert=a.reduziert)
        d.portraet(b,pygame.Rect(r.x+150,r.y+26,115,115),typ2,a.zeit,reduziert=a.reduziert)
        d.text(b,"+",(r.x+140,r.y+83),26,GOLD,True)
        d.text(b,t(f"figur.{typ1}"),(r.x+72,r.y+160),16,WEISS,True)
        d.text(b,t(f"figur.{typ2}"),(r.x+208,r.y+160),16,WEISS,True)
        d.text(b,t("team."+name),(r.x+289,r.y+25),22,farbe)
        d.text_umgebrochen(b,t("team."+name+"_hilfe"),(r.x+288,r.y+67),283,16,WEISS)
    d.taste(b,ZURUECK,t("menue.zurueck"),a._hover(ZURUECK),groesse=17)

def zeichne_story(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung;typ=a.sammlung_fokus
    d.hintergrund(b,a.zeit,a.reduziert,"kosmos")
    d.glas(b,pygame.Rect(90,92,1100,536),FARBEN_FIGUREN[typ])
    d.portraet(b,pygame.Rect(128,147,345,345),typ,a.zeit,reduziert=a.reduziert)
    d.text(b,t(f"figur.{typ}"),(515,150),36,FARBEN_FIGUREN[typ])
    d.text(b,t(f"figur.rolle.{typ}"),(516,200),19,CYAN)
    xp=a.speicherung.daten["figuren_xp"][str(typ)]
    d.text_umgebrochen(b,t(f"story.{typ}.1") if xp>=90 else t("story.gesperrt",xp=90),(516,253),609,21,WEISS)
    d.text_umgebrochen(b,t(f"story.{typ}.2") if xp>=300 else t("story.gesperrt",xp=300),(516,399),609,19,(187,220,245))
    d.taste(b,STORY_OK,t("menue.zurueck"),True,groesse=18)

def zeichne_endlosliste(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    d.hintergrund(b,a.zeit,a.reduziert,"kosmos")
    a._zeichne_kopfzeile(t("modus.endlosliste"),t("modus.endlos_hilfe"))
    d.glas(b,pygame.Rect(206,134,868,466),CYAN)
    eintraege=sorted(a.speicherung.daten["endlos_bestenliste"],key=lambda x:x["punkte"],reverse=True)
    d.text(b,t("bestliste.name"),(310,157),18,CYAN);d.text(b,t("bestliste.punkte"),(885,157),18,CYAN)
    if not eintraege:d.text(b,t("bestliste.leer"),(640,350),22,WEISS,True)
    for i,e in enumerate(eintraege[:8]):
        y=200+i*45
        pygame.draw.rect(b,(19,58,98),pygame.Rect(226,y,828,40),border_radius=9)
        d.text(b,str(i+1),(246,y+9),18,GOLD if i==0 else WEISS)
        d.text(b,e["name"],(310,y+9),18,WEISS)
        d.text(b,str(e["punkte"]),(945,y+20),18,GOLD,True)
    d.taste(b,ZURUECK,t("menue.zurueck"),a._hover(ZURUECK),groesse=17)
