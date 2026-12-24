#!/usr/bin/env python3
"""Drop-Musik fürs Format „Manni dreht auf“: drop.py <projekt> [lieddatei drop_sekunde]
Ohne Lied: nur eigen_drop.mp3 (32 Schläge, 2x) und eigen_vor.mp3 (60 s Aufbau, Ende = Drop), 126 BPM, komplett synthetisch.
Mit Lied: zusätzlich lied_drop.mp3 und lied_vor.mp3. Der Drop wird ab drop_sekunde auf den ersten Kick genau gesucht. lied_* ist per .gitignore gesperrt.
Das Lied muss 126 BPM haben und nach dem Drop mindestens 32 Schläge laufen, sonst P bzw. 32 anpassen."""
import numpy as np, subprocess, sys
from pathlib import Path
SR=44100; P=60/126; T=Path(sys.argv[1])/'assets/ton'
def ld(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(f),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
def sv(x,f): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','256k',str(f)],input=np.asarray(x,np.float32).tobytes(),check=True)
if len(sys.argv)>3:
    y=ld(sys.argv[2]); a=int((float(sys.argv[3])-.15)*SR); w=np.abs(y[a:a+int(.4*SR)]); e=np.convolve(w,np.ones(88)/88,'same'); on=a+int(np.flatnonzero(e>e.max()*.45)[0]); print('Drop bei',on/SR)
    n=int(round(32*P*SR)); f=int(.012*SR); pre=int(.004*SR); L=y[on-pre:on-pre+n+f].copy(); u=np.linspace(0,1,f); 
    z=L[:n].copy(); z[-f:]=L[n-f:n]*(1-u)+y[on-pre-f:on-pre]*u*0+L[n-f:n]*u*(1-u); sv(np.tile(z,2),T/'lied_drop.mp3')
    v0=on-int(60*SR); sv(y[v0:on],T/'lied_vor.mp3'); print('vor-Länge',(on-v0)/SR)
# --- eigener Ersatz: 126 BPM, komplett synthetisch
rng=np.random.default_rng(7); N=int(32*P*SR); d=np.zeros(N+SR)
def add(b,x,t,g=1): i=int(t*SR); x=x[:max(0,len(b)-i)]; b[i:i+len(x)]+=x*g
t=np.arange(int(.42*SR))/SR; kick=np.sin(2*np.pi*(48*t+ (150-48)/38*(1-np.exp(-38*t))))*np.exp(-6.5*t); kick[:200]+=rng.normal(0,.25,200)*np.linspace(1,0,200)
t2=np.arange(int(.2*SR))/SR; hp=lambda x:np.diff(x,prepend=0); clap=hp(rng.normal(0,1,len(t2)))*np.exp(-24*t2)*.5; hat=hp(hp(rng.normal(0,1,int(.05*SR))))*np.exp(-90*np.arange(int(.05*SR))/SR)*.2
def bass(fq,l): q=np.arange(int(l*SR))/SR; x=np.tanh(2.6*(np.sin(2*np.pi*fq*q)+.45*np.sin(4*np.pi*fq*q+.6*np.sin(2*np.pi*3*q))+.2*np.sin(6*np.pi*fq*q))); return x*np.minimum(1,q/.004)*np.minimum(1,(l-q)/.02)
def stab(fs,l): q=np.arange(int(l*SR))/SR; return sum(np.sign(np.sin(2*np.pi*f0*q))*.16+np.sin(2*np.pi*f0*q)*.3 for f0 in fs)*np.exp(-9*q)
muster=[(.5,41.2,.42),(1.25,41.2,.2),(1.5,49,.42),(2.5,41.2,.42),(3.25,36.7,.2),(3.5,55,.42)]
for b in range(32): add(d,kick,b*P,1.0); add(d,hat,(b+.5)*P,1.1); add(d,hat,(b+.75)*P,.5); (b%2) and add(d,clap,b*P,.55)
for bar in range(8):
    k=[1,1,1.189,.89][bar//2%4] if False else [1,1,1.335,1.189][bar%4]
    for o,fq,l in muster: add(d,bass(fq*k,l*P),(bar*4+o)*P,.5)
    for o in (.75,1.5,2.75,3.5): add(d,stab([329.6*k,392*k,493.9*k],.25),(bar*4+o)*P,.22)
d[:SR]+=d[N:]*1; d=np.tanh(d[:N]*1.1); sv(np.tile(d,2),T/'eigen_drop.mp3')
M=int(60*SR); v=np.zeros(M+SR); beats=int(60/P)
for i in range(beats*2):
    tt=60-(i+1)*P/2; k=[1,1,1.335,1.189][int((60-tt)/P//4)%4]; add(v,stab([[329.6,493.9,392,659.3][i%4]*k],.3),tt,.6)
    if i%2: add(v,hat,tt,.5)
r=np.arange(int(4*SR))/SR; ris=hp(rng.normal(0,1,len(r)))*(r/4)**2*.5+np.sin(2*np.pi*(200*r+ 90*r**2))*(r/4)**2*.2; v[M-len(ris):M]+=ris; sv(v[:M],T/'eigen_vor.mp3')
