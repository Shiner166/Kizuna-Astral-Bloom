"""Vier originale, leise Weltmusik-Loops. Nur für die Entwicklung: NumPy + FFmpeg.
Alle Instrumente werden mit eigenen mathematischen Klangmodellen synthetisiert.
Kein MIDI-Soundfont und kein fremdes Sample erforderlich.
"""
from pathlib import Path
import math
import argparse
import tempfile
import wave
import subprocess
import numpy as np

RATE=32000
TAKTE=48
TAU=math.tau
ZIEL=Path(__file__).resolve().parents[1]/"medien"/"musik"

STUECKE={
    "wald": dict(datei="verdant_whispers",titel="Verdant Whispers",bpm=78,seed=154,
        # E-Moll / G-Dur, sanft dorisch gefärbt.
        akkorde=[
            (40,[55,59,62,66]),(43,[55,59,62,66]),(48,[55,60,64,67]),(45,[57,60,64,67]),
            (40,[55,59,62,66]),(50,[57,62,66,69]),(48,[55,60,64,67]),(47,[54,59,62,66]),
            (43,[55,59,62,69]),(45,[57,60,64,67]),(48,[55,60,64,71]),(50,[57,62,66,69]),
            (40,[55,59,64,67]),(48,[55,60,64,67]),(45,[57,60,64,69]),(47,[54,59,62,66])],
        melodie=[[76,74,None,71],[74,None,79,None],[76,79,81,79],[76,None,72,None],
                 [74,76,None,71],[69,None,74,78],[76,None,72,74],[71,None,None,None],
                 [74,76,79,None],[81,79,None,76],[79,None,83,81],[78,None,76,74],
                 [76,79,None,83],[84,83,79,None],[76,72,69,71],[74,None,71,None]],
        lead="flute",arp="harp",bass="nylon",pad="strings",spark="celesta",raum=.18),
    "unterwasser": dict(datei="beneath_the_tides",titel="Beneath the Tides",bpm=64,seed=247,
        # D-Moll mit silbrigen None-Akkorden, fließende Pausen.
        akkorde=[
            (38,[53,57,60,64]),(46,[53,58,62,65]),(41,[53,57,60,67]),(48,[55,60,64,67]),
            (38,[53,57,62,64]),(43,[55,58,62,65]),(46,[53,58,62,69]),(45,[57,61,64,67]),
            (41,[53,57,60,64]),(48,[55,60,64,69]),(38,[53,57,60,65]),(46,[53,58,62,65]),
            (43,[55,58,62,69]),(41,[53,57,60,67]),(46,[53,58,62,65]),(45,[57,61,64,67])],
        melodie=[[74,None,77,None],[72,None,69,None],[72,74,None,76],[79,None,76,None],
                 [77,None,74,72],[70,None,74,None],[77,None,81,None],[76,None,73,None],
                 [72,74,76,None],[79,None,81,None],[84,None,81,77],[82,None,77,None],
                 [79,77,None,74],[72,None,76,None],[77,74,None,70],[73,None,69,None]],
        lead="vibes",arp="epiano",bass="deep",pad="ocean",spark="glass",raum=.38),
    "himmel": dict(datei="wings_of_daybreak",titel="Wings of Daybreak",bpm=82,seed=354,
        # A-Dur / Fis-Moll, weit und hoffnungsvoll.
        akkorde=[
            (45,[57,61,64,68]),(42,[54,57,61,64]),(38,[54,57,62,66]),(40,[56,59,64,68]),
            (45,[57,61,64,71]),(49,[56,61,64,68]),(38,[54,57,62,66]),(40,[56,59,64,69]),
            (42,[54,57,61,64]),(38,[54,57,62,69]),(45,[57,61,64,68]),(40,[56,59,64,71]),
            (38,[57,62,66,69]),(45,[57,61,64,71]),(42,[54,57,61,64]),(40,[56,59,64,68])],
        melodie=[[76,81,None,83],[81,None,80,76],[78,81,86,None],[83,None,80,None],
                 [81,83,85,81],[80,None,76,None],[78,None,81,83],[88,None,85,None],
                 [85,81,None,78],[81,86,None,85],[83,None,81,76],[80,None,83,None],
                 [86,85,81,None],[83,None,81,80],[78,81,None,85],[83,None,80,None]],
        lead="stringsolo",arp="piano",bass="cello",pad="strings",spark="harp",raum=.25),
    "kosmos": dict(datei="echoes_of_eternity",titel="Echoes of Eternity",bpm=68,seed=463,
        # C#-Moll mit entfernten, schwebenden Harmonien.
        akkorde=[
            (37,[52,56,59,63]),(45,[52,57,61,64]),(40,[52,56,59,66]),(47,[54,59,63,66]),
            (37,[52,56,61,64]),(42,[54,57,61,64]),(45,[52,57,61,68]),(44,[56,60,63,66]),
            (40,[52,56,59,64]),(47,[54,59,63,68]),(37,[52,56,59,64]),(45,[52,57,61,66]),
            (42,[54,57,61,68]),(40,[52,56,59,66]),(45,[52,57,61,64]),(44,[56,60,63,66])],
        melodie=[[76,None,80,None],[81,None,84,None],[83,80,None,76],[78,None,75,None],
                 [76,80,None,85],[81,None,78,None],[76,None,81,85],[84,None,80,None],
                 [83,None,88,None],[90,87,None,83],[85,None,80,76],[81,None,85,None],
                 [90,None,85,81],[88,None,83,None],[85,81,None,76],[80,None,75,None]],
        lead="glass",arp="celesta",bass="deep",pad="space",spark="flute",raum=.43),
}

def huelle(t,d,attack,release):
    return np.sin(np.minimum(1.,t/attack)*np.pi/2)**2*np.sin(np.minimum(1.,np.maximum(0,(d-t)/release))*np.pi/2)**2

def instrument(art,note,dauer,rng):
    n=max(1,int(dauer*RATE)); t=np.arange(n,dtype=np.float32)/RATE
    f=440*2**((note-69)/12); ph=TAU*f*t
    # Sehr dezente natürliche Modulationen und obertonabhängige Decays.
    if art in ("harp","nylon"):
        weich=.24 if art=="nylon" else .13
        s=np.sin(ph)+.27*np.sin(ph*2.002+.5)*np.exp(-1.9*t)+.18*np.sin(ph*3.007)*np.exp(-4.2*t)+weich*np.sin(ph*4.012+.2)*np.exp(-7*t)
        env=huelle(t,dauer,.012,.22)*np.exp(-t*(1.9 if art=="nylon" else 1.25))
    elif art in ("piano","epiano"):
        s=np.sin(ph+.24*np.sin(ph*2.005)*np.exp(-t*3))+.32*np.sin(ph*2.003)*np.exp(-t*2.3)+.14*np.sin(ph*3.009)*np.exp(-t*4.4)
        if art=="epiano": s=.80*s+.11*np.sin(ph*7.01)*np.exp(-t*9)
        env=huelle(t,dauer,.015,.25)*np.exp(-t*(1.6 if art=="piano" else .92))
    elif art in ("celesta","vibes","glass"):
        s=np.sin(ph)+.28*np.sin(ph*(4.01 if art=="glass" else 2.003))*np.exp(-3.3*t)+.13*np.sin(ph*3.995)*np.exp(-t*6.4)+.035*np.sin(ph*5.42)*np.exp(-t*8)
        if art=="vibes": s*=.86+.14*np.sin(TAU*4.3*t+.4)
        env=huelle(t,dauer,.018 if art!="glass" else .065,.32)*np.exp(-t*(1.22 if art=="celesta" else .57))
    elif art=="flute":
        v=.018*np.sin(TAU*5.2*t)
        p=ph+v+(.26*np.sin(TAU*4.8*t))*np.minimum(1,t/.35)
        s=np.sin(p)+.12*np.sin(p*2)+.052*np.sin(p*3)+.015*np.sin(p*4)
        # Breathy, low-amplitude original noise.
        noise=rng.normal(0,1,n).astype(np.float32)
        s+=.014*(noise-np.roll(noise,1))*np.exp(-t*.7)
        env=huelle(t,dauer,.13,.22)*(.93+.07*np.sin(TAU*.7*t+1))
    elif art in ("strings","stringsolo","cello"):
        vibr=.34 if art=="stringsolo" else .12
        p=ph+vibr*np.sin(TAU*(5.1 if art=="stringsolo" else 3.8)*t)
        s=np.sin(p)+.33*np.sin(p*2+.4)+.16*np.sin(p*3)+.07*np.sin(p*4)+.04*np.sin(p*5)
        s=.78*s+.22*np.sin(ph*1.003+.5)
        env=huelle(t,dauer,.32 if art=="stringsolo" else .58,.46)*(.94+.06*np.sin(TAU*.5*t))
    elif art in ("ocean","space"):
        s=(.63*np.sin(ph)+.18*np.sin(ph*1.002+.8)+.14*np.sin(ph*2+.4)+.05*np.sin(ph*.997+np.sin(t*.7)))
        s*=.76+.24*np.sin(TAU*.17*t+note*.42)
        env=huelle(t,dauer,.85,1.05)
    else:
        s=np.sin(ph)+.18*np.sin(ph*2)*np.exp(-t*1.2)
        env=huelle(t,dauer,.22,.46)*np.exp(-t*.20)
    return (s*env).astype(np.float32)

def komponiere(welt,c):
    rng=np.random.default_rng(c["seed"])
    beat=60/c["bpm"]; takt=4*beat; dauer=TAKTE*takt
    anzahl=round(dauer*RATE); mix=np.zeros((anzahl,2),np.float32)
    def note(start,n,d,v,pan,art):
        if not 24<=n<=100:return
        sig=instrument(art,n,d,rng)*v
        p=int(start*RATE)%anzahl
        links,rechts=math.cos((pan+1)*math.pi/4),math.sin((pan+1)*math.pi/4)
        end=min(len(sig),anzahl-p)
        mix[p:p+end,0]+=sig[:end]*links;mix[p:p+end,1]+=sig[:end]*rechts
        if end<len(sig):
            mix[:len(sig)-end,0]+=sig[end:]*links;mix[:len(sig)-end,1]+=sig[end:]*rechts
    for i in range(TAKTE):
        pos=i*takt; block=i//16; index=i%16
        bass,ch=c["akkorde"][index]
        # Leise, breit aufgefächerte Harmonie mit überlappenden Attack-/Release-Zeiten.
        for j,n in enumerate(ch[:3]):
            note(pos-.26,n,takt+1.15,.018 if welt=="himmel" else .023,(-.55,.18,.61)[j],c["pad"])
        note(pos,bass,3.8*beat,.075 if welt=="unterwasser" else .054,-.14,c["bass"])
        if welt in ("wald","himmel") and i%2==0:
            note(pos+2*beat,bass+12,1.65*beat,.030,.10,c["bass"])
        patterns={
            "wald":(0,2,1,3,2,1,0,2),
            "unterwasser":(0,2,None,3,1,None,2,None),
            "himmel":(0,1,2,3,1,2,3,2),
            "kosmos":(0,None,2,1,None,3,1,None),
        }
        muster=patterns[welt]
        if block==1 and welt in ("wald","himmel"):
            muster=(0,None,2,1,3,None,2,1)
        for j,k in enumerate(muster):
            if k is None:continue
            pp=pos+j*beat/2+(rng.random()-.5)*.021
            n=ch[k]+12
            note(pp,n,beat*(2.5 if welt in ("unterwasser","kosmos") else 1.9),.041*(.78+.22*rng.random()),(-.27,.30)[j%2],c["arp"])
        # Hauptmotiv: drei Phrasen, in der Mitte ausgedünnt, zum Ende ein zarter Gegenpart.
        for j,n in enumerate(c["melodie"][index]):
            if n is None or (block==1 and j==3 and i%3==0):continue
            if block==1 and index in (2,6,9,13) and j==0:n-=12
            länge=(1.74 if j==3 or c["melodie"][index][min(3,j+1)] is None else .86)*beat
            note(pos+j*beat+.025,n,länge+.2,.065 if block!=1 else .047,.03,c["lead"])
            if block==2 and j in (0,2) and (index+j)%3==0:
                note(pos+j*beat+.44*beat,n-12 if welt=="himmel" else n+12,1.9*beat,.019,.44,c["spark"])
        if i%4==3:
            note(pos+3.45*beat,ch[2]+24,2.1*beat,.013,-.40,c["spark"])
    # Gerenderter, zyklischer Stereo-Hall: alle Delay-Tails werden über den Looprand geführt.
    trocken=mix.copy()
    for delay,vol in ((.113,.16),(.179,.13),(.251,.085),(.373,.070),(.541,.052),(.743,.038),(.971,.021), (1.23,.013)):
        mix+=np.roll(trocken[:,::-1],round(delay*RATE),axis=0)*vol*(1+c["raum"])
    # Vergleichbare Lautstärke aller Welten mit sanfter Peaksättigung.
    rms=float(np.sqrt(np.mean(mix**2)))
    mix*=min(.112/max(rms,.001),.80/max(.001,float(np.max(np.abs(mix)))))
    ziel=ZIEL/(c["datei"]+".ogg")
    with tempfile.TemporaryDirectory() as tmp:
        wav=Path(tmp)/"loop.wav"
        with wave.open(str(wav),"wb") as w:
            w.setnchannels(2);w.setsampwidth(2);w.setframerate(RATE);w.writeframes((mix*32767).astype("<i2").tobytes())
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(wav),"-c:a","libvorbis","-q:a","5","-metadata","title="+c["titel"],"-metadata","artist=Kizuna Original Soundtrack","-metadata","album=Kizuna: Living World",str(ziel)],check=True)
    print(c["titel"],f"{dauer:.1f}s",f"{ziel.stat().st_size/1024:.0f} KB",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("welten",nargs="*",metavar="WELT");args=parser.parse_args()
    if any(welt not in STUECKE for welt in args.welten):
        parser.error("Verfügbare Welten: "+", ".join(STUECKE))
    ZIEL.mkdir(parents=True,exist_ok=True)
    for welt in args.welten or STUECKE:
        komponiere(welt,STUECKE[welt])
