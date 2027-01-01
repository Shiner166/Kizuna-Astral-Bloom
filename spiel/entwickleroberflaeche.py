"""Verstecktes lokales Testwerkzeug; keinerlei Netzwerk- oder Systemrechte.

Das Passwort ist nur eine kurze Eingabesicherung. Jeder dauerhafte Eingriff
benötigt zusätzlich eine Bestätigung und markiert ausschließlich das aktive
Profil als Entwicklerprofil. Im normalen Spiel existiert kein Menüeintrag.
"""
import hmac
import pygame
from spiel.darstellung import BREITE, HOEHE, CYAN, GOLD, WEISS
from spiel.heldenoberflaeche import _fit, _rahmen, _funkeln, _icon
from spiel.ausbau import MAX_STUFE, RESSOURCEN, GEBAEUDE
from spiel.bindungen import kostuem_varianten
from spiel.narrativ import entwickler_story_frei

ZURUECK = pygame.Rect(985, 632, 235, 52)
LOGIN_FELD = pygame.Rect(418, 330, 444, 58)
LOGIN_OK = pygame.Rect(632, 418, 230, 52)
LOGIN_ZURUECK = pygame.Rect(418, 418, 202, 52)
BESTAETIGEN = pygame.Rect(644, 495, 252, 50)
ABBRECHEN = pygame.Rect(384, 495, 243, 50)
KARTEN = tuple(pygame.Rect(70+(i % 2)*575, 190+(i//2)*177, 560, 158) for i in range(4))
AKTIONEN = ("designs", "material", "ausbau", "level")
MOND = (188, 219, 240)
WARNUNG = (255, 195, 141)
ERFOLG = (129, 238, 191)


class EntwicklerOberflaeche:
    """Eigene Passwort- und Aktionsansicht ohne globale Eingabeveränderung."""
    def __init__(self, app):
        self.app = app
        self.passwort = ""
        self.freigabe = False
        self.fehler = False
        self.fokus = 0
        self.auswahl = None
        self.status = ""

    def lok(self, deutsch, englisch):
        return deutsch if self.app.sprache.sprache == "de" else englisch

    def oeffnen(self):
        # Aufruf nur aus dem Hauptmenü: keine laufende Partie beeinflussen.
        if self.app.screen != "menue" or not self.app.speicherung.daten.get("spielername"):
            return False
        self.passwort = ""
        self.freigabe = self.fehler = False
        self.fokus = 0
        self.auswahl = None
        self.status = ""
        self.app.screen = "entwickler"
        pygame.key.start_text_input()
        return True

    def _schliessen(self):
        self.passwort = self.status = ""
        self.freigabe = self.fehler = False
        self.auswahl = None
        pygame.key.stop_text_input()
        self.app.screen = "menue"

    def text(self, inhalt):
        if not self.freigabe:
            self.passwort = (self.passwort + "".join(c for c in inhalt if c.isprintable()))[:32]
            self.fehler = False

    def _anmelden(self):
        # Vergleich der Bytes deckt auch Eingaben außerhalb von ASCII ab.
        self.freigabe = hmac.compare_digest(self.passwort.encode("utf-8"), b"hallo")
        self.passwort = ""  # niemals persistent speichern oder protokollieren
        self.fehler = not self.freigabe
        if self.freigabe:
            pygame.key.stop_text_input()

    def _auswaehlen(self, index):
        self.fokus = index
        self.auswahl = index

    def _anwenden(self):
        if self.auswahl is None or not self.freigabe:
            return
        try:
            if self.app.speicherung.entwickler_aktion(AKTIONEN[self.auswahl]):
                self.status = "ok"
                # Sofort auch die Avatar-/Menü-Porträts aus aktuellem Profil
                # neu bestimmen, ohne Standard- oder Storybilder zu ändern.
                self.app.darstellung.kostueme_aus_spielstand(self.app.speicherung.daten)
            else:
                self.status = "fehler"
        except (OSError, ValueError):
            self.status = "fehler"
        self.auswahl = None

    def taste(self, taste):
        if not self.freigabe:
            if taste in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._anmelden()
            elif taste == pygame.K_BACKSPACE:
                self.passwort = self.passwort[:-1]
                self.fehler = False
            elif taste == pygame.K_ESCAPE:
                self._schliessen()
            return
        if self.auswahl is not None:
            if taste in (pygame.K_ESCAPE, pygame.K_n):
                self.auswahl = None
            elif taste in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_y):
                self._anwenden()
            return
        if taste == pygame.K_ESCAPE:
            self._schliessen()
        elif taste in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            self._auswaehlen(self.fokus)
        elif pygame.K_1 <= taste <= pygame.K_4:
            self._auswaehlen(taste-pygame.K_1)
        elif taste in (pygame.K_LEFT, pygame.K_RIGHT):
            self.fokus ^= 1
        elif taste in (pygame.K_UP, pygame.K_DOWN):
            self.fokus ^= 2

    def klick(self, maus):
        if not self.freigabe:
            if LOGIN_ZURUECK.collidepoint(maus):
                self._schliessen()
            elif LOGIN_OK.collidepoint(maus):
                self._anmelden()
            return
        if self.auswahl is not None:
            if BESTAETIGEN.collidepoint(maus):
                self._anwenden()
            elif ABBRECHEN.collidepoint(maus):
                self.auswahl = None
            return
        if ZURUECK.collidepoint(maus):
            self._schliessen()
            return
        for index, rect in enumerate(KARTEN):
            if rect.collidepoint(maus):
                self._auswaehlen(index)
                return

    def _taste_zeichnen(self, rect, text, aktiv=False, farbe=CYAN):
        a = self.app
        d,b = a.darstellung,a.zeichenflaeche
        _rahmen(b,rect,farbe,aktiv or a._hover(rect))
        _fit(d,b,text,rect.center,rect.w-20,21,WEISS,True)

    def _texte(self):
        d = self.app.speicherung.daten
        outfits = sum(len(kostuem_varianten(typ)) for typ in range(7))
        stadt = d["stadt"]
        max_gebaeude = sum(v>=MAX_STUFE for v in stadt["gebaeude"].values())
        return (
            (self.lok("Alle Designs freischalten", "Unlock all outfits"),
             self.lok(f"Alle {outfits} Kostüme für die sieben Gefährten.",f"All {outfits} outfits for the seven companions."),
             self.lok("Aktiv", "Active") if d["entwickler_designs"] else self.lok("Ohne Story-Fortschritt", "No story progress added")),
            (self.lok("Baumaterial auffüllen", "Refill building materials"),
             self.lok("Füllt Holz, Kristalle und Essenz bis zum Bedarf aller restlichen Stufen auf.",
                      "Tops up wood, crystals and essence to cover every remaining upgrade."),
             self.lok("Wiederholbar ohne Material-Dopplung", "Repeatable without duplicating material")),
            (self.lok("Alle Gebäude maximieren", "Maximize all buildings"),
             self.lok("Ergänzt fehlendes Material; baut anschließend alle Häuser regelkonform aus.",
                      "Refills missing materials, then upgrades every building using normal rules."),
             self.lok(f"{max_gebaeude}/{len(GEBAEUDE)} auf Maximalstufe", f"{max_gebaeude}/{len(GEBAEUDE)} at maximum")),
            (self.lok("Alle 20 Level & Story freischalten", "Unlock all 20 levels & story"),
             self.lok("Öffnet alle Level und Story-Szenen, ohne Siege, Sterne oder Belohnungen.",
                      "Opens all levels and story scenes without wins, stars or rewards."),
             self.lok(f"{min(20,d['freigeschaltet'])}/20 Level · Story-Test aktiv",
                      f"{min(20,d['freigeschaltet'])}/20 levels · Story access active") if entwickler_story_frei(d) else
             self.lok(f"{min(20,d['freigeschaltet'])}/20 Level · Story-Test inaktiv",
                      f"{min(20,d['freigeschaltet'])}/20 levels · Story access inactive")),
        )

    def zeichnen(self):
        a=self.app;d,b=a.darstellung,a.zeichenflaeche
        d.hintergrund(b,a.zeit,a.reduziert,thema="kosmos")
        schatten=pygame.Surface((BREITE,HOEHE),pygame.SRCALPHA)
        schatten.fill((4,13,31,190));b.blit(schatten,(0,0))
        if not self.freigabe:
            self._login_zeichnen()
            return
        _fit(d,b,self.lok("Astrales Entwicklungsarchiv","Astral developer archive"),
             (70,43),950,37,GOLD)
        _fit(d,b,self.lok("Lokales Testprofil","Local testing profile") + " · " +
             a.speicherung.daten["spielername"],(72,92),1120,21,MOND)
        warn=self.lok("Jede bestätigte Aktion entfernt dieses Profil dauerhaft aus den regulären Bestenlisten.",
                      "Any confirmed action permanently removes this profile from the regular leaderboards.")
        _fit(d,b,warn,(72,132),1135,20,WARNUNG)
        d.text(b,self.lok("1–4 · Auswahl  |  Pfeiltasten  |  Enter zum Bestätigen", "1–4 · Select  |  Arrow keys  |  Enter to confirm"),(72,161),15,MOND)
        for i,(rect,(titel,hinweis,fuss)) in enumerate(zip(KARTEN,self._texte())):
            rand=(GOLD,CYAN,(150,225,199),(181,170,250))[i]
            _rahmen(b,rect,rand,self.fokus==i or a._hover(rect))
            _funkeln(b,(rect.x+35,rect.y+32),13,rand)
            _fit(d,b,f"{i+1} · {titel}",(rect.x+57,rect.y+17),rect.w-73,24,WEISS)
            d.text_umgebrochen(b,hinweis,(rect.x+22,rect.y+62),rect.w-44,19,MOND)
            _fit(d,b,fuss,(rect.x+22,rect.bottom-31),rect.w-44,17,rand)
        status=a.speicherung.daten["stadt"]["ressourcen"]
        res=self.lok("Holz", "Wood")+f" {status['holz']}    "+self.lok("Kristall","Crystal")+f" {status['kristall']}    "+self.lok("Essenz","Essence")+f" {status['essenz']}"
        _fit(d,b,res,(72,546),1100,20,WEISS)
        if self.status:
            _fit(d,b,self.lok("Änderung gespeichert.","Change saved.") if self.status=="ok" else
                 self.lok("Nicht gespeichert. Profil unverändert.","Not saved. Profile unchanged."),
                 (72,590),880,21,ERFOLG if self.status=="ok" else WARNUNG)
        self._taste_zeichnen(ZURUECK,self.lok("Zurück · Esc","Back · Esc"))
        if self.auswahl is not None:
            self._bestaetigung_zeichnen()

    def _login_zeichnen(self):
        a=self.app;d,b=a.darstellung,a.zeichenflaeche
        r=pygame.Rect(360,168,560,365)
        _rahmen(b,r,GOLD,True)
        _funkeln(b,(640,198),19,GOLD)
        _fit(d,b,self.lok("Entwicklerzugang","Developer access"),(640,245),510,32,GOLD,True)
        _fit(d,b,self.lok("Passwort eingeben","Enter password"),(640,300),510,21,MOND,True)
        _rahmen(b,LOGIN_FELD,CYAN,True)
        # ASCII-Sternzeichen bleiben mit allen installierten Schriften lesbar.
        _fit(d,b,"*"*len(self.passwort) or "…",LOGIN_FELD.center,LOGIN_FELD.w-28,28,WEISS,True)
        if self.fehler:
            _fit(d,b,self.lok("Falsches Passwort. Erneut versuchen.","Incorrect password. Try again."),
                 (640,401),510,17,WARNUNG,True)
        self._taste_zeichnen(LOGIN_ZURUECK,self.lok("Abbrechen","Cancel"))
        self._taste_zeichnen(LOGIN_OK,self.lok("Öffnen","Open"),True,GOLD)
        _fit(d,b,self.lok("Nur lokale Testfunktion","Local test utility only"),(640,505),510,16,MOND,True)

    def _bestaetigung_zeichnen(self):
        d,b=self.app.darstellung,self.app.zeichenflaeche
        schatten=pygame.Surface((BREITE,HOEHE),pygame.SRCALPHA)
        schatten.fill((2,7,24,210));b.blit(schatten,(0,0))
        rect=pygame.Rect(347,205,586,373)
        _rahmen(b,rect,GOLD,True)
        titel=self._texte()[self.auswahl][0]
        _fit(d,b,titel,(640,251),538,26,GOLD,True)
        _fit(d,b,self.lok("Aktives Profil:", "Active profile:")+" "+self.app.speicherung.daten["spielername"],
             (640,296),538,20,WEISS,True)
        warn_y = 339
        if AKTIONEN[self.auswahl] == "level":
            _fit(d,b,self.lok("Alle Story-Szenen im Album; Kampagnenarchiv geöffnet.",
                              "All story scenes in the album; campaign archive unlocked."),
                 (640,327),538,18,MOND,True)
            warn_y = 351
        d.text_umgebrochen(b,self.lok("Diese Änderung ist dauerhaft. Das aktive Profil wird als Entwicklerprofil markiert und aus beiden regulären Bestenlisten ausgeschlossen. Andere Profile bleiben unverändert.",
                                     "This change is permanent. The active profile becomes a developer profile and is excluded from both regular leaderboards. Other profiles are unaffected."),
                          (375,warn_y),530,20,WARNUNG)
        self._taste_zeichnen(ABBRECHEN,self.lok("Abbrechen","Cancel"))
        self._taste_zeichnen(BESTAETIGEN,self.lok("Anwenden","Apply"),True,GOLD)
