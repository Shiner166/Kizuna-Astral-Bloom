"""Eigenkomposition: »Eclipse of the Guardians« – rhythmischer, nahtloser Boss-Loop."""
import math
from pathlib import Path
import tempfile
import wave
import subprocess
import numpy as np
from komponiere_weltenmusik import RATE, instrument

BPM=112
BEAT=60/BPM
TAKTE=40
ANZAHL=round(RATE*BEAT*4*TAKTE)
mix=np.zeros((ANZAHL,2),np.float32)
rng=np.random.default_rng(907)

def mischen(start,signal,staerke,pan=0):
    p=round(start*RATE)%ANZAHL
    signal=signal*staerke
    l,r=math.cos((pan+1)*math.pi/4),math.sin((pan+1)*math.pi/4)
    n=min(len(signal),ANZAHL-p)
    for k,faktor in enumerate((l,r)):
        mix[p:p+n,k]+=signal[:n]*faktor
        if n<len(signal):mix[:len(signal)-n,k]+=signal[n:]*faktor

def note(start,n,d,v,pan,art):
    mischen(start,instrument(art,n,d,rng),v,pan)

def trommel(start,staerke,tief=True):
    t=np.arange(round(RATE*.48),dtype=np.float32)/RATE
    if tief:
        phase=math.tau*(46*t+32*(1-np.exp(-19*t))/19)
        ton=np.sin(phase)*np.exp(-t*9)+.25*np.sin(phase*1.72)*np.exp(-t*14)
    else:
        ton=(.38*np.sin(math.tau*128*t)+rng.normal(0,.35,len(t)))*np.exp(-t*23)
    ton*=np.minimum(1,t/.009)*np.minimum(1,(.48-t)/.03)
    mischen(start,ton,staerke)

# Originales D-Moll-Motiv: bedrohliche Spannung, melodische Antwort, dramatische Rückkehr.
akkorde=[(38,[50,53,57,62]),(34,[46,53,58,62]),(41,[53,57,60,65]),(36,[48,52,55,60]),
         (38,[50,53,57,64]),(31,[43,50,55,58]),(34,[46,53,58,62]),(33,[45,49,52,55])]
melodie=[(74,77,76,69),(70,74,77,76),(72,76,79,77),(76,74,73,69),
         (74,81,79,77),(79,74,70,72),(77,74,70,69),(73,76,69,None)]
for i in range(TAKTE):
    p=i*4*BEAT;root,ch=akkorde[i%8]
    block=i//8
    for j,n in enumerate(ch):
        note(p-.10,n,4*BEAT+.35,.026,(-.65,-.25,.25,.65)[j],"strings")
    for j in range(8):
        n=(root,root+12,ch[2],root+12,root,ch[1],ch[2],root+12)[j]
        note(p+j*BEAT/2,n,BEAT*.9,.052 if j%2==0 else .035,(-.18,.18)[j%2],"piano" if block==2 else "nylon")
    for j in (0,2):
        trommel(p+j*BEAT,.115 if block!=2 else .075)
        note(p+j*BEAT,root,BEAT*1.85,.055,-.05,"cello")
    for j in (1,3):trommel(p+j*BEAT,.037,False)
    for j,n in enumerate(melodie[i%8]):
        if n is not None:
            note(p+j*BEAT,n-12 if block==2 else n,BEAT*1.35,.055,.12,"stringsolo" if block!=2 else "flute")
            if block in (1,3) and j in (0,2):note(p+j*BEAT,n-12,BEAT*1.6,.026,-.35,"cello")
    if i%4==3:
        for j in (0,1,2):trommel(p+(3+j/3)*BEAT,.06)
trocken=mix.copy()
for delay,vol in ((.13,.14),(.23,.095),(.36,.055),(.57,.03),(.83,.015)):
    mix+=np.roll(trocken[:,::-1],round(delay*RATE),axis=0)*vol
mix*=min(.112/max(.001,float(np.sqrt(np.mean(mix**2)))),.80/max(.001,float(np.max(np.abs(mix)))))
ziel=Path(__file__).resolve().parents[1]/"medien/musik/eclipse_of_the_guardians.ogg"
with tempfile.TemporaryDirectory() as tmp:
    wav=Path(tmp)/"loop.wav"
    with wave.open(str(wav),"wb") as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(RATE);w.writeframes((mix*32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(wav),"-c:a","libvorbis","-q:a","4","-metadata","title=Eclipse of the Guardians","-metadata","artist=Kizuna Original Soundtrack",str(ziel)],check=True)
print(ziel)
