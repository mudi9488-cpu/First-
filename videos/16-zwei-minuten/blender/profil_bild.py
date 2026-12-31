"""Setzt die freigestellten Figuren auf den gelb-schwarzen Grund.  python3 profil_bild.py <figuren.png> <ausgabe.png> [rand 0|1]"""
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageChops,ImageOps,ImageEnhance
src,out=sys.argv[1:3]; rand=int(sys.argv[3]) if len(sys.argv)>3 else 1
F=Image.open(src).convert("RGBA"); W=F.width; k=W/1000
Y,X=np.mgrid[0:W,0:W]/W
def verlauf(cx,cy,innen,aussen,r):
    d=np.clip(np.hypot(X-cx,Y-cy)/r,0,1)[...,None]**1.3; return np.array(innen)*(1-d)+np.array(aussen)*d
gelb=verlauf(.28,.36,(255,214,40),(240,160,0),.75); schwarz=verlauf(.78,.36,(50,51,56),(5,5,7),.62)
Z=4 if W<=1200 else 2; Q=W*Z
# Zickzack-Kante wie ein Blitz, von oben nach unten
P=[(.60,-.02),(.505,.20),(.565,.20),(.44,.52),(.52,.52),(.36,1.02)]
def flaeche(dx=0): m=Image.new("L",(Q,Q),0); ImageDraw.Draw(m).polygon([(round((x+dx)*Q),round(y*Q)) for x,y in P]+[(Q+9,Q+9),(Q+9,-9)],fill=255); return np.asarray(m.resize((W,W),Image.LANCZOS),float)[...,None]/255
r,li=flaeche(0),flaeche(-.016); bg=gelb*(1-li)+255*(li-r).clip(0,1)+schwarz*r
B=Image.fromarray(bg.clip(0,255).astype("uint8")).convert("RGBA"); al=F.getchannel("A")
al=ImageOps.expand(al,R:=round(60*k),0); al.paste(al.crop((R,R+W-1,R+W,R+W)).resize((W,R)),(R,R+W))     # unten weiterfuehren, damit am Bildrand kein Rand entsteht
def weit(m,px): return m.filter(ImageFilter.GaussianBlur(px*.5)).point(lambda v:min(255,int(max(0,v-8)*9)))
def zu(m): return ImageOps.invert(weit(ImageOps.invert(weit(m,16*k)),16*k))                             # kleine Luecken (Brille, Mikrofon) schliessen
def mitte(m): return m.crop((R,R,R+W,R+W))
sch=Image.new("RGBA",(W,W),(0,0,0,0)); sch.putalpha(mitte(ImageChops.offset(weit(al,14*k).filter(ImageFilter.GaussianBlur(16*k)),0,round(10*k))).point(lambda v:int(v*.55))); B=Image.alpha_composite(B,sch)
if rand: w=Image.new("RGBA",(W,W),(255,255,255,0)); w.putalpha(mitte(weit(zu(al),11*k))); B=Image.alpha_composite(B,w)
rgb=ImageEnhance.Contrast(ImageEnhance.Color(F.convert('RGB')).enhance(1.16)).enhance(1.05); rgb.putalpha(F.getchannel('A')); Image.alpha_composite(B,rgb).convert("RGB").save(out)
