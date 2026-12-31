"""Standbilder rechnen: Touchscreen hell/dunkel, Handy (mit freigestelltem Daumen), zwei Endbilder.  python3 stills.py [spp]"""
import os,sys,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); W="/tmp/claude-0/s/771202273759/scratchpad"; B=W+"/bl/bin/python"; spp=sys.argv[1] if len(sys.argv)>1 else "24"
def r(i,tag="",env={}):
    o=f"{W}/stills{tag}"; subprocess.run([B,"shots.py",i,"--probe","0","--w","720","--spp",spp,"--threads","2","--out",o],cwd=H+"/blender",env={**os.environ,**env},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True); return f"{o}/{i}_0.png"
if "--nur" in sys.argv:                                  # nur diese neu rechnen, z. B. --nur dash_hell,ende_uwe
    N=sys.argv[sys.argv.index("--nur")+1].split(",")
    with ThreadPoolExecutor(2) as ex: P=list(ex.map(r,N))
    for p,n in zip(P,N): Image.open(p).convert("RGB").resize((1080,960 if n.startswith("ende") else 1920),Image.LANCZOS).save(f"{H}/assets/img/{n}.jpg",quality=93)
    raise SystemExit
J=[("dash_hell",),("dash_dunkel",),("phone",),("phone","_weiss",{"HANDY":"weiss.png"}),("ende_manni",),("ende_uwe",)]
with ThreadPoolExecutor(2) as ex: P=list(ex.map(lambda j:r(*j),J))
im=[Image.open(p).convert("RGB") for p in P]
for k,n in ((0,"dash_hell"),(1,"dash_dunkel"),(2,"phone")): im[k].resize((1080,1920),Image.LANCZOS).save(f"{H}/assets/img/{n}.jpg",quality=93)
for k,n in ((4,"ende_manni"),(5,"ende_uwe")): im[k].resize((1080,960),Image.LANCZOS).save(f"{H}/assets/img/{n}.jpg",quality=93)
# Daumen: wo sich Bild mit schwarzem und weissem Display nicht unterscheiden, liegt die Hand davor
import json; x,y,w,h=json.load(open(f"{H}/assets/img/rects.json"))["phone"]; a=im[2].resize((1080,1920),Image.LANCZOS); b=im[3].resize((1080,1920),Image.LANCZOS); out=Image.new("RGBA",(1080,1920),(0,0,0,0)); pa,pb,po=a.load(),b.load(),out.load()
for Y in range(int(y)-6,int(y+h)+7):
    for X in range(int(x)-6,int(x+w)+7):
        if not(0<=X<1080 and 0<=Y<1920): continue
        d=max(q-p for p,q in zip(pa[X,Y],pb[X,Y])); al=max(0,min(1,1-(d-30)/110))
        if al>0: po[X,Y]=(*pa[X,Y],round(al*255))
out.save(f"{H}/assets/img/hand.png"); print("Standbilder fertig")
