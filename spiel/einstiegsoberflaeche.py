"""Verbindlicher, isolierter Einführungskurs vor dem ersten Kampagnenlevel.

Die drei Übungen verwenden die vorhandenen Akademie- und Ultimate-Modelle.
Keine Kampagnenbelohnung, keine Booster oder Ressourcen. Erst nach drei
selbstständig bestandenen Übungen wird der Kursabschluss atomar gespeichert.
Bei Abbruch kann der Kurs jederzeit neu gestartet werden.
"""
from __future__ import annotations

import pygame
from spiel.akademieoberflaeche import (AkademieOberflaeche, AK_VERLASSEN,
    AK_ZURUECK, AK_NAECHSTE)
from spiel.ultimateoberflaeche import UltimateTraining, ist_kinosequenz, KINOSKIP_TASTE
from spiel.heldenoberflaeche import _fit, _rahmen, _hintergrundschatten
from spiel.darstellung import CYAN, GOLD, WEISS

EINSTIEG_MENU=pygame.Rect(42,635,237,50)
EINSTIEG_WEITER=pygame.Rect(864,635,374,50)
EINSTIEG_SPRACHE=pygame.Rect(1110,30,124,42)
EINSTIEG_SCHRITTE=tuple(pygame.Rect(42+i*402,105,391,49) for i in range(3))
EINSTIEG_BILD=pygame.Rect(42,169,430,449)
EINSTIEG_INFO=pygame.Rect(489,169,749,449)
REN_TYP=4
LEKTIONEN=("erzeugen_explosion","paar_explosion_aura")
GRUEN=(119,238,180)
FARBEN=((255,151,202),(184,151,255),(255,210,119))

# (Titel, Kurzname, Bild, Erläuterungen) — vor jeder echten Übung.
STUFEN=(
    (("Blütenexplosion erzeugen und aktivieren", "Create and activate Petal burst"),
     ("Blütenexplosion", "Petal burst"), "aktion_2.jpg", (
         (("1. Spezialkraft erzeugen", "1. Create a special power"),
          ("Tausche benachbarte Porträts, sodass fünf gleiche eine L- oder T-Form bilden. Die Kombination erzeugt eine Spezialfigur.", "Swap adjacent portraits to form an L or T with five matching portraits. The match creates a special portrait.")),
         (("2. Die eigene Kraft aktivieren", "2. Activate the new power"),
          ("Tausche diese Spezialfigur anschließend mit einem normalen Nachbarn. Sie löst eine Explosion aus, die ein 3 × 3-Feld trifft.", "Swap the special portrait with a normal neighbour. It triggers a burst that hits a 3 × 3 area.")),
         (("Versuche es selbst", "Try it yourself"),
          ("Goldene Markierungen zeigen beide Lernzüge. Die zweite Aufgabe nutzt dasselbe Brett, nachdem du die Kraft erzeugt hast.", "Gold highlights guide both practice moves. The second task uses the same board after you create the power.")),
     )),
    (("Blütenexplosion + Seelen-Aura", "Petal burst + Soul aura"),
     ("Kraftkombination", "Power combination"), "aktion_3.jpg", (
         (("Zwei Spezialkräfte verbinden", "Combine two special powers"),
          ("Eine Seelen-Aura entsteht aus fünf gleichen Porträts in einer Reihe. Sie sucht beim Tausch mit einer normalen Figur alle Porträts dieses Typs.", "A Soul aura is created by matching five portraits in a straight line. With a normal swap partner it targets every portrait of that type.")),
         (("Gemeinsam werden sie stärker", "They are stronger together"),
          ("Tausche die benachbarte Blütenexplosion mit der Seelen-Aura. Alle Porträts vom Typ des Explosionspartners lösen zusätzlich deren Kraft aus.", "Swap the adjacent Petal burst and Soul aura. Every portrait of the burst partner's type also triggers its power.")),
         (("Beobachte die Trefferwelle", "Watch the hit wave"),
          ("Beide Spezialfiguren liegen bereits auf dem Übungsbrett. Dein markierter Tausch löst die echte Kombination und mögliche Kaskaden aus.", "Both special portraits are already on the practice board. Your highlighted swap triggers the real combination and possible cascades.")),
     )),
    (("Ren · Dämmerungsklinge", "Ren · Duskblade"),
     ("Ultimate", "Ultimate"), "ultimate_4.jpg", (
         (("Ladung aufbauen", "Build up the gauge"),
          ("Entferne durch gültige Züge 12 Porträts eines Gefährten, um seine Ultimate zu laden. Die Anzeige unter seinem Porträt füllt sich.", "Remove 12 portraits of a companion through valid moves to charge their Ultimate. The gauge beneath their portrait fills up.")),
         (("Mit Porträt oder F5 auslösen", "Activate with portrait or F5"),
          ("Klicke Rens aufgeladenes Porträt in der Ultimate-Leiste oder drücke F5. Seine Klinge trifft gleichzeitig eine ganze Reihe und Spalte.", "Click Ren's charged portrait in the Ultimate bar or press F5. His blade hits an entire row and column at once.")),
         (("Sparsam einsetzen", "Use wisely"),
          ("Ultimates kosten keinen Zug. In Kampagnen- und Festivalleveln sind höchstens zwei pro Partie und jede Figur einmal erlaubt. Im Training ist Ren schon geladen.", "Ultimates cost no move. Campaign and festival puzzles permit at most two per level and each hero once. Ren is already charged in this exercise.")),
     )),
)
ABSCHLUSS_TEXTE=(
    (("Willkommen in Astral Haven!","Welcome to Astral Haven!"),
     ("Du hast Spezialfiguren erzeugt, kombiniert und eine Ultimate ausgelöst. Diese echten Spielregeln begegnen dir in der Kampagne.","You created and combined special portraits and triggered an Ultimate. These real game mechanics await you in the campaign.")),
    (("Astral-Akademie", "Astral Academy"),
     ("Im Hauptmenü findest du die Astral-Akademie. Dort lernst du sämtliche Spezialkräfte, Kraftpaare, Teamkräfte, Power-ups und Wächtermechaniken mit Vorführungen und Übungen.","Find the Astral Academy in the main menu. Discover every special power, power pair, team ability, power-up and guardian mechanic through demonstrations and practice.")),
    (("Ultimate-Labor", "Ultimate Lab"),
     ("Im Ultimate-Labor kannst du alle sieben Gefährten und ihre Künste kostenlos trainieren. Nichts davon verbraucht Münzen, Ressourcen oder Inventar.","Practice the arts of all seven companions in the Ultimate Lab. You never spend coins, resources or inventory in training.")),
)


def _sp(a,de,en):
    return de if a.sprache.sprache=="de" else en


def _lokal(a,werte):
    return _sp(a,*werte)


class EinstiegsOberflaeche:
    """Drei Pflichtübungen; normaler Akademiekatalog bleibt unabhängig."""
    def __init__(self,a):
        self.app=a
        self.stufe=0
        self.phase="erklaerung"
        self.akademie=None
        self.ultimate=None
        self.speicherfehler=False
        a.audio.stimmen_zuruecksetzen()
        a.screen="einstieg"

    def _verlassen(self):
        if self.akademie is not None:
            self.akademie._animationen_stoppen()
        if self.ultimate is not None:
            self.ultimate.effekte.zuruecksetzen()
        self.app.audio.kino_aoi_stop()
        self.app.audio.stimmen_zuruecksetzen()
        self.app.screen="menue"
        self.app.einstieg=None

    def _uebung_starten(self):
        if self.stufe < len(LEKTIONEN):
            self.akademie=AkademieOberflaeche(self.app)
            self.akademie.einstieg_stufe=self.stufe+1
            if not self.akademie.lektion_starten(LEKTIONEN[self.stufe]):
                raise RuntimeError("Einführung: fehlende Akademieübung")
        else:
            self.ultimate=UltimateTraining(self.app,einstieg=True)
        self.phase="uebung"

    @property
    def uebung_fertig(self):
        if self.phase!="uebung":
            return False
        if self.stufe < len(LEKTIONEN):
            return self.akademie is not None and self.akademie.phase=="erfolg"
        u=self.ultimate
        return u is not None and u.fertig and not u.cutin_zeit and not u.effekte.aktiv

    def _uebung_abschliessen(self):
        if not self.uebung_fertig:
            return
        if self.akademie is not None:
            self.akademie._animationen_stoppen()
        self.app.audio.stimmen_zuruecksetzen()
        self.akademie=None
        self.ultimate=None
        self.stufe+=1
        self.phase="abschluss" if self.stufe==len(STUFEN) else "erklaerung"

    def _fortfahren(self):
        if self.phase=="erklaerung":
            self._uebung_starten()
        elif self.phase=="uebung":
            self._uebung_abschliessen()
        elif self.phase=="abschluss":
            try:
                self.app.speicherung.einstieg_abschliessen()
            except OSError:
                # Erst nach erfolgreichem Schreiben die normale Partie starten.
                self.speicherfehler=True
                return
            self.app.einstieg=None
            self.app._starte_level(1)

    def _sprache_wechseln(self):
        self.app._sprache_wechseln(_sp(self.app,"en","de"))

    def taste(self,taste):
        if taste==pygame.K_ESCAPE:
            self._verlassen();return
        if taste==pygame.K_TAB:
            self._sprache_wechseln();return
        if self.phase!="uebung":
            if taste in (pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_SPACE):
                self._fortfahren()
            return
        if self.stufe < len(LEKTIONEN):
            # Die normale Akademie-Navigation darf keine andere Lektion öffnen.
            if taste==pygame.K_n or (self.uebung_fertig and taste in (pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_SPACE)):
                self._uebung_abschliessen()
            else:
                self.akademie.taste(pygame.K_RETURN if taste==pygame.K_KP_ENTER else taste)
            return
        if self.uebung_fertig:
            if taste in (pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_SPACE,pygame.K_n):
                self._uebung_abschliessen()
            return
        if (self.ultimate.cutin_zeit and ist_kinosequenz(self.ultimate.typ,self.ultimate.cutin_dauer)
                and taste in (pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_SPACE)):
            self.ultimate.update(self.ultimate.cutin_zeit)
        elif taste in (pygame.K_F5,pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_SPACE):
            self.ultimate.starten()

    def klick(self,maus):
        if self.phase!="uebung":
            if EINSTIEG_MENU.collidepoint(maus):self._verlassen()
            elif EINSTIEG_SPRACHE.collidepoint(maus):self._sprache_wechseln()
            elif EINSTIEG_WEITER.collidepoint(maus):self._fortfahren()
            return
        if self.stufe < len(LEKTIONEN):
            if AK_ZURUECK.collidepoint(maus):self._verlassen()
            elif AK_VERLASSEN.collidepoint(maus):self._sprache_wechseln()
            elif AK_NAECHSTE.collidepoint(maus):self._uebung_abschliessen()
            else:self.akademie.klick(maus)
            return
        u=self.ultimate
        if u.cutin_zeit and ist_kinosequenz(u.typ,u.cutin_dauer):
            if KINOSKIP_TASTE.collidepoint(maus):
                u.update(u.cutin_zeit)
            return
        if u.ZURUECK.collidepoint(maus):self._verlassen()
        elif u.SPRACHE.collidepoint(maus):self._sprache_wechseln()
        elif u.START.collidepoint(maus):
            if self.uebung_fertig:self._uebung_abschliessen()
            else:u.starten()
        elif u.KARTEN[REN_TYP].collidepoint(maus) and not u.fertig:
            u.starten()

    def update(self,delta):
        if self.phase=="uebung":
            if self.stufe<len(LEKTIONEN):self.akademie.update(delta)
            else:self.ultimate.update(delta)

    def zeichnen(self):
        if self.phase=="uebung":
            if self.stufe<len(LEKTIONEN):self.akademie.zeichnen()
            else:self.ultimate.zeichnen()
            return
        a=self.app;d,b=a.darstellung,a.zeichenflaeche
        fertig=self.phase=="abschluss"
        d.hintergrund(b,a.zeit,a.reduziert,"himmel")
        b.blit(_hintergrundschatten(*b.get_size()),(0,0))
        a._zeichne_kopfzeile(_sp(a,"Erste Schritte", "First steps"),
            _sp(a,"Drei kurze Übungen vor deinem ersten Abenteuer · keine Kosten", "Three short exercises before your first adventure · no costs"))
        a._sprache_taste()
        for i,r in enumerate(EINSTIEG_SCHRITTE):
            absolviert=i<self.stufe
            farbe=GRUEN if absolviert else FARBEN[i] if i==self.stufe else (107,141,174)
            _rahmen(b,r,farbe,absolviert or i==self.stufe,not absolviert and i!=self.stufe)
            if absolviert:d.stern(b,(r.x+25,r.centery),12,True)
            else:d.text(b,str(i+1),(r.x+25,r.centery),23,farbe,True)
            _fit(d,b,_lokal(a,STUFEN[i][1]),(r.x+51,r.y+13),r.w-63,20,WEISS)
        r=EINSTIEG_BILD
        farbe=GRUEN if fertig else FARBEN[self.stufe]
        _rahmen(b,r,farbe,True)
        bild=pygame.Rect(r.x+13,r.y+13,r.w-26,346)
        if fertig:
            l=pygame.Rect(bild.x,bild.y,bild.w//2-3,bild.h)
            rr=pygame.Rect(l.right+6,l.y,bild.w-l.w-6,l.h)
            d.ausschnitt(b,"story_signatur_2.jpg",l);d.ausschnitt(b,"story_signatur_4.jpg",rr)
            d.stern(b,(bild.centerx,bild.bottom-28),18,True)
        elif self.stufe==1:
            # Das Übungsbrett zeigt genau die hier illustrierten Porträts.
            l=pygame.Rect(bild.x,bild.y,bild.w//2-3,bild.h)
            rr=pygame.Rect(l.right+6,l.y,bild.w-l.w-6,l.h)
            d.ausschnitt(b,"aktion_0.jpg",l);d.ausschnitt(b,"aktion_2.jpg",rr)
            d.spezialsymbol(b,(l.centerx,l.bottom-36),22,"explosion")
            d.spezialsymbol(b,(rr.centerx,rr.bottom-36),22,"aura")
        elif not d.ausschnitt(b,STUFEN[self.stufe][2],bild):
            d.ausschnitt(b,"aktion_4.jpg",bild)
        pygame.draw.rect(b,farbe,bild,2)
        _fit(d,b,_sp(a,"Astralkraft · Übung", "Astral power · practice") if not fertig else _sp(a,"Alle drei Übungen geschafft!", "All three exercises complete!"),(r.centerx,r.bottom-56),r.w-34,22,farbe,True)
        _fit(d,b,_sp(a,"Sicheres Übungsbrett · keine Kosten", "Safe practice board · no costs"),(r.centerx,r.bottom-27),r.w-30,15,WEISS,True)
        r=EINSTIEG_INFO;_rahmen(b,r,farbe,True)
        titel=_sp(a,"Dein Abenteuer kann beginnen!", "Your adventure can begin!") if fertig else _lokal(a,STUFEN[self.stufe][0])
        _fit(d,b,titel,(r.x+23,r.y+19),r.w-46,31,GOLD)
        texte=ABSCHLUSS_TEXTE if fertig else STUFEN[self.stufe][3]
        for i,(label,text) in enumerate(texte):
            y=r.y+76+i*119
            _fit(d,b,_lokal(a,label),(r.x+23,y),r.w-46,21,farbe)
            d.text_umgebrochen(b,_lokal(a,text),(r.x+23,y+31),r.w-46,19,WEISS)
            if i<2:pygame.draw.line(b,(78,124,156),(r.x+23,y+108),(r.right-23,y+108),1)
        d.taste(b,EINSTIEG_MENU,_sp(a,"Hauptmenü (Esc)","Main menu (Esc)"),a._hover(EINSTIEG_MENU),groesse=19)
        label=_sp(a,"Level 1 spielen (Enter)","Play Level 1 (Enter)") if fertig else _sp(a,"Jetzt selbst üben (Enter)","Practice now (Enter)")
        d.taste(b,EINSTIEG_WEITER,label,True,groesse=21)
        if self.speicherfehler:
            _fit(d,b,_sp(a,"Speichern fehlgeschlagen. Bitte erneut versuchen.","Save failed. Please try again."),(299,651),541,18,(255,151,151))
        elif not fertig:
            _fit(d,b,_sp(a,"Bei Abbruch beginnt der Kurs beim nächsten Start neu.","Leaving restarts the course the next time you play."),(299,651),541,17,WEISS)


def einstieg_oeffnen(a):
    a.einstieg=EinstiegsOberflaeche(a)
    return a.einstieg


def einstieg_taste(a,taste):
    if a.einstieg is not None:a.einstieg.taste(taste)


def einstieg_klick(a,maus):
    if a.einstieg is not None:a.einstieg.klick(maus)


def einstieg_aktualisieren(a,delta):
    if a.einstieg is not None:a.einstieg.update(delta)


def zeichne_einstieg(a):
    if a.einstieg is not None:a.einstieg.zeichnen()
