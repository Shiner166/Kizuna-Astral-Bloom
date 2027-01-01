"""Erinnerungsalbum: eine rein lesende, zweisprachige Sammlung im Astral Haven."""
from dataclasses import dataclass
import math
import pygame

from spiel.bindungen import (GEFAEHRTEN, begegnung_level, begegnung_status,
                            kostuem_varianten, kostuem_verfuegbar, kostuem_bilddatei)
from spiel.darstellung import BREITE, HOEHE, GOLD, CYAN, WEISS
from spiel.heldenoberflaeche import _fit, _rahmen, _sprache
from spiel.narrativ import entwickler_story_frei
from spiel.spielmodi import festival_kostuem

KATEGORIEN = (("Geschichte", "Story"), ("Gefährten", "Companions"),
              ("Begegnungen", "Encounters"), ("Kostüme", "Outfits"),
              ("Wächter", "Guardians"), ("Andenken", "Keepsakes"))
KATEGORIE_TASTEN = tuple(pygame.Rect(26, 127+i*79, 230, 68) for i in range(6))
KARTEN = tuple(pygame.Rect(274+(i%2)*253, 127+(i//2)*165, 241, 153) for i in range(6))
ZURUECK = pygame.Rect(28, 648, 228, 48)
LINKS = pygame.Rect(275, 648, 100, 48)
RECHTS = pygame.Rect(676, 648, 100, 48)
AKTION = pygame.Rect(814, 648, 218, 48)
BILD_TASTE = pygame.Rect(1043, 648, 210, 48)
SPRACHE = pygame.Rect(1110, 30, 124, 42)
DETAIL = pygame.Rect(796, 127, 468, 507)
VORSCHAU = pygame.Rect(812, 143, 436, 280)
_MATT = (159, 185, 204)
_GRUEN = (141, 229, 188)
_KAPITEL = (4, 8, 12, 16, 20)

# Das Album speichert keine eigenen Fortschrittskopien. Bereits freigeschaltete
# Inhalte werden live aus dem Spielstand berechnet; Wiederholungen sind lesend.
@dataclass(frozen=True)
class AlbumEintrag:
    id: str
    titel: str
    beschreibung: str
    bild: str
    frei: bool
    aktion: tuple = ()


def album_eintraege(a, kategorie: int) -> list[AlbumEintrag]:
    d = a.speicherung.daten
    t = a.uebersetzung
    lang = a.sprache.sprache
    lok = lambda de, en: _sprache(a, de, en)
    fertig = set(d.get("abgeschlossen", []))
    gesehen = set(d.get("story_gesehen", []))
    name = lambda typ: t(f"figur.{typ}")
    text = lambda paar: paar[0 if lang == "de" else 1]
    result = []
    if kategorie == 0:
        # Zuerst die fünf eigens illustrierten Kapitelabschlüsse, danach alle
        # anderen Story-Szenen. Die Illustration erscheint normalerweise
        # erst nach dem Sieg; explizite Entwicklertests dürfen sie ansehen.
        szenen = list(a.narrativ.szenen)
        story_test = entwickler_story_frei(d)
        def illustration(s):
            return s["zeitpunkt"] == "nach" and s["level"] in _KAPITEL
        szenen.sort(key=lambda s: (not illustration(s), s["level"]))
        for s in szenen:
            kapitel = illustration(s)
            level = s["level"]
            stadt = s["zeitpunkt"] == "stadt"
            frei = story_test or (level in fertig if kapitel else
                                 level <= max(fertig, default=0) if stadt else
                                 s["id"] in gesehen or level in fertig)
            titel = s["titel"][lang] if frei else lok(
                f"Kapitel {_KAPITEL.index(level)+1} · Illustration" if kapitel else f"Szene · Level {level}",
                f"Chapter {_KAPITEL.index(level)+1} · Illustration" if kapitel else f"Scene · Level {level}")
            info = lok("Spiele diese Erinnerung erneut ab. Die Handlung und dein Fortschritt bleiben unverändert.",
                       "Replay this memory. Your story and progress remain unchanged.") if frei else lok(
                           f"Schließe Level {level} ab, um diese Erinnerung zu entdecken.",
                           f"Complete level {level} to discover this memory.")
            bild = f"album_{_KAPITEL.index(level)}.jpg" if kapitel else s["hintergrund"]
            result.append(AlbumEintrag(s["id"], titel, info, bild, frei, ("story", s)))
    elif kategorie == 1:
        # Kurze Biografien, die an die ausführlichen Begegnungen anknüpfen.
        bios = (
            ("Aoi stammt vom Gläsernen Meer. Sie kennt die Melodien der Gezeiten und sucht für alle eine sichere Küste. In Haven lernt sie, Verantwortung zu teilen und selbst Ruhe zuzulassen.",
             "Aoi comes from the Glass Sea. She knows the melodies of the tides and seeks a safe shore for everyone. In Haven she learns to share responsibility and allow herself to rest."),
            ("Yuki bewahrt die Erinnerungen des gefrorenen Sternenarchivs. Was verloren scheint, will sie verstehen. Mit ihren Freunden lernt sie, dass Wandel Erinnerungen nicht entwertet.",
             "Yuki protects the memories of the frozen Star Archive. She seeks to understand what seems lost. Her friends teach her that change does not erase the value of memories."),
            ("Hana wuchs in einem Kirschblütendorf auf, wo ihre erste astrale Blüte erwachte. Ihr offener Garten soll Reisenden einen Ort zum Atemholen schenken. Auch ihre eigene Verletzlichkeit darf dort Platz haben.",
             "Hana grew up in a cherry-blossom village, where her first astral flower awakened. Her open garden offers travellers a place to breathe, including room for her own vulnerability."),
            ("Luna ist eine Mondseherin. In guter Absicht öffnete sie ein Tor und trägt die Folgen. Sie lernt, Schuld nicht mit Einsamkeit zu verwechseln und Entscheidungen gemeinsam zu treffen.",
             "Luna is a moon seer. She opened a gate with good intentions and bears the consequences. She learns not to mistake guilt for solitude, and to make choices together."),
            ("Ren wurde bei der Dämmerwache ausgebildet. Für ihn bedeutet Pflicht, dass alle heil heimkehren. Seine Gefährten zeigen ihm, dass Wachsamkeit auch Vertrauen und Pausen braucht.",
             "Ren trained with the Twilight Watch. To him, duty means bringing everyone home safely. His companions show him that vigilance needs trust and rest as well."),
            ("Kai hütet den Wald und sammelt Geschichten seiner Bäume. Er respektiert die Wurzeln und teilt sein Wissen, ohne es für sich allein zu beanspruchen. Der Garten ist für ihn eine gemeinsame Aufgabe.",
             "Kai tends the forest and gathers the stories of its trees. He respects their roots and shares knowledge without claiming it as his own. He sees the garden as a shared task."),
            ("Akio stammt aus der Stadt der Leuchtglut. Für ihn ist Feuer mehr als Zerstörung: Es ist Wärme und Handwerk. Sein Humor hält die Gruppe auch in schwierigen Zeiten zusammen.",
             "Akio comes from the City of Luminous Embers. To him fire means more than destruction: it is warmth and craftsmanship. His humour keeps the group together in difficult times.")
        )
        for typ, bio in enumerate(bios):
            level = begegnung_level(typ, 0)
            frei = d.get("freigeschaltet", 1) >= level
            result.append(AlbumEintrag(f"bio_{typ}", name(typ) if frei else lok("Unbekannter Gefährte","Unknown companion"),
                text(bio) if frei else lok(f"Schalte Level {level} frei.",f"Unlock level {level}."),
                f"aktion_{typ}.jpg", frei))
    elif kategorie == 2:
        for typ, figur in enumerate(GEFAEHRTEN):
            for i, begegnung in enumerate(figur.begegnungen):
                frei = begegnung_status(d, typ, i) == "abgeschlossen"
                titel = f"{name(typ)} · {text(begegnung.titel)}" if frei else lok(f"{name(typ)} · Begegnung {i+1}",f"{name(typ)} · Encounter {i+1}")
                info = lok("Erlebe die gesamte Begegnung mit deiner damaligen Entscheidung erneut.",
                           "Relive the complete encounter with your original choice.") if frei else lok(
                            f"Schließe {name(typ)}s Begegnung {i+1} im Gefährtenportal ab.",
                            f"Complete {name(typ)}'s encounter {i+1} in the companion portal.")
                result.append(AlbumEintrag(f"bindung_{typ}_{i}", titel, info, f"begegnung_{typ}_{i}.jpg", frei, ("bindung", typ, i)))
    elif kategorie == 3:
        for typ, figur in enumerate(GEFAEHRTEN):
            for v in kostuem_varianten(typ):
                frei = kostuem_verfuegbar(d, typ, v)
                if v == "standard":
                    titel, bedingung = lok("Standardkleidung","Standard outfit"), lok("Von Anfang an verfügbar.","Available from the start.")
                elif v == "fest":
                    titel, bedingung = lok("Festkleidung","Festive outfit"), lok("Sammle 90 Charakter-EP.","Earn 90 character XP.")
                elif v == "bindung":
                    titel, bedingung = text(figur.kostuem), lok("Erreiche Bindungsstufe 2.","Reach bond rank 2.")
                else:
                    saison = v[9:]
                    titel = text(festival_kostuem(saison,typ)[1])
                    bedingung = lok(f"Beende alle drei Etappen: {t('saison.'+saison)}.",f"Complete all three stages: {t('saison.'+saison)}.")
                info = lok("In der Garderobe kannst du freigeschaltete Kostüme anlegen.",
                           "Equip unlocked outfits in the wardrobe.") if frei else bedingung
                result.append(AlbumEintrag(f"kostuem_{typ}_{v}", f"{name(typ)} · {titel}", info, kostuem_bilddatei(typ,v,gross=True), frei))
    elif kategorie == 4:
        for i, level in enumerate(_KAPITEL):
            frei = level in fertig
            result.append(AlbumEintrag(f"waechter_{i}", t(f"hueter.{i+1}") if frei else lok(f"Wächter {i+1}",f"Guardian {i+1}"),
                t(f"hueter.intro.{i+1}") if frei else lok(f"Besiege den Wächter in Level {level}.",f"Defeat the guardian in level {level}."),
                f"boss_{i}.jpg", frei))
    elif kategorie == 5:
        from spiel.expeditionen import ANDENKEN, gesammelte_andenken
        gesammelt = {eintrag.id for eintrag in gesammelte_andenken(d)}
        for e in ANDENKEN:
            frei = e.id in gesammelt
            result.append(AlbumEintrag(e.id, text(e.titel) if frei else lok(f"{name(e.held)} · Andenken", f"{name(e.held)} · Keepsake"),
                text(e.geschichte) if frei else lok(f"Finde {name(e.held)}s Andenken auf einer passenden Expedition.",
                                                     f"Find {name(e.held)}'s keepsake on a suitable expedition."),
                e.bild, frei))
    return result


def album_oeffnen(a, rueckkehr="menue"):
    a.album_kategorie = 0
    a.album_index = 0
    a.album_rueckkehr = rueckkehr
    a.album_zoom = False
    a.screen = "album"


def _auswahl(a):
    liste = album_eintraege(a, a.album_kategorie)
    a.album_index = max(0, min(a.album_index, len(liste)-1))
    return liste, liste[a.album_index] if liste else None


def _wechsel(a, kategorie):
    a.album_kategorie = kategorie % len(KATEGORIEN)
    a.album_index = 0
    a.album_zoom = False


def _seite(a, delta):
    liste, _ = _auswahl(a)
    letzte = max(0,(len(liste)-1)//6)
    a.album_index = max(0,min(letzte,a.album_index//6+delta))*6


def _aktion(a):
    _, e = _auswahl(a)
    if not e or not e.frei:
        return
    if e.aktion and e.aktion[0] == "story":
        a.narrativ.zeige(e.aktion[1], "album", wiederholung=True)
    elif e.aktion and e.aktion[0] == "bindung":
        _, typ, index = e.aktion
        a._bindung_oeffnen(typ, "album")
        if not a.bindungsoberflaeche.erinnerung_oeffnen(index):
            a.screen = "album"
    else:
        a.album_zoom = True


def album_taste(a, taste):
    if a.album_zoom:
        if taste in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
            a.album_zoom = False
        return
    if taste == pygame.K_ESCAPE:
        a.screen = a.album_rueckkehr
    elif taste == pygame.K_TAB:
        a._sprache_wechseln("en" if a.sprache.sprache == "de" else "de")
    elif pygame.K_1 <= taste <= pygame.K_6:
        _wechsel(a, taste-pygame.K_1)
    elif taste in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
        a.album_index += {pygame.K_LEFT:-1, pygame.K_RIGHT:1, pygame.K_UP:-2, pygame.K_DOWN:2}[taste]
        _auswahl(a)
    elif taste in (pygame.K_PAGEUP, pygame.K_PAGEDOWN):
        _seite(a, -1 if taste == pygame.K_PAGEUP else 1)
    elif taste in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
        _aktion(a)


def album_klick(a, maus):
    if a.album_zoom:
        # Vollbildillustration: einmal klicken oder Escape schließt sie.
        a.album_zoom = False
        return
    if ZURUECK.collidepoint(maus):
        a.screen = a.album_rueckkehr
    elif SPRACHE.collidepoint(maus):
        album_taste(a, pygame.K_TAB)
    elif LINKS.collidepoint(maus):
        _seite(a, -1)
    elif RECHTS.collidepoint(maus):
        _seite(a, 1)
    elif AKTION.collidepoint(maus):
        _, e = _auswahl(a)
        if e and e.aktion:
            _aktion(a)
    elif BILD_TASTE.collidepoint(maus) or VORSCHAU.collidepoint(maus):
        _, e = _auswahl(a)
        a.album_zoom = bool(e and e.frei)
    else:
        for i, r in enumerate(KATEGORIE_TASTEN):
            if r.collidepoint(maus):
                _wechsel(a,i)
                return
        liste, _ = _auswahl(a)
        basis = a.album_index//6*6
        for i, r in enumerate(KARTEN):
            if r.collidepoint(maus) and basis+i < len(liste):
                a.album_index = basis+i
                return


def _schloss(b, r):
    # Kein Emoji und keine Schriftabhängigkeit.
    x,y=r.center
    farbe=(133,165,190)
    pygame.draw.arc(b,farbe,(x-10,y-19,20,22),0,math.pi,3)
    pygame.draw.rect(b,farbe,(x-14,y-7,28,21),2,border_radius=4)
    pygame.draw.circle(b,farbe,(x,y+1),3)
    pygame.draw.line(b,farbe,(x,y+3),(x,y+8),2)


def _bild(a, eintrag, rect, ganz=False):
    d,b=a.darstellung,a.zeichenflaeche
    pygame.draw.rect(b,(12,33,57),rect,border_radius=7)
    if eintrag.frei:
        if ganz:
            original = d._originalbild(eintrag.bild)
            if original:
                w,h=original.get_size()
                faktor=min(rect.w/w,rect.h/h)
                r=pygame.Rect(0,0,max(1,round(w*faktor)),max(1,round(h*faktor)))
                r.center=rect.center
                if d.bild(b,eintrag.bild,r):
                    return
        elif d.ausschnitt(b,eintrag.bild,rect):
            return
        # Ein fehlendes Asset macht das Album nicht unbenutzbar.
        _fit(d,b,_sprache(a,"Bild nicht verfügbar","Artwork unavailable"),rect.center,rect.w-20,18,_MATT,True)
    else:
        for i in range(1,4):
            radius=min(rect.w,rect.h)//2*i//4
            pygame.draw.circle(b,(24,53,79),rect.center,radius,1)
        _schloss(b,rect)


def _textblock(a, text, rect, groesse=19):
    """Absatzformat mit expliziter Höhenprüfung; keine überlappenden Texte."""
    d,b=a.darstellung,a.zeichenflaeche
    for g in range(groesse, 12, -1):
        schrift=d.schrift(g)
        zeilen=[]; zeile=""
        for wort in text.split():
            kandidat=(zeile+" "+wort).strip()
            if zeile and schrift.size(kandidat)[0]>rect.w:
                zeilen.append(zeile); zeile=wort
            else:
                zeile=kandidat
        if zeile: zeilen.append(zeile)
        hoehe=schrift.get_linesize()+3
        if len(zeilen)*hoehe <= rect.h:
            for i,z in enumerate(zeilen):
                d.text(b,z,(rect.x,rect.y+i*hoehe),g,WEISS)
            return
    # Bei unerwartet langen lokalisierten Inhalten scrollt die Zoomansicht
    # nicht: statt Überlauf bleibt die Kartenfassung auf ihren Bereich begrenzt.
    alt=b.get_clip(); b.set_clip(rect)
    d.text_umgebrochen(b,text,rect.topleft,rect.w,13,WEISS)
    b.set_clip(alt)


def zeichne_album(a):
    d,b=a.darstellung,a.zeichenflaeche
    lok=lambda de,en:_sprache(a,de,en)
    liste,e=_auswahl(a)
    d.hintergrund(b,a.zeit,a.reduziert,"kosmos")
    schatten=pygame.Surface((BREITE,HOEHE),pygame.SRCALPHA)
    schatten.fill((4,14,31,175)); b.blit(schatten,(0,0))
    if a.album_zoom and e and e.frei:
        _fit(d,b,e.titel,(640,35),1150,30,GOLD,True)
        _bild(a,e,pygame.Rect(30,75,1220,570),ganz=True)
        d.text(b,lok("Klick oder Esc zum Schließen","Click or Esc to close"),(640,678),19,WEISS,True)
        return
    _fit(d,b,lok("Erinnerungsalbum","Memory Album"),(30,25),800,38,GOLD)
    alle=[album_eintraege(a,i) for i in range(6)]
    frei=sum(x.frei for kat in alle for x in kat); gesamt=sum(map(len,alle))
    _fit(d,b,lok(f"{frei} / {gesamt} Erinnerungen gesammelt",f"{frei} / {gesamt} memories collected"),(32,78),780,19,WEISS)
    a._sprache_taste()
    for i,r in enumerate(KATEGORIE_TASTEN):
        aktiv=i==a.album_kategorie
        _rahmen(b,r,GOLD if aktiv else CYAN,aktiv or a._hover(r))
        _fit(d,b,KATEGORIEN[i][0 if a.sprache.sprache=="de" else 1],(r.x+14,r.y+9),r.w-28,21,GOLD if aktiv else WEISS)
        anzahl=sum(x.frei for x in alle[i])
        _fit(d,b,f"{anzahl} / {len(alle[i])}",(r.x+15,r.y+37),95,16,_MATT)
        d.fortschrittsbalken(b,pygame.Rect(r.x+101,r.y+46,r.w-116,5),anzahl/max(1,len(alle[i])),GOLD if aktiv else CYAN)
    basis=a.album_index//6*6
    for i,r in enumerate(KARTEN):
        if basis+i>=len(liste):
            continue
        x=liste[basis+i]; aktiv=basis+i==a.album_index
        _rahmen(b,r,GOLD if aktiv else CYAN,aktiv or a._hover(r))
        _bild(a,x,pygame.Rect(r.x+7,r.y+7,r.w-14,103),ganz=a.album_kategorie in (1,2,3,5))
        _fit(d,b,x.titel,(r.centerx,r.y+123),r.w-15,16,WEISS if x.frei else _MATT,True)
        pygame.draw.circle(b,_GRUEN if x.frei else _MATT,(r.right-12,r.y+12),4)
    _rahmen(b,DETAIL,GOLD)
    if e:
        _bild(a,e,VORSCHAU,ganz=True)
        _fit(d,b,e.titel,(DETAIL.x+18,438),DETAIL.w-36,24,GOLD)
        _fit(d,b,lok("Freigeschaltet","Collected") if e.frei else lok("Gesperrt","Locked"),(DETAIL.x+19,475),420,17,_GRUEN if e.frei else _MATT)
        _textblock(a,e.beschreibung,pygame.Rect(DETAIL.x+18,505,DETAIL.w-36,112))
    d.taste(b,ZURUECK,lok("Zurück · Esc","Back · Esc"),a._hover(ZURUECK),groesse=19)
    d.taste(b,LINKS,lok("Vorherige","Previous"),a._hover(LINKS),deaktiviert=basis==0,groesse=16)
    d.taste(b,RECHTS,lok("Nächste","Next"),a._hover(RECHTS),deaktiviert=basis+6>=len(liste),groesse=16)
    d.text(b,f"{basis//6+1} / {max(1,(len(liste)+5)//6)}",(525,672),20,WEISS,True)
    if e and e.aktion:
        d.taste(b,AKTION,lok("Erinnerung erleben","Replay memory"),
                a._hover(AKTION),deaktiviert=not e.frei,groesse=17)
    d.taste(b,BILD_TASTE,lok("Vollbild","Full view"),a._hover(BILD_TASTE),deaktiviert=not bool(e and e.frei),groesse=17)
