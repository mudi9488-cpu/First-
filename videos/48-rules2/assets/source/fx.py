import numpy as np, subprocess
SR=44100; TOT=107.35; P="/home/user/First-/videos/48-rules2/assets/"
out=np.zeros(int(SR*TOT)+SR, np.float32); rng=np.random.default_rng(3)
def put(t,x,v=1.0):
    i=int(t*SR); n=min(len(x),len(out)-i); out[i:i+n]+=x[:n]*v
def tt(d): return np.arange(int(d*SR))/SR
def ma(x,k): return np.convolve(x,np.ones(k)/k,mode="same")
def noise(color, d, af):
    r=subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",f"anoisesrc=color={color}:d={d}:r={SR}:a=0.5","-af",af,"-f","f32le","-ac","1","-"],capture_output=True,check=True)
    return np.frombuffer(r.stdout,np.float32).copy()
def knock(t,v=1.0):
    x=tt(0.22); s=(np.sin(2*np.pi*92*x)+0.6*np.sin(2*np.pi*185*x)+0.3*np.sin(2*np.pi*310*x))*np.exp(-x*26)
    c=ma(rng.standard_normal(len(x)),6)*np.exp(-x*120)*0.8; put(t,(s+c)*0.3,v)
knock(8.85,1.4)
def buzz(t):
    x=tt(0.5); sq=np.sign(np.sin(2*np.pi*170*x))*0.5+np.sin(2*np.pi*85*x)*0.5; g=((x<0.2)|((x>0.28)&(x<0.48))).astype(float); put(t,ma(sq,8)*g*0.12)
for b in [29.3,46.45,99.9]: buzz(b)
def ring(t):
    x=tt(0.9); y=(np.sin(2*np.pi*440*x)+np.sin(2*np.pi*480*x))*0.5*np.minimum(1,x*40)*np.minimum(1,(0.9-x)*40); put(t,y*0.09)
def step(t,v=1.0):
    x=tt(0.16); y=np.sin(2*np.pi*70*x)*np.exp(-x*30)+ma(rng.standard_normal(len(x)),20)*np.exp(-x*40)*0.5; put(t,y*0.28,v)
for tk in np.arange(17.9,19.4,0.3): step(tk,0.8)
for tk in np.arange(19.6,57.0,0.27):
    if not (29.2<tk<29.9 or 45.0<tk<47.2 or 49.4<tk<52.2): step(tk,0.75)
for tk in np.arange(27.2,31.8,0.24): step(tk+0.11,0.35)
for tk in np.arange(68.9,72.9,0.55): step(tk,0.35)
def creak(t,d=1.3):
    x=tt(d); f=210+70*np.sin(2*np.pi*0.9*x)+30*np.sin(2*np.pi*3.1*x); ph=np.cumsum(f)/SR; saw=2*(ph%1)-1
    env=np.sin(np.pi*x/d)**0.6*(0.6+0.4*np.sin(2*np.pi*13*x)); put(t, ma(saw,5)*env*0.07)
creak(87.6,1.0)
def rattle(t0,d):
    for tk in np.arange(t0,t0+d,0.085):
        x=tt(0.04); y=ma(rng.standard_normal(len(x)),2)*np.exp(-x*160); put(tk,y*0.12*(0.7+0.3*rng.random()))
rattle(0.0,8.6)
th=noise("brown",3.0,"lowpass=f=140,volume=6")
for t0 in [1.0,22.9,37.0,54.5,89.3]:
    x=tt(3.0); env=np.minimum(1,x*8)*np.exp(-x*1.3)*(0.7+0.3*np.sin(2*np.pi*2.3*x)); put(t0+0.15,th[:len(x)]*env*0.2)
rain=noise("pink",TOT,"highpass=f=350,lowpass=f=3200,volume=0.35")
tt_=np.arange(len(rain))/SR; lvl=np.interp(tt_,[0,19.4,21.0,56.6,57.4,86.5,87.5,107.35],[0.09,0.09,0.3,0.3,0.06,0.06,0.13,0.13]); put(0,rain*lvl)
out=out[:int(SR*TOT)]; print("peak",np.abs(out).max())
out=np.clip(out,-0.95,0.95)
subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-ar","44100",P+"fx47.wav"],input=out.astype(np.float32).tobytes(),check=True)
