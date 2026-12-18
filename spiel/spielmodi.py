"""Zusätzliche lokale Modi, sichere Levelatelier-Konfiguration und Kizuna-Teams."""
from dataclasses import replace
from spiel.level import Level

WELTEN=("kirschblueten","wald","unterwasser","himmel","kosmos")
SAISONEN=("sakura","sommer","herbst","winter")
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

def zusatzlevel(modus,welt=0,atelier=None,saison=0):
    """Zusatzlevel sind von der Kampagnenfreischaltung vollständig getrennt."""
    if modus=="endlos":
        return Level(0,"modus.endlos",99,1000,{},0,[],(1000,3000,6000),WELTEN[welt],False,"endlos")
    if modus=="festival":
        k=[{"zeile":z,"spalte":s,"schichten":1+(i%3==0)} for i,(z,s) in enumerate(SAISON_KRISTALLE[saison])]
        ziel=900+saison*250
        return Level(0,"saison."+SAISONEN[saison],32-saison*2,ziel,{},len(k),k,(ziel,ziel+300,ziel+650),SAISON_WELTEN[saison],False,"festival",SAISONEN[saison])
    if modus=="atelier":
        d=pruefe_atelier(atelier);ziel=d["ziel"]
        k=[{"zeile":z,"spalte":s,"schichten":n} for z,s,n in d["kristalle"]]
        return Level(0,"modus.atelier",d["zuege"],ziel,{},len(k),k,(ziel,ziel+250,ziel+650),WELTEN[d["welt"]],False,"atelier")
    raise ValueError("Unbekannter Zusatzmodus")

def rekord_schluessel(level):
    if level.modus=="festival":return "festival."+level.saison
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
