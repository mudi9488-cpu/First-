"""Mischt Sprache, Musik und Geraeusche zu assets/ton.wav (48 kHz Stereo)."""
import subprocess,re,sys,os,numpy as np
from scipy.signal import butter,sosfilt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from story import LINES,END
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),"assets"); SR=48000; N=int(END*SR); T=lambda t:int(round(t*SR))
def load(f):
    r=subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True); assert r.returncode==0,(f,r.stderr); return np.frombuffer(r.stdout,np.float32).reshape(-1,2).astype(np.float64)
def rms(x):
    m=np.abs(x).mean(1); k=x[m>m.max()*.03]; return 20*np.log10(np.sqrt((k**2).mean())+1e-9)
cache={}
def clip(f,db):
    if f not in cache: cache[f]=load(os.path.join(A,f))
    x=cache[f]; return x*10**((db-rms(x))/20)
def fade(x,i=.01,o=.03):
    x=x.copy(); a,b=min(T(i),len(x)),min(T(o),len(x)); 
    if a: x[:a]*=np.linspace(0,1,a)[:,None]
    if b: x[-b:]*=np.linspace(1,0,b)[:,None]
    return x
def lp(x,f): return sosfilt(butter(2,f,"low",fs=SR,output="sos"),x,axis=0)
def put(bus,x,t):
    a=T(t); n=min(len(x),N-a); 
    if n>0: bus[a:a+n]+=x[:n]
def seg(f,db,t,a,b,i=.01,o=.05,flt=None,ramp=None):
    x=clip(f,db)[T(a):T(b)]
    if flt: x=lp(x,flt)
    x=fade(x,i,o)
    if ramp: x=x*(10**(np.linspace(ramp[0],ramp[1],len(x))/20))[:,None]
    return x,t
voice=np.zeros((N,2)); mus=np.zeros((N,2)); fx=np.zeros((N,2))
LV={"erzaehler.mp3":-17,"manni_a.mp3":-16,"uwe_a.mp3":-16.5,"auto.mp3":-18,"gast_a.mp3":-17}
for i,src,a,b,t,w in LINES:
    x=fade(clip("source/"+src,LV[src])[T(a):T(b)],.012,.04)
    if i=="m1": x=lp(x,3600)-lp(x,320)*.9; x*=10**(3/20)          # Funkgeraet
    put(voice,x,t)
M=[("sfx/aufzug.mp3",-23,8.65,0,10.45,.3,.02,None,None),            # Aufzugmusik bei Uwe, bis er das Radio ausmacht
   ("sfx/musik_a.mp3",-18.5,28.95,0,12.65,.02,.05,None,None),       # Seite A
   ("sfx/aufzug.mp3",-28,41.65,11,16.75,.3,.02,2500,None),          # Gedudel an der Ladesaeule bis zum Kurzschluss
   ("sfx/musik_a.mp3",-21,55.9,4,9.3,.4,.03,900,(-16,-1)),          # Seite A kommt von hinten naeher
   ("sfx/musik_a.mp3",-19,61.2,9.3,11.9,.01,.02,None,None),
   ("sfx/musik_b.mp3",-15.5,66.3,0,3.1,.005,.05,None,None),         # Seite B
   ("sfx/musik_b.mp3",-20,69.4,3.1,6.0,.01,2.2,700,(0,-14)),
   ("sfx/aufzug.mp3",-26,81.1,16,19.3,.2,.1,None,None),
   ("sfx/musik_a.mp3",-19,84.4,0,3.6,.02,.7,None,None)]
F=[("sfx/hf-notification.mp3",-24,0.02,0,1.2),("sfx/hf-click.mp3",-20,2.2,0,.4),("sfx/hf-click.mp3",-22,4.1,0,.3),("sfx/hf-pop.mp3",-24,4.4,0,.4),("sfx/hf-pop.mp3",-24,6.6,0,.4),
   ("sfx/emotor.mp3",-27,8.65,0,8,.1,.2),("sfx/emotor.mp3",-29,16.6,0,5.6,.05,.1),("sfx/hf-chime.mp3",-22,14.25,0,1.5),("sfx/hf-click.mp3",-17,17.75,0,.4),("sfx/hf-click.mp3",-15,19.08,0,.4),("sfx/hf-click.mp3",-17,20.1,0,.4),("sfx/hf-error.mp3",-22,20.75,0,1.2),
   ("sfx/kassette.mp3",-17,27.25,0,2.2),("sfx/start.mp3",-17,29.0,0,2.9,.05,.4),("sfx/motor.mp3",-21,30.4,0,11.2,.3,.1),("sfx/hf-impact-bass-1.mp3",-17,30.55,0,1.5),("sfx/vorbei.mp3",-18,32.7,0,2.0,.02,.5),("sfx/hf-impact-bass-1.mp3",-16,34.7,0,1.5),("sfx/zug.mp3",-23,34.6,0,7.0,.2,.3),
   ("sfx/hf-notification.mp3",-23,44.9,0,1.2),("sfx/hf-notification.mp3",-23,46.3,0,1.2),("sfx/kurzschluss.mp3",-17,47.45,0,1.6,.005,.35),("sfx/hf-error.mp3",-27,50.2,0,.9),
   ("sfx/emotor.mp3",-24,50.5,1,6.4,.1,.1),("sfx/rollator.mp3",-19,52.3,0,3.9,.2,.2),("sfx/emotor.mp3",-29,55.85,0,5.3,.1,.05),("sfx/motor.mp3",-20,58.4,12,14.8,1.6,.02),("sfx/hf-riser.mp3",-24,58.6,0,2.6,.2,.02),
   ("sfx/motor.mp3",-22,61.2,15,20.2,.02,.05),("sfx/kassette.mp3",-15,63.9,0,2.3),("sfx/hf-impact-bass-2.mp3",-13,66.3,0,2),("sfx/vorbei.mp3",-12,67.0,0,3.6,.02,.9),("sfx/start.mp3",-19,66.35,2,5,.02,.6),("sfx/hf-impact-bass-1.mp3",-14,68.35,0,1.5),
   ("sfx/emotor.mp3",-27,69.5,0,2.3,.2,.2),("sfx/hf-chime.mp3",-20,74.2,0,1.5),("sfx/bremsen.mp3",-17,76.4,0,4.9,.02,.5),("sfx/hf-ping.mp3",-22,79.0,0,1),("sfx/rollator.mp3",-27,81.1,0,2.6,.2,.3),("sfx/hf-impact-bass-1.mp3",-17,84.4,0,1.5)]
F+=[("sfx/hf-pop.mp3",-22,85.0+k*.13,0,.3) for k in range(5)]
for f,db,t,a,b,i,o,flt,ramp in M: put(mus,*seg(f,db,t,a,b,i,o,flt,ramp))
for q in F: f,db,t,a,b=q[:5]; i,o=(q[5:7] if len(q)>5 else (.005,.08)); put(fx,*seg(f,db,t,a,b,i,o))
env=np.abs(voice).mean(1); k=T(.12); env=np.convolve((env>.004).astype(float),np.ones(k)/k,"same"); env=np.clip(env*1.6,0,1)
mix=voice+mus*(1-.58*env)[:,None]+fx*(1-.42*env)[:,None]
os.makedirs(A,exist_ok=True)
def lufs(f):
    r=subprocess.run(["ffmpeg","-hide_banner","-i",f,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr; return float(re.findall(r"I:\s+(-?[\d.]+) LUFS",r)[-1]),float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS",r)[-1])
out=os.path.join(A,"ton.wav"); raw=os.path.join(A,"roh.wav"); g=1.0; ZIEL=-14.0
def write32(x,f):
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_f32le",f],stdin=subprocess.PIPE); p.communicate(x.astype(np.float32).tobytes()); assert p.returncode==0
for _ in range(5):
    write32(mix*g,raw)                                            # Limiter mit vierfacher Abtastrate, damit auch Zwischenspitzen sauber bleiben
    subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-af","aresample=192000,alimiter=limit=0.80:attack=3:release=60:level=false,aresample=48000","-c:a","pcm_s16le",out],check=True)
    L,pk=lufs(out)
    if abs(L-ZIEL)<.2: break
    g*=10**((ZIEL-L)/20)
os.remove(raw); print("Laenge",N/SR,"s  Lautheit",L,"LUFS  Spitze",pk,"dBFS")
