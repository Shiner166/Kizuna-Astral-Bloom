"""Zusätzliche lokale Modi, sichere Levelatelier-Konfiguration und Kizuna-Teams."""
from spiel.level import Level

WELTEN=("kirschblueten","wald","unterwasser","himmel","kosmos")
SAISONEN=("sakura","sommer","herbst","winter")
# Permanente, optionale Episoden. Die IDs und die erste Stufe bleiben unverändert
# gegenüber älteren Spielständen; die folgenden Etappen sind neue Rekorde.
FESTIVAL_KOSTUEME = {
    "sakura": (2, ("Kirschblütenpoesie", "Blossom Poetry")),
    "sommer": (5, ("Sonnenküste", "Sunlit Coast")),
    "herbst": (3, ("Mondmaskerade", "Moonlit Masquerade")),
    "winter": (6, ("Winterglut", "Winter Ember")),
}
# Zusätzliche, gleichwertige Kostümbelohnungen. Die bisherigen Feierhelden,
# Level-Sammelziele und Prämien bleiben unverändert.
FESTIVAL_ZUSATZKOSTUEME = {
    "sommer": (0, ("Perlmuttgezeiten", "Pearl Tide")),
    "herbst": (1, ("Laternenzauber", "Lantern Enchantress")),
    "winter": (4, ("Nordlichtwacht", "Aurora Sentinel")),
}
FESTIVAL_PRAEMIEN = (75, 100, 125)
FESTIVAL_STUFEN = 3
SAISON_WELTEN=("kirschblueten","unterwasser","wald","himmel")
SAISON_KRISTALLE=(
    ((1,1),(1,6),(6,1),(6,6)),
    ((1,3),(3,1),(4,6),(6,4),(2,5),(5,2)),
    ((1,1),(1,6),(3,3),(4,4),(6,1),(6,6)),
    ((1,2),(1,5),(3,1),(3,6),(6,2),(6,5),(4,3),(4,4)),
)
# Nur diese Partner lösen beim Tausch zweier Astralfiguren eine zusätzliche Teamkraft aus.
TEAMS={(0,1):"flut", (2,5):"hain", (3,4):"nacht", (4,6):"feuer"}
HUETER_TYPEN=(2,5,0,1,3)
HUETER_KRAEFTE=("explosion","diagonal","linie_h","linie_v","aura")

def standard_atelier():
    return {"welt":0,"zuege":30,"ziel":1200,"kristalle":[]}

def pruefe_atelier(daten):
    """Erlaubt nur kontrollierte Werte und höchstens zwölf einzeln gesetzte Kristalle."""
    basis=standard_atelier()
    if not isinstance(daten,dict):
        return basis
    for name,minimal,maximal in (("welt",0,4),("zuege",12,60),("ziel",300,6000)):
        v=daten.get(name)
        if type(v) is int and minimal<=v<=maximal:basis[name]=v
    gefunden=set()
    if isinstance(daten.get("kristalle"),list):
        for p in daten["kristalle"][:12]:
            if isinstance(p,list) and len(p)==3 and all(type(v) is int for v in p):
                z,s,n=p
                if 0<=z<8 and 0<=s<8 and n in (1,2) and (z,s) not in gefunden:
                    basis["kristalle"].append([z,s,n]);gefunden.add((z,s))
    return basis

def festival_kostueme(saison):
    """Alle Finalkostüme eines Festes, das bisherige Kostüm stets zuerst."""
    standard = FESTIVAL_KOSTUEME[saison]
    zusatz = FESTIVAL_ZUSATZKOSTUEME.get(saison)
    return (standard, zusatz) if zusatz is not None else (standard,)


def festival_kostuem(saison, typ=None):
    """(Figurentyp, (Deutsch, Englisch)); ohne Typ das bisherige Hauptkostüm."""
    if typ is None:
        return FESTIVAL_KOSTUEME[saison]
    return next(e for e in festival_kostueme(saison) if e[0] == typ)


def festival_marker(saison, stufe):
    """Die Original-ID der ersten Stufe ist zugleich ihr alter Prämienmarker."""
    if saison not in SAISONEN or type(stufe) is not int or not 1 <= stufe <= FESTIVAL_STUFEN:
        raise ValueError("Unbekannte Festivaletappe")
    return saison if stufe == 1 else f"{saison}.{stufe}"


def festival_rekord_schluessel(saison, stufe):
    return "festival." + festival_marker(saison, stufe)


FESTIVAL_REKORDE = tuple(festival_rekord_schluessel(s, n) for s in SAISONEN for n in range(1, FESTIVAL_STUFEN + 1))


def festival_fortschritt(daten, saison):
    """Zusammenhängende abgeschlossene Etappen, einschließlich alter Festivals."""
    belohnt = daten.get("festival_belohnt", [])
    if not isinstance(belohnt, list):
        return 0
    for stufe in range(1, FESTIVAL_STUFEN + 1):
        if festival_marker(saison, stufe) not in belohnt:
            return stufe - 1
    return FESTIVAL_STUFEN


def festival_freigeschaltet(daten, saison, stufe):
    return saison in SAISONEN and type(stufe) is int and 1 <= stufe <= min(FESTIVAL_STUFEN, festival_fortschritt(daten, saison) + 1)


def zusatzlevel(modus,welt=0,atelier=None,saison=0,stufe=1):
    """Zusatzlevel sind von der Kampagnenfreischaltung vollständig getrennt."""
    if modus=="endlos":
        return Level(0,"modus.endlos",99,1000,{},0,[],(1000,3000,6000),WELTEN[welt],False,"endlos")
    if modus=="festival":
        if type(saison) is not int or not 0 <= saison < len(SAISONEN) or type(stufe) is not int or not 1 <= stufe <= FESTIVAL_STUFEN:
            raise ValueError("Unbekannte Festivaletappe")
        # Die frühere Einzelherausforderung wird Etappe 1. Die Folgeetappen
        # sind bewusst eigene Layouts, mit zusätzlichen Sammelzielen und mehr
        # Kristallen. Keine Zeitbegrenzung und keine gekauften Booster nötig.
        basis=SAISON_KRISTALLE[saison]
        if stufe == 1:
            positionen = basis
        elif stufe == 2:
            positionen = tuple(dict.fromkeys((*basis, (2,2), (5,5))))
        else:
            positionen = (*basis, *(pos for pos in ((2,2),(5,5),(2,5),(5,2),(0,3),(7,4)) if pos not in basis))[:len(basis)+4]
        k=[{"zeile":z,"spalte":s,"schichten":1+int(i%(3 if stufe < 3 else 2)==0)} for i,(z,s) in enumerate(positionen)]
        ziel=900+saison*250+(stufe-1)*300
        typ=FESTIVAL_KOSTUEME[SAISONEN[saison]][0]
        sammel = {} if stufe == 1 else {typ: 8 + (stufe-2)*4}
        zuege = 32-saison*2-min(stufe-1,1)*2
        # Die beiden dichten Winterfelder erhalten vier zusätzliche Züge.
        # Sie bleiben durch mehr Siegel und Sammelziele anspruchsvoller.
        if saison == 3 and stufe > 1:
            zuege += 4
        return Level(0,"saison."+SAISONEN[saison],zuege,ziel,sammel,len(k),k,(ziel,ziel+300,ziel+650),SAISON_WELTEN[saison],False,"festival",SAISONEN[saison],stufe)
    if modus=="atelier":
        d=pruefe_atelier(atelier);ziel=d["ziel"]
        k=[{"zeile":z,"spalte":s,"schichten":n} for z,s,n in d["kristalle"]]
        return Level(0,"modus.atelier",d["zuege"],ziel,{},len(k),k,(ziel,ziel+250,ziel+650),WELTEN[d["welt"]],False,"atelier")
    raise ValueError("Unbekannter Zusatzmodus")


def rekord_schluessel(level):
    if level.modus=="festival":return festival_rekord_schluessel(level.saison, level.festival_stufe or 1)
    if level.modus=="endlos":return "endlos"
    return "atelier"

def teamfelder(art,erste,zweite):
    """Vier erkennbar unterschiedliche Teamformen, inklusive beider Spezialfiguren."""
    a,b=erste;z,s=zweite
    if art=="flut":
        return {(r,c) for r in (a,z) for c in range(8)} | {(r,c) for c in (b,s) for r in range(8)}
    if art=="hain":
        return {(r,c) for r in range(8) for c in range(8) if max(abs(r-a),abs(c-b))<=2 or max(abs(r-z),abs(c-s))<=2}
    if art=="nacht":
        return {(r,c) for r in range(8) for c in range(8) if abs(r-a)==abs(c-b) or abs(r-z)==abs(c-s)}
    return {(r,c) for r in range(8) for c in range(8) if abs(r-a)+abs(c-b)<=3 or abs(r-z)+abs(c-s)<=3}
