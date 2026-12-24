#!/usr/bin/env python3
"""Weihnachts-Drop, komplett synthetisch, 126 BPM: drop_weihnacht.py <projekt>
„Jingle Bells“ (J. Pierpont, 1857, gemeinfrei) in E-Dur über Kick und Bass. Schreibt eigen_drop.mp3 (32 Schläge, 2x), eigen_vor.mp3 (60 s Spieluhr, Ende = Drop) und gloeck.mp3 (Schellen im Takt, 2x 32 Schläge, passt auch über ein fremdes Lied mit 126 BPM)."""
import numpy as np, subprocess, sys
from pathlib import Path
SR=44100; P=60/126; T=Path(sys.argv[1])/'assets/ton'; rng=np.random.default_rng(7); N=int(32*P*SR)
def sv(x,f): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','256k',str(T/f)],input=np.asarray(x,np.float32).tobytes(),check=True)
def add(b,x,t,g=1): i=int(t*SR); x=x[:max(0,len(b)-i)]; b[i:i+len(x)]+=x*g
hp=lambda x:np.diff(x,prepend=0); tt=lambda l:np.arange(int(l*SR))/SR; hz=lambda m:440*2**((m-69)/12)
t=tt(.42); kick=np.sin(2*np.pi*(48*t+(150-48)/38*(1-np.exp(-38*t))))*np.exp(-6.5*t); kick[:200]+=rng.normal(0,.25,200)*np.linspace(1,0,200)
clap=hp(rng.normal(0,1,int(.2*SR)))*np.exp(-24*tt(.2))*.5
def schelle(): q=tt(.16); return sum(np.sin(2*np.pi*f*q+p)*a for f,p,a in [(5200,0,.3),(6730,1,.28),(8150,2,.22),(9870,3,.16)])*np.exp(-28*q)+hp(rng.normal(0,1,len(q)))*np.exp(-45*q)*.25
def bass(f,l): q=tt(l); x=np.tanh(2.6*(np.sin(2*np.pi*f*q)+.45*np.sin(4*np.pi*f*q+.6*np.sin(6*np.pi*q))+.2*np.sin(6*np.pi*f*q))); return x*np.minimum(1,q/.004)*np.minimum(1,(l-q)/.02)
def lead(f,l): q=tt(l); return (sum(np.sin(2*np.pi*f*k*q*d)/k for k in range(1,8) for d in (.996,1.004))*.32+np.sin(4*np.pi*f*q)*np.exp(-7*q)*.4)*np.minimum(1,q/.005)*np.exp(-2.4*q)*np.minimum(1,(l-q)/.03)
def uhr(f,l=.9): q=tt(l); return (np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*f*3.01*q)*np.exp(-9*q)+.15*np.sin(2*np.pi*f*5.4*q)*np.exp(-20*q))*np.exp(-4.5*q)
E=76; mel=[(0,E),(1,E),(2,E),(4,E),(5,E),(6,E),(8,E),(9,E+3),(10,E-4),(11.5,E-2),(12,E),(16,E+1),(17,E+1),(18,E+1),(19.5,E+1),(20,E+1),(21,E),(22,E),(23,E),(24,E),(25,E-2),(26,E-2),(27,E),(28,E-2),(30,E+3)]; mel=[(b,m+4) for b,m in mel]
nx=[b for b,_ in mel[1:]]+[32]; root=[41.2]*4+[55,41.2,46.25,61.74]
d=np.zeros(N+SR); g=np.zeros(N+SR)
for b in range(32):
    add(d,kick,b*P); b%2 and add(d,clap,b*P,.55)
    for k,a in ((0,.5),(.5,1),(.75,.45)): s=schelle(); add(g,s,(b+k)*P,a)
for bar in range(8):
    for o,m,l in [(.5,1,.42),(1.25,1,.2),(1.5,2,.42),(2.5,1,.42),(3.25,1.5,.2),(3.5,2,.42)]: add(d,bass(root[bar]*m,l*P),(bar*4+o)*P,.46)
for (b,m),n in zip(mel,nx): l=min(n-b,1.6)*P; add(d,lead(hz(m),l),b*P,.34); add(d,lead(hz(m-12),l),b*P,.2)
d+=g*.35; d[:SR]+=d[N:]; g[:SR]+=g[N:]; sv(np.tile(np.tanh(d[:N]*1.1),2),'eigen_drop.mp3'); sv(np.tile(g[:N]*.7,2),'gloeck.mp3')
M=int(60*SR); v=np.zeros(M+SR)
for r in range(1,5):
    s=60-r*32*P
    for b,m in mel:
        if s+b*P>=0: add(v,uhr(hz(m)),s+b*P,.6); b%2==0 and add(v,uhr(hz(m-16)),s+b*P,.25)
    for b in range(64):
        if s+b*P/2>=0: add(v,schelle(),s+b*P/2,.3 if b%2 else .15)
r=tt(3); ris=(hp(rng.normal(0,1,len(r)))*.5+np.sin(2*np.pi*(200*r+120*r**2))*.2)*(r/3)**2; v[M-len(ris):M]+=ris; sv(v[:M],'eigen_vor.mp3')
