"""Vier dauerhaft verfügbare, erzählerische Festepisoden mit je drei Etappen.

Die kosmetischen Belohnungen sind optional. Kein Kalender, kein Internet, kein
Zeitdruck. Die Story ist unabhängig vom jeweiligen Kostüm des Spielers.
"""
import pygame
from spiel.darstellung import CYAN, GOLD, WEISS
from spiel.heldenoberflaeche import _fit, _rahmen, _funkeln, _sprache, _hintergrundschatten
from spiel.spielmodi import (SAISONEN, SAISON_WELTEN, FESTIVAL_PRAEMIEN, FESTIVAL_STUFEN,
    festival_fortschritt, festival_freigeschaltet, festival_kostuem, festival_kostueme,
    festival_rekord_schluessel, zusatzlevel)
from spiel.weltoberflaeche import ZURUECK

# Die bekannten vier Karten behalten ihre Eingabefläche. Die neue Detailansicht
# stellt die eigentlichen Etappen, Ziele und die Geschichte zur Auswahl.
FEST_TASTEN = tuple(pygame.Rect(42+i*304,140,292,443) for i in range(4))
FEST_STUFEN_TASTEN = tuple(pygame.Rect(625,155+i*144,609,132) for i in range(3))
FEST_SPIELEN = pygame.Rect(625,604,425,65)
FEST_GARDEROBE = pygame.Rect(65,540,505,49)
# Bei zwei Belohnungen bleiben beide separat anklickbar. Der Mittelpunkt
# der bisherigen Schaltfläche gehört weiterhin dem ursprünglichen Kostüm.
FEST_GARDEROBE_ERSTE = pygame.Rect(65,540,255,49)
FEST_GARDEROBE_ZWEITE = pygame.Rect(326,540,244,49)
FEST_SPRACHE = pygame.Rect(1110,30,124,42)
FEST_FARBEN = ((255,158,205),(93,231,245),(255,179,93),(220,237,255))
GRUEN = (121,237,181)

# (Titel der Etappe, Auftakt, Nachklang), jeweils Deutsch / Englisch.
# Die kleinen Episoden verraten keine erst später enthüllten Kampagnenereignisse.
FEST_GESCHICHTEN = (
    (
        (("Das verstummte Blütenfest", "The silent blossom festival"),
         ("Hana hat Laternen aufgehängt, doch die Blüten bleiben geschlossen. „Wir finden heraus, warum! Hilfst du mir, die versiegelten Wurzeln zu lösen?“", "Hana's lanterns are ready, but the blossoms remain closed. “We'll find out why! Help me free the sealed roots?”"),
         ("„Schau! Die ersten Knospen öffnen sich. Aber der Baum am Weiher schläft noch.“", "“Look! The first buds are opening. But the tree by the pond is still asleep.”")),
        (("Ein verlorener Wunsch", "A lost wish"),
         ("Ein versiegelter Baum hält die Wünsche der Reisenden fest. Hana hebt einen Wunschzettel auf. „Keiner soll hier ohne Hoffnung abreisen.“", "A sealed tree holds the travellers' wishes captive. Hana picks up a wish slip. “No one should leave here without hope.”"),
         ("„Alle Zettel sind wieder da! Hörst du? Die Kinder singen schon am Weiher.“", "“All the wishes are back! Listen, the children are singing by the pond.”")),
        (("Ein Blütenmeer für alle", "A sea of blossoms"),
         ("Noch trennt ein Siegel die Gärten von der Stadt. Hana streckt die Hand aus. „Komm. Öffnen wir den letzten Weg, damit alle mitfeiern.“", "One seal still divides the gardens from the town. Hana reaches out. “Come. Let's open the last path so everyone can celebrate.”"),
         ("Blüten regnen in die Gassen. Hana lacht: „Ein Kleid für das nächste Fest! Und ein Platz unter dem Blütenbaum bleibt für dich frei.“", "Petals rain through the streets. Hana laughs. “An outfit for our next festival! And I'll save you a place beneath the blossom tree.”")),
    ),
    (
        (("Das Lied der Gezeiten", "Song of the tides"),
         ("Kai betrachtet einen Kompass, der nur auf eine leere Bucht zeigt. „Eigenartig. Die Sommerströme schweigen. Begleitest du mich?“", "Kai studies a compass that points to an empty bay. “Curious. The summer currents are silent. Will you come with me?”"),
         ("„Die Strömung kehrt zurück. Dahinter liegt offenbar eine verborgene Lagune.“", "“The current is returning. Apparently there's a hidden lagoon beyond it.”")),
        (("Die versunkene Laterne", "The sunken lantern"),
         ("Eine Glaskugel blinkt unter Wasser. Kai kniet am Ufer. „Eine alte Festlaterne. Wir könnten ihr Licht zurückholen, ohne die Riffe zu stören.“", "A glass orb flickers below the water. Kai kneels on the shore. “An old festival lantern. We can restore its light without disturbing the reefs.”"),
         ("„Ihr Licht wärmt sogar das Wasser. Vielleicht war Ruhe genau das richtige Werkzeug.“", "“Its light even warms the water. Perhaps patience was the right tool after all.”")),
        (("Die Küste aus Sternenglas", "The star-glass shore"),
         ("Als die Sonne sinkt, versperrt ein letztes Siegel den Bootssteg. „Ich habe eine Idee“, sagt Kai. „Lenken wir die Strömung gemeinsam.“", "As the sun sets, one final seal blocks the jetty. “I have an idea,” Kai says. “Let's guide the current together.”"),
         ("Am Ufer schwimmen die Laternen hinaus. Kai lächelt. „Ein neues Gewand für warme Nächte. Und diesmal hinterlassen wir keine Spur außer Licht.“", "Lanterns drift away from shore. Kai smiles. “New clothes for warm nights. And this time we'll leave no trace but light.”")),
    ),
    (
        (("Die Laternen der Geister", "Lanterns of the spirits"),
         ("Im Geisterwald sind alle Kürbislaternen erloschen. Luna lauscht. „Die Schatten wollen nicht erschrecken. Sie suchen etwas.“", "Every pumpkin lantern in the spirit forest has gone dark. Luna listens. “These shadows don't wish to frighten us. They're looking for something.”"),
         ("„Die Laternen kennen den Weg. Hinter den Bäumen wartet die erste Maske.“", "“The lanterns know the way. Behind those trees waits the first mask.”")),
        (("Die Maske ohne Namen", "The nameless mask"),
         ("Eine leere Maske hängt an einem Ast. „Sie hat ihren Besitzer vergessen“, flüstert Luna. „Holen wir ihr die Erinnerungen zurück.“", "An empty mask hangs from a branch. “It has forgotten its owner,” Luna whispers. “Let's return its memories.”"),
         ("Luna betrachtet die Maske. „Jetzt erinnert sie sich. Die Schatten haben nur ihren Tanz vermisst.“", "Luna studies the mask. “Now it remembers. The shadows only missed their dance.”")),
        (("Ball der Mondschatten", "Ball of moonlit shadows"),
         ("Das Waldtor zur Lichtung ist noch versiegelt. Luna reicht dir ihre Laterne. „Nicht alles, was im Dunkeln lebt, muss für immer verborgen bleiben.“", "The forest gate is still sealed. Luna hands you her lantern. “Not everything that lives in darkness has to remain hidden forever.”"),
         ("Die Schatten tanzen im Mondschein. Luna lächelt. „Meine Maskerade ist bereit. Vielleicht tanzen wir, bis der letzte Stern verblasst.“", "The shadows dance in the moonlight. Luna smiles. “My masquerade is ready. Perhaps we'll dance until the last star fades.”")),
    ),
    (
        (("Ein Feuer im Schnee", "A fire in the snow"),
         ("Akio schüttelt Schnee von der Schulter. „Die Festfeuer sind aus. An mir soll es nicht liegen! Los, wir befreien die eingefrorenen Lichter.“", "Akio brushes snow off his shoulder. “The festival fires have gone out. Not on my watch! Come on, let's free those frozen lights.”"),
         ("„Na also! Aber am Bergpass fehlt noch ein Feuer. Warm einpacken, wir gehen weiter.“", "“There we go! But one fire's still missing at the mountain pass. Wrap up warm, we're going on.”")),
        (("Der schlafende Winterpass", "The sleeping winter pass"),
         ("Die Funken erreichen eine verschlossene Brücke nicht. Akio verschränkt die Arme. „Schmelzen wäre einfach. Wir müssen die Siegel brechen, ohne die Brücke zu beschädigen.“", "The sparks can't reach a sealed bridge. Akio folds his arms. “Melting would be easy. We've got to break the seals without damaging the bridge.”"),
         ("„Ha! Die Brücke hält. Zugegeben, Geduld ist manchmal besser als ein Feuerball.“", "“Ha! The bridge is solid. All right, patience sometimes beats a fireball.”")),
        (("Das Fest der Winterglut", "The winter ember festival"),
         ("Hinter dem Pass wartet das große Feuerbecken. Akio grinst. „Noch ein Siegel. Danach bekommt jeder heißen Tee. Jetzt zeigen wir dem Winter, wie's geht!“", "Beyond the pass waits the great fire bowl. Akio grins. “One last seal. Hot tea for everyone after that. Let's show winter how it's done!”"),
         ("Funken steigen in den Schneehimmel. Akio grinst. „Ein Mantel, der was aushält! Und wenn mir kalt wird, weißt du ja, wo wir uns treffen.“", "Sparks rise into the snowy sky. Akio grins. “A coat that can take a beating! And if I get cold, you know where we'll meet.”")),
    ),
)


def _lokal(a, text):
    return text[0 if a.sprache.sprache == "de" else 1]


def festival_oeffnen(a):
    a.fest_fokus = max(0, min(len(SAISONEN)-1, getattr(a, "fest_fokus", 0)))
    a.fest_stufe = 1
    a.screen = "festival"


def _detail_oeffnen(a, index):
    a.fest_fokus = index
    a.fest_stufe = min(FESTIVAL_STUFEN, festival_fortschritt(a.speicherung.daten, SAISONEN[index])+1)
    a.screen = "festival_detail"


def festival_rueckkehr(a):
    """Nach Match/Abbruch das gespielte Kapitel erneut anzeigen.

    Bei Sieg erscheint genau sein Nachklang; die nächste Etappe ist anwählbar.
    Die Funktion verändert weder den Spielstand noch die Kampagne.
    """
    level = getattr(getattr(a, "spiel", None), "level", None)
    if level is not None and level.modus == "festival" and level.saison in SAISONEN:
        a.fest_fokus = SAISONEN.index(level.saison)
        a.fest_stufe = level.festival_stufe or 1
        a.screen = "festival_detail"
    else:
        festival_oeffnen(a)
    return a.screen


def _etappe_starten(a):
    saison = SAISONEN[a.fest_fokus]
    if festival_freigeschaltet(a.speicherung.daten,saison,a.fest_stufe):
        a._starte_konfiguration(zusatzlevel("festival",saison=a.fest_fokus,stufe=a.fest_stufe))


def _garderobe(a, index=0):
    """Jede Belohnung ansehen; Anlegen bleibt eine freiwillige Wahl."""
    from spiel.heldenoberflaeche import garderobe_oeffnen
    saison = SAISONEN[a.fest_fokus]
    kostueme = festival_kostueme(saison)
    if 0 <= index < len(kostueme):
        a.sammlung_fokus = kostueme[index][0]
        garderobe_oeffnen(a, rueckkehr="festival_detail", saisonal=True)


def festival_taste(a, taste):
    if taste == pygame.K_TAB:
        a._sprache_wechseln("en" if a.sprache.sprache == "de" else "de")
    elif a.screen == "festival":
        if taste == pygame.K_ESCAPE:
            a.screen = "modi"
        elif taste in (pygame.K_LEFT, pygame.K_RIGHT):
            a.fest_fokus = (a.fest_fokus + (1 if taste == pygame.K_RIGHT else -1)) % len(SAISONEN)
        elif taste in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            _detail_oeffnen(a,a.fest_fokus)
        elif pygame.K_1 <= taste <= pygame.K_4:
            _detail_oeffnen(a,taste-pygame.K_1)
    else:
        if taste == pygame.K_ESCAPE:
            a.screen = "festival"
        elif taste in (pygame.K_LEFT,pygame.K_UP,pygame.K_RIGHT,pygame.K_DOWN):
            a.fest_stufe = 1 + (a.fest_stufe-1 + (-1 if taste in (pygame.K_UP,pygame.K_LEFT) else 1)) % FESTIVAL_STUFEN
        elif pygame.K_1 <= taste <= pygame.K_3:
            a.fest_stufe = 1 + taste-pygame.K_1
        elif taste in (pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_SPACE):
            _etappe_starten(a)
        elif taste == pygame.K_k:
            _garderobe(a)
        elif taste == pygame.K_l:
            _garderobe(a, 1)


def festival_klick(a, maus):
    if FEST_SPRACHE.collidepoint(maus):
        a._sprache_wechseln("en" if a.sprache.sprache == "de" else "de")
    elif ZURUECK.collidepoint(maus):
        a.screen = "modi" if a.screen == "festival" else "festival"
    elif a.screen == "festival":
        for i, rect in enumerate(FEST_TASTEN):
            if rect.collidepoint(maus):
                _detail_oeffnen(a,i)
                return
    elif FEST_SPIELEN.collidepoint(maus):
        _etappe_starten(a)
    elif FEST_GARDEROBE.collidepoint(maus):
        kostueme = festival_kostueme(SAISONEN[a.fest_fokus])
        if len(kostueme) == 1:
            _garderobe(a)
        elif FEST_GARDEROBE_ERSTE.collidepoint(maus):
            _garderobe(a)
        elif FEST_GARDEROBE_ZWEITE.collidepoint(maus):
            _garderobe(a,1)
    else:
        for i, rect in enumerate(FEST_STUFEN_TASTEN):
            if rect.collidepoint(maus):
                a.fest_stufe = i+1
                return


def _teilchen(a, rect, index, menge):
    """Jede Saison besitzt eigene, kleine atmosphärische Formen."""
    if a.reduziert:
        return
    b, zeit, farbe = a.zeichenflaeche, a.zeit, FEST_FARBEN[index]
    clip = b.get_clip()
    b.set_clip(rect)
    for i in range(menge):
        x = rect.x + int((i*73+zeit*(9 + (i%3)*3)) % rect.w)
        y = rect.y + int((i*57+zeit*(15+i%3)*(-1 if index==1 else 1)) % rect.h)
        r = 2+i%3
        if index == 0:
            pygame.draw.ellipse(b,farbe,pygame.Rect(x,y,r*3,r))
        elif index == 1:
            pygame.draw.circle(b,farbe,(x,y),r+1,1)
        elif index == 2:
            _funkeln(b,(x,y),r+2,farbe)
        else:
            pygame.draw.line(b,farbe,(x-r,y),(x+r,y),1)
            pygame.draw.line(b,farbe,(x,y-r),(x,y+r),1)
    b.set_clip(clip)


def _fortschritt(a, rect, stand, farbe):
    d,b = a.darstellung,a.zeichenflaeche
    for n in range(1,4):
        x=rect.x+round((n-.5)*rect.w/3)
        if n < 3:
            pygame.draw.line(b,farbe if n<=stand else (75,100,132),(x,rect.centery),(x+rect.w//3,rect.centery),2)
        pygame.draw.circle(b,GRUEN if n<=stand else (18,44,74),(x,rect.centery),14)
        pygame.draw.circle(b,GRUEN if n<=stand else farbe,(x,rect.centery),14,2)
        if n<=stand:
            pygame.draw.lines(b,(9,44,41),False,[(x-5,rect.centery),(x-1,rect.centery+4),(x+6,rect.centery-5)],3)
        else:
            d.text(b,str(n),(x,rect.centery),15,WEISS,True)


def _hub(a):
    d,b,t = a.darstellung,a.zeichenflaeche,a.uebersetzung
    d.hintergrund(b,a.zeit,a.reduziert,"kosmos")
    b.blit(_hintergrundschatten(*b.get_size()),(0,0))
    a._zeichne_kopfzeile(t("modus.festival"),_sprache(a,"Vier Geschichten · je drei Etappen · immer verfügbar", "Four stories · three stages each · always available"))
    daten=a.speicherung.daten
    for i,(rect,saison) in enumerate(zip(FEST_TASTEN,SAISONEN)):
        farbe=FEST_FARBEN[i]; stand=festival_fortschritt(daten,saison)
        _rahmen(b,rect,farbe,i==a.fest_fokus or a._hover(rect))
        ar=pygame.Rect(rect.x+10,rect.y+11,rect.width-20,175)
        d.ausschnitt(b,"festival_"+saison+".jpg",ar)
        _teilchen(a,ar,i,14)
        _fit(d,b,t("saison."+saison),(rect.centerx,rect.y+210),rect.w-24,24,farbe,True)
        titel=FEST_GESCHICHTEN[i][min(stand,2)][0]
        _fit(d,b,_lokal(a,titel),(rect.centerx,rect.y+244),rect.w-24,18,WEISS,True)
        _fortschritt(a,pygame.Rect(rect.x+22,rect.y+267,rect.w-44,32),stand,farbe)
        _fit(d,b,_sprache(a,f"Etappen: {stand}/3",f"Stages: {stand}/3"),(rect.centerx,rect.y+318),rect.w-24,16,GRUEN if stand==3 else WEISS,True)
        kostueme=festival_kostueme(saison)
        belohnungen = _sprache(a,"Finale: exklusives Kostüm", "Finale: exclusive outfit") if len(kostueme)==1 else _sprache(a,"Finale: zwei exklusive Kostüme", "Finale: two exclusive outfits")
        _fit(d,b,belohnungen,(rect.centerx,rect.y+345),rect.w-20,15,GOLD,True)
        for n,(typ,name) in enumerate(kostueme):
            _fit(d,b,t(f"figur.{typ}")+" · "+_lokal(a,name),(rect.centerx,rect.y+367+18*n),rect.w-20,15,WEISS,True)
        d.taste(b,pygame.Rect(rect.x+13,rect.bottom-46,rect.width-26,33),_sprache(a,"Geschichte öffnen", "Open story"),a._hover(rect) or i==a.fest_fokus,groesse=18)
    d.taste(b,ZURUECK,t("menue.zurueck"),a._hover(ZURUECK),groesse=17)


def _detail(a):
    d,b,t = a.darstellung,a.zeichenflaeche,a.uebersetzung
    i=a.fest_fokus; saison=SAISONEN[i]; farbe=FEST_FARBEN[i]
    stufe=max(1,min(3,getattr(a,"fest_stufe",1)))
    daten=a.speicherung.daten; stand=festival_fortschritt(daten,saison)
    typ,name=festival_kostuem(saison)
    d.hintergrund(b,a.zeit,a.reduziert,SAISON_WELTEN[i],saison)
    b.blit(_hintergrundschatten(*b.get_size()),(0,0))
    a._zeichne_kopfzeile(t("saison."+saison),_sprache(a, f"Festgeschichte · {stand}/3 Etappen abgeschlossen",f"Festival story · {stand}/3 stages completed"))
    _rahmen(b,pygame.Rect(45,126,550,473),farbe,True)
    ar=pygame.Rect(60,140,520,160)
    d.ausschnitt(b,"festival_"+saison+".jpg",ar);_teilchen(a,ar,i,23)
    titel,auftakt,nachklang = FEST_GESCHICHTEN[i][stufe-1]
    _fit(d,b,_lokal(a,titel),(65,310),505,23,farbe)
    portrait=pygame.Rect(65,350,112,112)
    # Standardkleidung wie in der Hauptgeschichte; Stimmung variiert nach
    # Gefährtem und dem Verlauf der Etappe, nicht nach angelegtem Kostüm.
    ausdruecke=(("besorgt","entschlossen","sanft"),("erstaunt","besorgt","entschlossen"),
               ("besorgt","sanft","entschlossen"),("entschlossen","besorgt","entschlossen"))
    ausdruck=("sanft" if stufe<=stand else ausdruecke[i][stufe-1])
    if not d.ausschnitt(b,f"story_ausdruck_{typ}_{ausdruck}.jpg",portrait):
        d.portraet(b,portrait,typ,a.zeit,reduziert=a.reduziert,standardkleidung=True)
    pygame.draw.rect(b,farbe,portrait,2)
    _fit(d,b,t(f"figur.{typ}"),(121,475),116,17,farbe,True)
    status=_sprache(a,"Nach dem Sieg","After victory") if stufe<=stand else _sprache(a,"Vor der Etappe","Before the stage") if stufe<=stand+1 else _sprache(a,"Geschichte noch gesperrt","Story still locked")
    d.text(b,status,(190,343),15,GOLD)
    szenentext=_lokal(a,nachklang if stufe<=stand else auftakt) if stufe<=stand+1 else _sprache(a,"Schließe zuerst die vorige Etappe ab.","Complete the previous stage first.")
    d.text_umgebrochen(b,szenentext,(190,365),376,17,WEISS)
    pygame.draw.line(b,farbe,(65,503),(570,503),1)
    kostueme=festival_kostueme(saison)
    if len(kostueme)==1:
        belohnung=_sprache(a,"Kostüm freigeschaltet!", "Outfit unlocked!") if stand==3 else _sprache(a,"Finale: exklusives Kostüm", "Finale: exclusive outfit")
        _fit(d,b,belohnung+" · "+_lokal(a,name),(65,511),505,18,GRUEN if stand==3 else GOLD)
        d.taste(b,FEST_GARDEROBE,_sprache(a,"Kostüm ansehen / anlegen (K)","Preview / equip outfit (K)"),a._hover(FEST_GARDEROBE),groesse=17)
    else:
        belohnung = _sprache(a,"Zwei Kostüme freigeschaltet!", "Two outfits unlocked!") if stand==3 else _sprache(a,"Finale: zwei exklusive Kostüme", "Finale: two exclusive outfits")
        _fit(d,b,belohnung,(65,511),505,18,GRUEN if stand==3 else GOLD)
        for (figur, namen),r,taste in zip(kostueme,(FEST_GARDEROBE_ERSTE,FEST_GARDEROBE_ZWEITE),("K","L")):
            d.taste(b,r,"",a._hover(r),groesse=17)
            _fit(d,b,t(f"figur.{figur}")+f" ({taste})",(r.centerx,r.y+15),r.w-10,17,WEISS,True)
            _fit(d,b,_lokal(a,namen),(r.centerx,r.y+34),r.w-10,14,GOLD,True)
    _fit(d,b,_sprache(a,"Wähle deine Etappe", "Choose your stage"),(625,119),609,23,farbe)
    for n,r in enumerate(FEST_STUFEN_TASTEN,1):
        fertig=n<=stand; frei=n<=stand+1
        rand=GRUEN if fertig else farbe if frei else (111,132,161)
        fokus=n==stufe
        _rahmen(b,r,GOLD if fokus else rand,fokus or a._hover(r),not frei)
        titel=FEST_GESCHICHTEN[i][n-1][0]
        _fit(d,b,f"{n} · "+_lokal(a,titel),(r.x+19,r.y+12),r.w-196,21,WEISS)
        zustand=_sprache(a,"Abgeschlossen", "Complete") if fertig else _sprache(a,"Bereit", "Ready") if frei else _sprache(a,"Gesperrt", "Locked")
        _fit(d,b,zustand,(r.right-82,r.y+26),151,16,rand,True)
        level=zusatzlevel("festival",saison=i,stufe=n)
        ziele=_sprache(a,f"{level.punkteziel} Punkte · {level.hindernisziel} Siegel · {level.zuege} Züge",f"{level.punkteziel} points · {level.hindernisziel} seals · {level.zuege} moves")
        _fit(d,b,ziele,(r.x+19,r.y+47),r.w-35,17,WEISS)
        sammel=level.sammelziele.get(typ,0)
        if sammel:
            _fit(d,b,_sprache(a,f"{sammel} × {t(f'figur.{typ}')} sammeln",f"Collect {sammel} × {t(f'figur.{typ}')}"),(r.x+19,r.y+72),r.w-40,16,farbe)
        rekord=daten["zusatzrekorde"].get(festival_rekord_schluessel(saison,n),0)
        praemie=_sprache(a,"Prämie erhalten", "Reward claimed") if fertig else _sprache(a,f"+{FESTIVAL_PRAEMIEN[n-1]} Münzen beim ersten Sieg",f"+{FESTIVAL_PRAEMIEN[n-1]} coins on first win")
        _fit(d,b,praemie+"   ·   "+t("modus.rekord",punkte=rekord),(r.x+19,r.bottom-29),r.w-36,15,GOLD)
    spielbar=festival_freigeschaltet(daten,saison,stufe)
    text=_sprache(a,"Etappe wiederholen", "Replay stage") if stufe<=stand else _sprache(a,"Etappe starten", "Play stage") if spielbar else _sprache(a,"Vorige Etappe zuerst abschließen", "Complete previous stage first")
    d.taste(b,FEST_SPIELEN,text,a._hover(FEST_SPIELEN) or spielbar,not spielbar,groesse=23)
    d.taste(b,ZURUECK,t("menue.zurueck"),a._hover(ZURUECK),groesse=17)


def zeichne_festival(a):
    if a.screen == "festival_detail":
        _detail(a)
    else:
        _hub(a)
    a._sprache_taste()
