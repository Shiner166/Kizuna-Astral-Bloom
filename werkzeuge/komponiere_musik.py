"""Erzeugt den eigenen Musikloop »Azure Reverie« (nur beim Entwickeln nötig).

Benötigt NumPy und FFmpeg; das fertige OGG ist im Spiel enthalten.
Keine Samples fremder Musik, alle Töne sind synthetisch komponiert.
"""
import math
from pathlib import Path
import tempfile
import wave
import subprocess
import numpy as np

RATE=32000
BPM=72
TAKT=240/BPM
TAKTE=48
ANZAHL=round(RATE*TAKT*TAKTE)
mix=np.zeros((ANZAHL,2),dtype=np.float32)
rng=np.random.default_rng(108)

def ton(start,note,dauer,staerke,pan,art):
    n=int(dauer*RATE)
    t=np.arange(n,dtype=np.float32)/RATE
    f=440*2**((note-69)/12)
    ph=2*np.pi*f*t
    if art=="pad":
        signal=(np.sin(ph)+.25*np.sin(ph*2+.3)+.12*np.sin(ph*1.003))/1.37
        env=np.minimum(1,t/.65)*np.minimum(1,(dauer-t)/.8)
    elif art=="piano":
        signal=(np.sin(ph)+.32*np.sin(ph*2.002)*np.exp(-t*1.5)+.12*np.sin(ph*3.007)*np.exp(-t*4)+.07*np.sin(ph*4.02)*np.exp(-t*6))
        env=np.minimum(1,t/.018)*np.exp(-t*2.1)*np.minimum(1,(dauer-t)/.20)
    else:
        signal=np.sin(ph)+.18*np.sin(ph*2.003)*np.exp(-t*3)
        env=np.minimum(1,t/.045)*np.exp(-t*1.55)*np.minimum(1,(dauer-t)/.20)
    sig=signal*env*staerke
    left,right=math.cos((pan+1)*math.pi/4),math.sin((pan+1)*math.pi/4)
    pos=int(start*RATE)%ANZAHL
    end=min(n,ANZAHL-pos)
    mix[pos:pos+end,0]+=sig[:end]*left
    mix[pos:pos+end,1]+=sig[:end]*right
    if end<n:
        mix[:n-end,0]+=sig[end:]*left
        mix[:n-end,1]+=sig[end:]*right

# Sanfte, eigenständige Harmonie in D-Dur: maj7, add9 und moll7.
harmonien=[
 (50,[62,66,69,73]), (47,[59,62,66,69]), (43,[59,62,66,69]), (45,[57,61,64,69]),
 (54,[61,64,69,73]), (47,[62,66,69,73]), (43,[59,62,66,71]), (45,[61,64,69,71]),
 (50,[62,66,69,76]), (42,[57,61,66,69]), (43,[59,62,67,71]), (45,[57,62,64,69]),
 (47,[59,62,66,73]), (43,[62,66,67,71]), (52,[59,64,67,71]), (45,[57,61,64,69]),
]
melodie=[
 [78,None,76,74],[73,None,74,None],[71,74,None,76],[73,None,69,None],
 [76,None,73,71],[74,None,78,None],[76,74,None,71],[73,None,None,None],
 [81,None,78,76],[73,None,76,None],[74,71,None,74],[76,None,73,None],
 [78,76,None,74],[71,None,74,None],[76,None,79,78],[73,None,None,None],
]
for takt in range(TAKTE):
    start=takt*TAKT
    grund,akkord=harmonien[takt%16]
    for i,n in enumerate([grund-12,*akkord[:3]]):
        ton(start-.18,n,TAKT+.8,.016 if i else .021,(-.35,.2,-.12,.42)[i],"pad")
    # Ruhiger Wechselbass, zarte Klavier-Arpeggien ohne Schlagzeug.
    ton(start,grund,2.4,.043,-.27,"piano")
    ton(start+TAKT*.5,grund+12,1.8,.025,-.18,"piano")
    muster=(0,2,1,3,2,1,3,2) if takt//16!=1 else (0,1,3,2,1,2,3,1)
    for i, index in enumerate(muster):
        ton(start+i*TAKT/8,akkord[index]+12,1.7,.025*(.75+.25*rng.random()),.23 if i%2 else -.15,"piano")
    # Zweite Phrase zurückhaltender, dritte Phrase heller.
    for i,n in enumerate(melodie[takt%16]):
        if n is not None and not (takt//16==1 and i==3):
            ton(start+i*TAKT/4+.035,n,2.5,.047 if takt//16!=1 else .034,.08,"piano")
            if takt//16==2 and i%2==0:
                ton(start+i*TAKT/4+.24,n+12,1.9,.011,.44,"glocke")
# Kreislauffähiger, kurzer Stereo-Hall; kein harter Schnitt am Loop.
for versatz,staerke in ((.17,.17),(.31,.10),(.53,.055),(.79,.025)):
    mix += np.roll(mix[:,::-1],int(versatz*RATE),axis=0)*staerke
mix *= .70/max(.001,float(np.max(np.abs(mix))))
ziel=Path(__file__).resolve().parents[1]/"medien/musik/azure_reverie.ogg"
with tempfile.TemporaryDirectory() as temp:
    wav=Path(temp)/"musik.wav"
    with wave.open(str(wav),"wb") as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(RATE);w.writeframes((mix*32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(wav),"-c:a","libvorbis","-q:a","4","-metadata","title=Azure Reverie","-metadata","artist=Kizuna Original Soundtrack",str(ziel)],check=True)
print(ziel)
