"""Dauerhafte Stadt- und Charakterentwicklung; reine Regeln ohne Pygame."""
RESSOURCEN=("holz","kristall","essenz")
GEBAEUDE=("rathaus","heiligtum","schmiede","bibliothek","markt","akademie")
KOSTEN=((35,20,8),(45,25,10),(50,30,12),(45,35,12),(40,25,10),(50,35,15))
TALENTE=("bindung","sigill","meister")
MAX_STUFE=3
MAX_TALENT=2
XP_PRO_PUNKT=80
RESSOURCEN_LIMIT=1_000_000

def standard_stadt():
    return {"ressourcen":dict.fromkeys(RESSOURCEN,0),"gebaeude":dict.fromkeys(GEBAEUDE,0)}

def standard_talente():
    return {str(i):dict.fromkeys(TALENTE,0) for i in range(7)}

def _zahl(wert,maximum):
    return min(maximum,max(0,wert)) if type(wert) is int else 0

def validiere_stadt(wert):
    stadt=standard_stadt()
    if not isinstance(wert,dict):return stadt
    for bereich,keys,maximal in (("ressourcen",RESSOURCEN,RESSOURCEN_LIMIT),("gebaeude",GEBAEUDE,MAX_STUFE)):
        daten=wert.get(bereich)
        if isinstance(daten,dict):
            for key in keys:stadt[bereich][key]=_zahl(daten.get(key),maximal)
    # Gebäude können nie über ihrer Rathausstufe stehen.
    for key in GEBAEUDE[1:]:stadt["gebaeude"][key]=min(stadt["gebaeude"][key],stadt["gebaeude"]["rathaus"])
    return stadt

def validiere_talente(wert,xp):
    neu=standard_talente()
    if not isinstance(wert,dict):return neu
    for key in neu:
        daten=wert.get(key)
        if not isinstance(daten,dict):continue
        budget=xp.get(key,0)//XP_PRO_PUNKT
        for talent in TALENTE:
            rang=min(budget,_zahl(daten.get(talent),MAX_TALENT))
            if talent!="bindung" and not neu[key]["bindung"]:rang=0
            neu[key][talent]=rang;budget-=rang
    return neu

def stadt_kosten(gebaeude,stufe):
    """Kosten von Stufe 0->1 bzw. 1->2 oder 2->3; keine Echtzeitwartezeiten."""
    if gebaeude not in GEBAEUDE or not 0<=stufe<MAX_STUFE:return {}
    return {k:int(v*(1,2,4)[stufe]) for k,v in zip(RESSOURCEN,KOSTEN[GEBAEUDE.index(gebaeude)])}

def bau_status(stadt,gebaeude):
    if gebaeude not in GEBAEUDE:return "stadt.ungueltig"
    stufe=stadt["gebaeude"][gebaeude]
    if stufe>=MAX_STUFE:return "stadt.maximal"
    if gebaeude!="rathaus" and stadt["gebaeude"]["rathaus"]<=stufe:return "stadt.rathaus_noetig"
    if any(stadt["ressourcen"][k]<v for k,v in stadt_kosten(gebaeude,stufe).items()):return "stadt.zu_wenig"
    return "stadt.bauen" if stufe==0 else "stadt.ausbauen"

def stadt_bauen(stadt,gebaeude):
    if bau_status(stadt,gebaeude) not in ("stadt.bauen","stadt.ausbauen"):return False
    stufe=stadt["gebaeude"][gebaeude]
    for k,v in stadt_kosten(gebaeude,stufe).items():stadt["ressourcen"][k]-=v
    stadt["gebaeude"][gebaeude]+=1
    return True

def ressourcen_belohnung(nummer,sterne,wiederholt=False,bonus=0):
    """Alle Ressourcen werden erspielt; auch Wiederholungen zahlen kleine Beträge."""
    boss=nummer%4==0
    grund=(40+8*sterne+(15 if boss else 0),22+5*sterne+(10 if boss else 0),8+3*sterne+(7 if boss else 0))
    return {k:max(1,v*(45 if wiederholt else 100)*(100+bonus)//10000) for k,v in zip(RESSOURCEN,grund)}

def ressourcen_gutschreiben(stadt,belohnung):
    for k in RESSOURCEN:stadt["ressourcen"][k]=min(RESSOURCEN_LIMIT,stadt["ressourcen"][k]+max(0,belohnung.get(k,0)))

def talentpunkte(daten,typ):
    key=str(typ)
    return max(0,daten["figuren_xp"][key]//XP_PRO_PUNKT-sum(daten["talente"][key].values()))

def talent_status(daten,typ,talent):
    if type(typ) is not int or not 0<=typ<7 or talent not in TALENTE:return "talent.ungueltig"
    werte=daten["talente"][str(typ)]
    if werte[talent]>=MAX_TALENT:return "talent.maximal"
    if talent!="bindung" and not werte["bindung"]:return "talent.bindung_noetig"
    if not talentpunkte(daten,typ):return "talent.keine_punkte"
    return "talent.lernen"

def talent_lernen(daten,typ,talent):
    if talent_status(daten,typ,talent)!="talent.lernen":return False
    daten["talente"][str(typ)][talent]+=1
    return True

def kampagnenboni(daten):
    """Berechnet reproduzierbare Boni des Spielstands für die Kampagne."""
    g=daten["stadt"]["gebaeude"];typ=daten["avatar"];t=daten["talente"][str(typ)]
    b={"lp":8*g["heiligtum"],"schaden":g["schmiede"],"zuege":g["bibliothek"],
       "muenzen":10*g["markt"],"xp":15*g["akademie"],"ressourcen":10*g["rathaus"],
       "avatar":typ,"match":2*t["bindung"],"meister":t["meister"],"heilung":0}
    rang=t["sigill"]
    if typ==0:b["heilung"]=2*rang
    elif typ==1:b["lp"]+=5*rang
    elif typ==2:b["match"]+=3*rang
    elif typ==3:b["schaden"]+=rang
    elif typ==4:b["zuege"]+=rang
    elif typ==5:b["ressourcen"]+=5*rang
    elif typ==6:b["schaden"]+=2*rang
    return b
