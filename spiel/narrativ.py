"""Datengesteuerte, zweisprachige Story-Szenen sowie Archiv und Stadtbegegnungen.

Die Oberfläche arbeitet nur an sicheren Ansichtsgrenzen; das Spielmodell bleibt
während des Lesens unverändert. Story-Fortschritt ist separat vom Kampagnenstand.
"""
from pathlib import Path
import json
import logging
import math
import pygame
from spiel.ressourcen import pfad_zu_ressource
from spiel.darstellung import BREITE, HOEHE, GOLD, CYAN, WEISS, FARBEN_FIGUREN

LOGGER = logging.getLogger(__name__)
HINTERGRUENDE = {"kirschblueten.jpg", "wald.jpg", "unterwasser.jpg",
                 "himmel.jpg", "kosmos.jpg", "stadt.jpg"} | {f"boss_{i}.jpg" for i in range(5)}
WEITER = pygame.Rect(985, 632, 255, 54)
ZURUECK = pygame.Rect(40, 632, 160, 54)
UEBERSPRINGEN = pygame.Rect(218, 632, 220, 54)
LISTE_ZURUECK = pygame.Rect(44, 632, 180, 51)
LISTE_LINKS = pygame.Rect(483, 632, 136, 51)
LISTE_RECHTS = pygame.Rect(663, 632, 136, 51)
SPRACHE = pygame.Rect(1118, 24, 115, 44)
KARTEN = tuple(pygame.Rect(70+(i%2)*582, 166+(i//2)*140, 558, 116) for i in range(6))

# Dialogregie statt zufälliger Bildrotation. Alle Motive zeigen ausschließlich
# die Standardkleidung der Figur, unabhängig von festlichen/individuellen Kostümen.
# Der ursprüngliche lächelnde Standardavatar bleibt das Motiv für Freude/Humor.
STIMMUNGSBILDER = {
    "ruhig": None,
    "freudig": None,
    "humor": None,
    "nachdenklich": "sanft",
    "zaertlich": "sanft",
    "besorgt": "besorgt",
    "traurig": "besorgt",
    "erstaunt": "erstaunt",
    "entschlossen": "entschlossen",
    "zornig": "entschlossen",
}
# Je eine zusätzliche, charaktertypische Pose mit bewusst anderer Blickrichtung
# und Gestik: Aois Beschützerinstinkt, Yukis Analyse, Hanas Herzlichkeit, Lunas
# Reue, Rens Zurückhaltung, Kais Konzentration und Akios lockerer Humor.
SIGNATUR_STIMMUNGEN = {
    0: "besorgt", 1: "nachdenklich", 2: "zaertlich", 3: "traurig",
    4: "zaertlich", 5: "nachdenklich", 6: "humor",
}


def entwickler_story_frei(daten):
    """Lesefreigabe nur bei explizit aktiviertem lokalem Entwicklertest."""
    return (daten.get("entwicklerprofil") is True and
            daten.get("entwickler_story") is True)


def story_portraet_dateien(zeile):
    """Liefert die feste Bildfolge für einen Dialog, mit Standardbild als Rückfall."""
    typ, boss = zeile.get("typ"), zeile.get("boss")
    if typ is None:
        return (f"boss_{boss}.jpg",)
    standard = f"figur_{typ}.jpg"
    stimmung = zeile.get("stimmung", "ruhig")
    ausdruck = STIMMUNGSBILDER.get(stimmung)
    if stimmung == "nachdenklich" and typ in (1, 3, 4):
        # Yukis analytische Ruhe, Lunas konzentrierter Blick und Rens
        # nachdenklicher Ernst gehören nicht zu einer romantischen Mimik.
        ausdruck = "entschlossen"
    if zeile.get("stimmung") == "ruhig" and typ in (2, 4):
        # Hana und Ren haben besonders lebhaft lachende Standardbilder;
        # ihre leiseren Sätze nutzen deshalb ein entspannteres Motiv.
        ausdruck = "sanft"
    signatur = (f"story_signatur_{typ}.jpg",) if SIGNATUR_STIMMUNGEN.get(typ) == stimmung else ()
    if ausdruck:
        # Auch bei fehlenden neuen Mediendateien bleibt die Originalgeschichte
        # mit dem älteren neutralen bzw. Aktionsporträt vollständig spielbar.
        rueckfall = (f"aktion_{typ}.jpg", standard) if ausdruck == "entschlossen" else (standard,)
        return (*signatur, f"story_ausdruck_{typ}_{ausdruck}.jpg", *rueckfall)
    return (*signatur, standard)


def story_portraet_zeichnen(darstellung, flaeche, rechteck, zeile):
    for datei in story_portraet_dateien(zeile):
        if darstellung.ausschnitt(flaeche, datei, rechteck):
            return datei
    return None


def _zweisprachig(wert):
    return isinstance(wert, dict) and all(isinstance(wert.get(s), str) and
        bool(wert[s].strip()) for s in ("de", "en"))


def lade_szenen(pfad: Path | None = None) -> dict:
    """Lädt und validiert die vollständige Szenendatei ohne Modellabhängigkeit."""
    daten = json.loads((pfad or pfad_zu_ressource("daten","story","szenen.json")).read_text(encoding="utf-8"))
    if not isinstance(daten,dict) or not isinstance(daten.get("szenen"),list):
        raise ValueError("Szenendaten fehlen")
    ids=set(); pflicht=set()
    for szene in daten["szenen"]:
        if not isinstance(szene,dict):
            raise ValueError("Szene muss ein Objekt sein")
        ident=szene.get("id"); level=szene.get("level"); zeit=szene.get("zeitpunkt")
        if not isinstance(ident,str) or not ident or ident in ids or len(ident)>100:
            raise ValueError("Ungültige Szenen-ID")
        ids.add(ident)
        if type(level) is not int or not 1<=level<=20 or zeit not in ("vor","nach","stadt"):
            raise ValueError("Ungültiger Szenenauslöser")
        if zeit!="stadt":
            if (level,zeit) in pflicht: raise ValueError("Doppelter Szenenauslöser")
            pflicht.add((level,zeit))
        if szene.get("hintergrund") not in HINTERGRUENDE or not _zweisprachig(szene.get("titel")):
            raise ValueError("Ungültiger Hintergrund oder Titel")
        zeilen=szene.get("zeilen")
        if not isinstance(zeilen,list) or not 1<=len(zeilen)<=12:
            raise ValueError("Ungültige Dialoganzahl")
        for zeile in zeilen:
            if not isinstance(zeile,dict) or not _zweisprachig(zeile.get("text")) or not isinstance(zeile.get("sprecher"),str):
                raise ValueError("Ungültige Dialogzeile")
            typ,boss=zeile.get("typ"),zeile.get("boss")
            if not ((type(typ) is int and 0<=typ<7 and boss is None) or
                    (typ is None and type(boss) is int and 0<=boss<5)):
                raise ValueError("Ungültiges Sprecherporträt")
            stimmung = zeile.get("stimmung", "ruhig")
            if not isinstance(stimmung, str) or stimmung not in STIMMUNGSBILDER:
                raise ValueError("Ungültige Dialogstimmung")
    if not isinstance(daten.get("menue",{}),dict) or any(not _zweisprachig(v) for v in daten.get("menue",{}).values()):
        raise ValueError("Ungültige Menütexte")
    return daten


class NarrativOberflaeche:
    """Klickbare Story mit Szenenwechsel, Überspringen und lesbarem Archiv."""
    def __init__(self, app):
        self.app=app
        try:
            self.daten=lade_szenen()
        except (OSError,ValueError,TypeError) as fehler:
            LOGGER.error("Story-Daten nicht verfügbar: %s",fehler)
            self.daten={"szenen":[],"menue":{}}
        self.szenen=self.daten["szenen"]
        self.szene=None
        self.zeile=0
        self.szenenzeit=0.
        self.rueckkehr="menue"
        self.wiederholung=False
        self.liste=[]
        self.fokus=0
        self.seite=0

    @property
    def sprache(self):
        return self.app.sprache.sprache

    def _lok(self,de,en):
        return de if self.sprache=="de" else en

    def menuezeile(self,typ):
        text=self.daten.get("menue",{}).get(str(typ))
        return text[self.sprache] if text else self.app.uebersetzung(f"figur.dialog.{typ}")

    def oeffne_fuer(self,level,zeitpunkt,rueckkehr):
        """Zeigt neue Kampagnenszenen einmalig; Alt-Spielstände bleiben spielbar."""
        daten=self.app.speicherung.daten
        for szene in self.szenen:
            if szene["level"]==level and szene["zeitpunkt"]==zeitpunkt:
                if szene["id"] in daten.get("story_gesehen",[]):return False
                # Bereits bewältigte Level alter Profile sind im Archiv lesbar.
                if zeitpunkt=="vor" and level in daten.get("abgeschlossen",[]):return False
                self.zeige(szene,rueckkehr)
                return True
        return False

    def zeige(self,szene,rueckkehr,wiederholung=False):
        """Wiederholungen aus dem Album ändern den Fortschritt nicht."""
        self.wiederholung=wiederholung
        self.szene=szene
        self.zeile=0
        self.szenenzeit=0.
        self.rueckkehr=rueckkehr
        self.app.audio.stimmen_zuruecksetzen()
        self.app.screen="narrativ"

    def schliessen(self):
        if self.szene is not None and not self.wiederholung:
            try: self.app.speicherung.story_abschliessen(self.szene["id"])
            except OSError:
                self.app.meldung("status.speicherfehler")
        self.szene=None
        self.wiederholung=False
        self.app.screen=self.rueckkehr
        # Der Siegesruf gehört zum Ergebnis, nicht in die laufende Erzählung.
        if self.rueckkehr=="ergebnis" and self.app.spiel and self.app.spiel.gewonnen:
            self.app.audio.stimmen_kontext("spiel")
            self.app.audio.spiele("sieg")
            self.app._ergebnis_stimme()

    def weiter(self):
        if self.szene is None:return
        if self.zeile+1>=len(self.szene["zeilen"]):self.schliessen()
        else:
            self.zeile+=1
            self.szenenzeit=0.
            self.app.audio.spiele("auswahl")

    def vorher(self):
        if self.zeile>0:
            self.zeile-=1
            self.szenenzeit=0.

    def archiv_oeffnen(self):
        daten=self.app.speicherung.daten
        gesehen=set(daten.get("story_gesehen",[])); fertig=set(daten.get("abgeschlossen",[]))
        self.liste=[s for s in self.szenen if s["zeitpunkt"]!="stadt" and
                    (entwickler_story_frei(daten) or s["id"] in gesehen or s["level"] in fertig)]
        self.fokus=self.seite=0
        self.app.screen="storyarchiv"

    def begegnungen_oeffnen(self):
        daten=self.app.speicherung.daten
        fertig=max(daten.get("abgeschlossen",[]),default=0)
        self.liste=[s for s in self.szenen if s["zeitpunkt"]=="stadt" and
                    (entwickler_story_frei(daten) or s["level"]<=fertig)]
        self.fokus=self.seite=0
        self.app.screen="begegnungen"

    def _liste_zurueck(self):
        self.app.screen="stadt" if self.app.screen=="begegnungen" else "menue"

    def _seite_wechseln(self,richtung):
        maxseite=max(0,(len(self.liste)-1)//6)
        self.seite=max(0,min(maxseite,self.seite+richtung))
        self.fokus=min(self.seite*6,max(0,len(self.liste)-1))

    def _auswahl(self,i):
        if 0<=i<len(self.liste):
            # Im Story-Test neu zugängliche Szenen lesend wiedergeben.
            # Der tatsächliche erste Kampagnendurchlauf bleibt hiervon
            # unberührt und merkt sich die dann gelesenen Szenen.
            self.zeige(self.liste[i],self.app.screen,
                       wiederholung=entwickler_story_frei(self.app.speicherung.daten))

    def update(self,delta):
        self.szenenzeit+=max(0.,delta)

    @property
    def musik_welt(self):
        if self.szene and (self.szene["zeitpunkt"]=="vor" and self.szene["level"]%4==0):
            return "story_dramatik"
        return "story_romantik"

    def taste(self,taste):
        if taste==pygame.K_TAB:
            self.app._sprache_wechseln("en" if self.sprache=="de" else "de");return
        if self.app.screen=="narrativ":
            if taste in (pygame.K_RETURN,pygame.K_SPACE,pygame.K_RIGHT): self.weiter()
            elif taste==pygame.K_LEFT:self.vorher()
            elif taste==pygame.K_ESCAPE:self.schliessen()
            return
        if taste==pygame.K_ESCAPE:self._liste_zurueck()
        elif taste in (pygame.K_UP,pygame.K_DOWN,pygame.K_LEFT,pygame.K_RIGHT) and self.liste:
            delta={pygame.K_UP:-2,pygame.K_DOWN:2,pygame.K_LEFT:-1,pygame.K_RIGHT:1}[taste]
            self.fokus=(self.fokus+delta)%len(self.liste);self.seite=self.fokus//6
        elif taste in (pygame.K_RETURN,pygame.K_SPACE):self._auswahl(self.fokus)

    def klick(self,maus):
        if SPRACHE.collidepoint(maus):
            self.app._sprache_wechseln("en" if self.sprache=="de" else "de");return
        if self.app.screen=="narrativ":
            if WEITER.collidepoint(maus): self.weiter()
            elif ZURUECK.collidepoint(maus):self.vorher()
            elif UEBERSPRINGEN.collidepoint(maus):self.schliessen()
            return
        if LISTE_ZURUECK.collidepoint(maus):self._liste_zurueck()
        elif LISTE_LINKS.collidepoint(maus):self._seite_wechseln(-1)
        elif LISTE_RECHTS.collidepoint(maus):self._seite_wechseln(1)
        else:
            for i,r in enumerate(KARTEN):
                if r.collidepoint(maus):self._auswahl(self.seite*6+i);break

    def scrollen(self,delta):
        if self.app.screen!="narrativ" and delta:self._seite_wechseln(-1 if delta>0 else 1)

    def _hintergrund(self,name):
        a=self.app;d,b=a.darstellung,a.zeichenflaeche
        dx=0 if a.reduziert else round(math.sin(a.zeit*.35)*9)
        d.ausschnitt(b,name,pygame.Rect(-16+dx,-10,BREITE+32,HOEHE+20))
        schicht=pygame.Surface((BREITE,HOEHE),pygame.SRCALPHA)
        schicht.fill((5,15,37,106));b.blit(schicht,(0,0))
        if not a.reduziert:
            for i in range(36):
                x=int((i*177+a.zeit*(6+i%5))%BREITE)
                y=int((i*91-a.zeit*(7+i%4))%HOEHE)
                pygame.draw.circle(b,(180,235,255),(x,y),1+i%3)

    def _taste(self,r,txt,deaktiviert=False):
        a=self.app
        a.darstellung.taste(a.zeichenflaeche,r,txt,a._hover(r),deaktiviert,groesse=18)

    def _sprache(self):
        a=self.app;d,b=a.darstellung,a.zeichenflaeche
        d.taste(b,SPRACHE,"",a._hover(SPRACHE))
        d.flagge(b,pygame.Rect(SPRACHE.x+12,SPRACHE.y+12,32,20),self.sprache)
        d.text(b,self.sprache.upper(),(SPRACHE.x+82,SPRACHE.centery),18,WEISS,True)

    def zeichnen(self):
        if self.app.screen=="narrativ" and self.szene:
            self._zeichne_szene()
        else:self._zeichne_liste()

    def _zeichne_szene(self):
        a=self.app;d,b=a.darstellung,a.zeichenflaeche;s=self.szene
        self._hintergrund(s["hintergrund"])
        d.glas(b,pygame.Rect(40,24,1049,62),CYAN)
        d.text(b,s["titel"][self.sprache],(62,41),27,GOLD)
        self._sprache()
        zeilen=s["zeilen"];z=zeilen[self.zeile]
        typ=z.get("typ");boss=z.get("boss")
        c=FARBEN_FIGUREN[typ] if typ is not None else (238,134,208)
        # Sanfte Kamera/Porträtbewegung; die Weltenillustration bleibt sichtbar.
        u=1. if a.reduziert else min(1.,self.szenenzeit/.28)
        x=72-round((1-u)*30)
        bild=pygame.Rect(x,105,350,350)
        d.glas(b,bild.inflate(16,16),c)
        story_portraet_zeichnen(d,b,bild,z)
        pygame.draw.rect(b,c,bild,3,border_radius=10)
        # Dialogpartner mit eigenem Porträt und Licht; unbeteiligte Figuren entfallen.
        # Zeige den gerade angesprochenen Gesprächspartner, nicht vorschnell
        # eine Figur, die erst deutlich später zur Szene hinzukommt.
        andere=next((v for v in reversed(zeilen[:self.zeile]) if v["sprecher"]!=z["sprecher"]),None)
        if andere is None:
            folgende=next((v for v in zeilen[self.zeile+1:] if v["sprecher"]!=z["sprecher"]),None)
            # Spätere Zeilen dürfen keine noch nicht erlebte Emotion verraten.
            andere=dict(folgende, stimmung="ruhig") if folgende else None
        if andere:
            at=andere.get("typ");ab=andere.get("boss")
            r=pygame.Rect(894,130,300,300)
            ac=FARBEN_FIGUREN[at] if at is not None else (238,134,208)
            d.glas(b,r.inflate(12,12),ac);story_portraet_zeichnen(d,b,r,andere)
            dim=pygame.Surface(r.size,pygame.SRCALPHA);dim.fill((6,16,40,44));b.blit(dim,r)
            d.text(b,andere["sprecher"],(r.centerx,r.bottom+24),18,WEISS,True)
        # Kleine Kapitelmarke und Fortschritt – kein undurchsichtiger Mittelblock.
        marke=pygame.Rect(477,120,326,52);d.glas(b,marke,CYAN)
        label=self._lok("Astral Haven","Astral Haven") if s["zeitpunkt"]=="stadt" else self._lok(f"Kapitel • Level {s['level']}",f"Chapter • Level {s['level']}")
        d.text(b,label,marke.center,20,WEISS,True)
        for i in range(len(zeilen)):
            pygame.draw.circle(b,GOLD if i==self.zeile else (89,148,177),
                (640-(len(zeilen)-1)*13+i*26,661),7 if i==self.zeile else 5)
        d.glas(b,pygame.Rect(40,470,1200,144),c)
        d.text(b,z["sprecher"],(66,483),24,c)
        # Lange Übersetzungen umbrechen; Höhe ist für mindestens drei Zeilen reserviert.
        d.text_umgebrochen(b,z["text"][self.sprache],(67,520),1144,25,WEISS)
        self._taste(ZURUECK,self._lok("Zurück","Previous"),self.zeile==0)
        self._taste(UEBERSPRINGEN,self._lok("Überspringen","Skip"))
        self._taste(WEITER,self._lok("Fertig","Finish") if self.zeile==len(zeilen)-1 else self._lok("Weiter","Next"))

    def _zeichne_liste(self):
        a=self.app;d,b=a.darstellung,a.zeichenflaeche;stadt=a.screen=="begegnungen"
        self._hintergrund("stadt.jpg" if stadt else "kosmos.jpg")
        d.glas(b,pygame.Rect(40,24,1049,103),CYAN)
        d.text(b,self._lok("Begegnungen","Encounters") if stadt else self._lok("Story-Archiv","Story archive"),(62,38),33,GOLD)
        d.text(b,self._lok("Kurze Gespräche in deiner Zuflucht.","Short conversations in your haven.") if stadt else
            self._lok("Erlebte Kapitel jederzeit nachlesen.","Revisit unlocked story scenes."),(64,88),18,WEISS)
        self._sprache()
        gesehen=set(a.speicherung.daten.get("story_gesehen",[]))
        if not self.liste:
            d.glas(b,pygame.Rect(250,260,780,150),CYAN)
            d.text(b,self._lok("Spiele die Kampagne, um Szenen freizuschalten.","Play the campaign to unlock scenes."),(640,330),24,WEISS,True)
        for i,r in enumerate(KARTEN):
            index=self.seite*6+i
            if index>=len(self.liste):break
            s=self.liste[index]; aktiv=index==self.fokus or a._hover(r)
            d.glas(b,r,GOLD if aktiv else CYAN)
            d.ausschnitt(b,s["hintergrund"],pygame.Rect(r.x+12,r.y+12,143,92))
            d.text_umgebrochen(b,s["titel"][self.sprache],(r.x+171,r.y+17),r.w-190,22,GOLD if aktiv else WEISS)
            d.text(b,self._lok("Gelesen","Read") if s["id"] in gesehen else self._lok("Verfügbar","Available"),(r.x+173,r.y+79),17,CYAN)
        self._taste(LISTE_ZURUECK,self._lok("Zurück","Back"))
        self._taste(LISTE_LINKS,"‹",self.seite==0)
        self._taste(LISTE_RECHTS,"›",(self.seite+1)*6>=len(self.liste))
        d.text(b,f"{self.seite+1} / {max(1,(len(self.liste)+5)//6)}",(640,658),18,WEISS,True)
