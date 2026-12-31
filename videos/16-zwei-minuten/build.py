"""Baut das HyperFrames-Projekt (index.html, compositions/*.html) aus story.py."""
import json,os
from story import LINES,SHOTS,END
D=os.path.dirname(os.path.abspath(__file__)); R=lambda *p: os.path.join(D,*p)
SH={s[0]:(s[1],s[2]) for s in SHOTS}
rects={"screen":[40,430,1000,625],"phone":[285,205,510,930]}                     # x,y,b,h der Bildschirme im Standbild (Blender schreibt die echten Werte)
if os.path.exists(R("assets","img","rects.json")): rects.update(json.load(open(R("assets","img","rects.json"))))
FONT="font-family:'Archivo Black','Arial Black',sans-serif"
# ---------- Untertitel ----------
def groups():
    G=[]
    for i,src,a,b,t,W in LINES:
        if i=="e29": continue
        cur=[]
        for w,s,e,c in W:
            x=(w,t+s-a,t+e-a,c); L=len(" ".join(q[0] for q in cur)+" "+w)
            if cur and (L>13 or len(cur)>=3 or cur[-1][0][-1] in ".,?!" or x[1]-cur[-1][2]>.3): G.append(cur); cur=[]
            cur.append(x)
        G.append(cur)
    return G
def size(txt):
    if any(ch.isdigit() for ch in txt): return 210
    n=max(len(txt),1); return min(128,int(1130/n)) if n>8 else 128
def captions():
    G=groups(); H=[];J=[]
    for k,g in enumerate(G):
        s=max(.05,g[0][1]-.04); e=g[-1][2]+.22
        if k+1<len(G): e=min(e,G[k+1][0][1]-.045)
        txt=" ".join(w[0] for w in g).upper(); fs=size(txt)
        H.append(f'<div class="g" id="cg{k}" style="font-size:{fs}px">'+" ".join(f'<span class="w {w[3]}" id="cw{k}_{j}">{w[0].upper()}</span>' for j,w in enumerate(g))+"</div>")
        J.append(f'tl.set("#cg{k}",{{visibility:"visible"}},{s:.3f});tl.set("#cg{k}",{{visibility:"hidden"}},{e:.3f});')
        for j,w in enumerate(g):
            q=max(s,w[1]-.04); J.append(f'tl.fromTo("#cw{k}_{j}",{{opacity:0,scale:{1.35 if w[3]=="w" else 1.6}}},{{opacity:1,scale:1,duration:{.09 if w[3]=="w" else .13},ease:"power3.out"}},{q:.3f});')
    return f'''<template><style>
#cap{{position:absolute;inset:0;pointer-events:none}}
#cap .g{{position:absolute;left:40px;right:40px;top:1006px;height:206px;display:flex;align-items:flex-end;justify-content:center;gap:.26em;visibility:hidden;{FONT};line-height:1;letter-spacing:-.01em;white-space:nowrap}}
#cap .w{{display:inline-block;-webkit-text-stroke:.17em #0b0b0d;paint-order:stroke fill;color:#fff;text-shadow:0 .05em 0 #0b0b0d,0 .1em .16em rgba(0,0,0,.55)}}
#cap .y{{color:#FFC61A}} #cap .r{{color:#FF3B30}}
</style><div id="cap" data-composition-id="cap" data-width="1080" data-height="1920">{"".join(H)}</div>
<script>const tl=gsap.timeline({{paused:true}});{"".join(J)}tl.set({{}},{{}},{END});window.__timelines["cap"]=tl;</script></template>'''
# ---------- HUD ----------
# (Start, Ende, Modus, km/h von, km/h bis, Akku, Preis, Reststrecke, Kassette)
HUD=[(2.2,4.35,"m",0,0,"","","",""),(8.65,14.25,"u",92,88,3,"24,90","8 km",""),(16.6,20.75,"u",88,61,3,"31,40","7 km",""),(22.3,24.3,"u",58,47,2,"38,70","6 km",""),
     (24.3,28.05,"m",0,0,"","","",""),(28.05,29.2,"m",0,0,"","","","SEITE A"),(29.2,30.45,"m",0,180,"","","","SEITE A"),(30.45,31.9,"m",300,312,"","","","SEITE A"),(31.9,34.6,"m",330,388,"","","","SEITE A"),(34.6,38.2,"m",500,521,"","","","SEITE A"),(38.2,41.6,"m",521,540,"","","","SEITE A"),
     (41.6,43.85,"u",9,0,2,"52,30","5 km",""),(47.0,49.05,"u",0,0,2,"66,80","5 km",""),(50.5,55.85,"u",12,12,1,"79,90","5 km",""),(55.85,61.2,"u",12,12,1,"84,50","4 km",""),
     (61.2,65.25,"m",12,12,"","","","SEITE A"),(65.25,66.4,"m",12,12,"","","","SEITE B"),(66.4,67.05,"m",12,480,"","","","SEITE B"),(67.05,68.2,"u",12,12,1,"84,50","4 km",""),(68.2,69.4,"m",800,999,"","","","SEITE B"),(69.4,71.75,"u",12,31,1,"97,20","4 km",""),
     (74.2,76.7,"u",31,30,4,"112,60","4 km",""),(76.7,81.05,"m",0,0,"","","","SEITE B"),(81.05,84.4,"u",3,3,0,"189,90","0 km","")]
def hud():
    return f'''<template><style>
#hud{{position:absolute;inset:0;pointer-events:none}}
#hud .m,#hud .u{{position:absolute;left:62px;top:196px;visibility:hidden}}
#hud .m{{width:640px;height:158px;background:#17140f;border:7px solid #F6B700;border-radius:18px;box-shadow:0 10px 26px rgba(0,0,0,.45),inset 0 0 0 4px #000}}
#hud .lab{{position:absolute;{FONT};font-size:29px;letter-spacing:.04em;color:#F6B700;white-space:nowrap}}
#hud svg{{position:absolute;overflow:visible}}
#hud .tape{{position:absolute;left:724px;top:196px;width:196px;height:120px;border-radius:12px;background:#24211d;border:5px solid #0c0b09;box-shadow:0 10px 22px rgba(0,0,0,.45);visibility:hidden}}
#hud .tape i{{position:absolute;left:14px;right:14px;top:12px;height:44px;background:#F1E6CB;border-radius:5px;{FONT};font-style:normal;font-size:31px;line-height:44px;text-align:center;color:#17140f}}
#hud .tape b{{position:absolute;top:64px;width:40px;height:40px;border-radius:50%;background:conic-gradient(#e9e4d8 0 30deg,#3a352e 30deg 120deg,#e9e4d8 120deg 150deg,#3a352e 150deg 240deg,#e9e4d8 240deg 270deg,#3a352e 270deg);border:3px solid #0c0b09}}
#hud .u{{width:780px;height:158px;background:#fff;border-radius:34px;box-shadow:0 12px 30px rgba(0,0,0,.42)}}
#hud .u div{{position:absolute;{FONT};color:#111;white-space:nowrap;line-height:1}}
#hud .bat{{left:32px;top:34px;width:112px;height:58px;border:7px solid #111;border-radius:14px}} #hud .bat:after{{content:"";position:absolute;right:-19px;top:12px;width:10px;height:22px;background:#111;border-radius:0 5px 5px 0}}
#hud #ub{{left:5px!important;top:5px;height:34px;border-radius:5px;background:#E11D2E}}
</style><div id="hud" data-composition-id="hud" data-width="1080" data-height="1920">
<div class="m" id="hm"><span class="lab" style="left:26px;top:110px">KM/H</span><span class="lab" style="left:300px;top:110px">EURO</span><svg id="l1" style="left:26px;top:20px" width="230" height="86"></svg><svg id="l2" style="left:300px;top:20px" width="300" height="86"></svg></div>
<div class="tape" id="ht"><i id="hti">SEITE A</i><b id="t1" style="left:30px"></b><b id="t2" style="right:30px"></b></div>
<div class="u" id="hu"><div class="bat"><div id="ub"></div></div><div id="up" style="left:190px;top:36px;font-size:58px;color:#E11D2E!important">3 %</div><div id="uk" style="left:34px;top:112px;font-size:30px;color:#55565c">90 km/h</div><div id="ur" style="left:210px;top:112px;font-size:30px;color:#55565c">noch 8 km</div><div id="ue" style="right:30px;top:32px;font-size:62px">24,90 €</div><div id="un" style="right:30px;top:110px;font-size:30px;color:#E11D2E">Preis steigt</div></div>
</div><script>
const H={json.dumps(HUD)};const $=i=>document.getElementById(i);
const SEG={{"0":"abcdef","1":"bc","2":"abged","3":"abgcd","4":"fgbc","5":"afgcd","6":"afgedc","7":"abc","8":"abcdefg","9":"abcdfg","E":"afged","r":"eg"," ":""}};
const P={{a:"8,0 44,0 38,8 14,8",b:"46,2 46,40 42,42 38,38 38,10",c:"46,46 46,84 38,76 38,48 42,44",d:"8,86 44,86 38,78 14,78",e:"6,46 6,84 14,76 14,48 10,44",f:"6,2 6,40 10,42 14,38 14,10",g:"14,39 38,39 42,43 38,47 14,47 10,43"}};
function led(id,s){{let x=0,h="";for(const ch of s){{if(ch===","){{h+=`<rect x="${{x-4}}" y="76" width="10" height="10" fill="#ff3a1c"/>`;x+=14;continue}}for(const k in P)h+=`<polygon transform="translate(${{x}} 0)" points="${{P[k]}}" fill="${{(SEG[ch]||"").includes(k)?"#ff3a1c":"rgba(255,58,28,.10)"}}"/>`;x+=62}}$(id).innerHTML=h}}
let last="";
function draw(t){{let q=null;for(const h of H)if(t>=h[0]&&t<h[1]){{q=h;break}}
 const m=q&&q[2]==="m",u=q&&q[2]==="u";$("hm").style.visibility=m?"visible":"hidden";$("hu").style.visibility=u?"visible":"hidden";$("ht").style.visibility=(m&&q[8])?"visible":"hidden";if(!q)return;
 const p=(t-q[0])/(q[1]-q[0]),e=1-Math.pow(1-p,2.2);let v=Math.round(q[3]+(q[4]-q[3])*e);
 if(m){{let s=String(v);if(t>=68.55&&t<69.4)s="Err";s=s.padStart(3," ");if(s!==last){{led("l1",s);last=s}}if(q[8])$("hti").textContent=q[8];const a=t*(q[8]==="SEITE B"?900:260);$("t1").style.transform=$("t2").style.transform=`rotate(${{a%360}}deg)`;}}
 else{{$("ub").style.width=Math.max(3,q[5]*2.2)+"px";$("up").textContent=q[5]+" %";$("uk").textContent=v+" km/h";$("ur").textContent="noch "+q[7];$("ue").textContent=q[6]+" €";$("un").textContent=q[5]===0?"Antrieb: Uwe":"Preis steigt";}}}}
led("l2","  8,00");led("l1","  0");
const tl=gsap.timeline({{paused:true}});const c={{t:0}};tl.fromTo(c,{{t:0}},{{t:{END},duration:{END},ease:"none",onUpdate:()=>draw(c.t)}},0);
for(const h of H){{const i=h[2]==="m"?"#hm":"#hu";const k=H.indexOf(h);if(k&&H[k-1][2]===h[2]&&Math.abs(H[k-1][1]-h[0])<.01)continue;tl.fromTo(i,{{y:-40,scale:.94}},{{y:0,scale:1,duration:.22,ease:"back.out(1.6)"}},h[0]);}}
draw(0);window.__timelines["hud"]=tl;</script></template>'''
# ---------- Bildschirme und Endkarte ----------
def screens():
    x,y,w,h=rects["screen"]; px,py,pw,ph=rects["phone"]; k=w/1000; kp=pw/510
    T={"a3":SH["s07_akku3"],"a2":SH["s09_akku2"],"ap":SH["s19_apps"],"a1":SH["s21_akku1"],"a4":SH["s29_akku4"],"en":SH["s33_ende"]}
    def scr(i,pct,col,sub,note,extra=""):
        return f'''<div class="st clip" id="st_{i}" data-start="{T[i][0]}" data-duration="{T[i][1]-T[i][0]:.3f}"><div class="zo" id="zo_{i}"><img src="assets/img/dash_{'dunkel' if i in('a2','a1') else 'hell'}.jpg"><div class="ui" style="left:{x}px;top:{y}px;height:{h/k:.0f}px;transform:scale({k:.4f})"><div class="bar"><span>12:58</span><span>LTE</span></div>
<div class="big" id="pc_{i}" style="color:{col}">{pct}</div><div class="sub">{sub}</div><div class="cell"><i id="ce_{i}" style="width:{max(1.5,float(pct.split()[0]))}%;background:{col}"></i></div><div class="note" id="no_{i}">{note}</div>{extra}</div></div></div>'''
    hand='<img src="assets/img/hand.png">' if os.path.exists(R("assets","img","hand.png")) else ""      # Daumen liegt ueber dem Handybild
    A=scr("a3","3 %","#FF453A","Reichweite 4 km. Ziel 8 km.","<b>Update verfügbar</b><br>Dauer: 7 Stunden. Jetzt starten?")
    A+=scr("a2","2 %","#FF453A","Alles aus.","<b>Spar-Tipp</b><br>Bitte flacher atmen.")
    A+=scr("a1","1 %","#FF453A","Höchstgeschwindigkeit: 12 km/h","<b>Empfehlung</b><br>Aussteigen und schieben.")
    A+=scr("a4","1 %","#32D74B","Fahrtwind-Ladung läuft","<b>Ladequelle erkannt</b><br>MANNI, 1200 kW")
    A+=f'''<div class="st clip" id="st_ap" data-start="{T['ap'][0]}" data-duration="{T['ap'][1]-T['ap'][0]:.3f}"><div class="zo" id="zo_ap"><img src="assets/img/phone.jpg"><div class="ph" style="left:{px}px;top:{py}px;height:{ph/kp:.0f}px;transform:scale({kp:.4f})">
<div class="app" id="ap1"><div class="hd"><div class="ic" style="background:#13A25A">L</div><h3>LadeFix</h3></div><p>App 1 von 9</p><div class="fld">Passwort</div><div class="err">Zu kurz! Mindestens<br>48 Zeichen.</div><div class="btn" style="background:#13A25A">Weiter</div></div>
<div class="app" id="ap2"><div class="hd"><div class="ic" style="background:#2A5BFF">S</div><h3>StromGo</h3></div><p>App 2 von 9</p><div class="fld">Faxnummer</div><div class="err">Bitte zuerst<br>LadeFix Plus laden.</div><div class="btn" style="background:#2A5BFF">Weiter</div></div></div>{hand}</div></div>'''
    star='<svg viewBox="0 0 100 95" width="118" height="112"><polygon points="50,2 62,36 98,36 69,57 80,92 50,71 20,92 31,57 2,36 38,36" fill="#FFC61A" stroke="#0b0b0d" stroke-width="7" stroke-linejoin="round"/></svg>'
    A+=f'''<div class="st clip" id="st_en" data-start="{T['en'][0]}" data-duration="{T['en'][1]-T['en'][0]:.3f}"><div class="half" id="eh1" style="top:0"><img id="ei1" src="assets/img/ende_manni.jpg"></div><div class="half" id="eh2" style="top:960px"><img id="ei2" src="assets/img/ende_uwe.jpg"></div>
<div class="tag" id="et1" style="left:62px;top:560px;background:#F6B700">MANNI<small>8,00 €</small></div><div class="tag" id="et2" style="right:150px;top:1212px;background:#fff">UWE<small>189,90 €</small></div>
<div class="q" id="eq"><div id="eq1">WEM GIBST DU</div><div id="eq2">5 STERNE?</div></div><div class="stars">{"".join(f'<span id="es{n}">{star}</span>' for n in range(5))}</div></div>'''
    J=[]
    for i in("a3","a2","a1","a4","ap"):
        a,b=T[i]; J.append(f'tl.fromTo("#zo_{i}",{{scale:1}},{{scale:1.07,duration:{b-a:.3f},ease:"none"}},{a});')
        if i!="ap": J.append(f'tl.fromTo("#no_{i}",{{y:60,opacity:0}},{{y:0,opacity:1,duration:.25,ease:"back.out(1.5)"}},{a+.18:.3f});')
    for i in("a3","a2","a1"): J.append(f'tl.fromTo("#pc_{i}",{{scale:1.25}},{{scale:1,duration:.3,ease:"power3.out"}},{T[i][0]+.05:.3f});')
    a4=T["a4"][0]
    for n in(2,3,4): q=a4+.45+(n-2)*.55; J.append(f'tl.set("#pc_a4",{{textContent:"{n} %"}},{q:.3f});tl.fromTo("#pc_a4",{{scale:1.22}},{{scale:1,duration:.3,ease:"power3.out"}},{q:.3f});tl.set("#ce_a4",{{width:"{n}%"}},{q:.3f});')
    ap=T["ap"][0]; J.append(f'tl.fromTo("#ap2",{{x:520}},{{x:0,duration:.28,ease:"power3.out"}},{ap+1.55:.3f});tl.fromTo("#ap1",{{x:0}},{{x:-520,duration:.28,ease:"power3.out"}},{ap+1.55:.3f});')
    e=T["en"][0]; J.append(f'tl.fromTo("#ei1",{{scale:1.12}},{{scale:1.02,duration:3.6,ease:"none"}},{e});tl.fromTo("#ei2",{{scale:1.02}},{{scale:1.12,duration:3.6,ease:"none"}},{e});tl.fromTo("#eh1",{{y:-960}},{{y:0,duration:.28,ease:"power3.out"}},{e});tl.fromTo("#eh2",{{y:960}},{{y:0,duration:.28,ease:"power3.out"}},{e});tl.fromTo("#et1",{{x:-420}},{{x:0,duration:.3,ease:"back.out(1.4)"}},{e+.25});tl.fromTo("#et2",{{x:460}},{{x:0,duration:.3,ease:"back.out(1.4)"}},{e+.35});tl.fromTo("#eq1",{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:.12,ease:"power3.out"}},{e+.36});tl.fromTo("#eq2",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.14,ease:"power3.out"}},{e+1.05});')
    for n in range(5): J.append(f'tl.fromTo("#es{n}",{{scale:0,rotation:-40}},{{scale:1,rotation:0,duration:.28,ease:"back.out(2)"}},{e+.62+n*.13:.3f});')
    return f'''<template><style>
#scr{{position:absolute;inset:0}} #scr .st{{position:absolute;inset:0;overflow:hidden;background:#0b0c0f}} #scr .zo{{position:absolute;inset:0;transform-origin:50% 40%}} #scr .zo>img{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
#scr .ui{{position:absolute;width:1000px;transform-origin:0 0;overflow:hidden;border-radius:16px;color:#F2F3F5;{FONT};background:radial-gradient(circle at 50% 30%,#1b1e26,#0c0d12)}}
#scr .bar{{position:absolute;left:34px;right:34px;top:20px;display:flex;justify-content:space-between;font-size:30px;color:#9BA0AB}}
#scr .big{{position:absolute;left:0;right:0;top:62px;text-align:center;font-size:230px;line-height:1;letter-spacing:-.03em}}
#scr .sub{{position:absolute;left:0;right:0;top:300px;text-align:center;font-size:40px;color:#DfE2E8}}
#scr .cell{{position:absolute;left:80px;right:80px;top:372px;height:46px;border-radius:14px;background:#2B2F3A;overflow:hidden}} #scr .cell i{{position:absolute;left:0;top:0;bottom:0}}
#scr .note{{position:absolute;left:80px;right:80px;top:446px;padding:22px 32px;border-radius:22px;background:#F2F3F5;color:#14161B;font-size:36px;line-height:1.24}} #scr .note b{{color:#5A606E;font-size:29px;font-weight:400}}
#scr .ph{{position:absolute;width:510px;transform-origin:0 0;overflow:hidden;border-radius:44px;background:#fff;{FONT};color:#111}}
#scr .app{{position:absolute;inset:0;background:#F6F7F9;text-align:center}} #scr .hd{{display:flex;align-items:center;justify-content:center;gap:20px;margin-top:52px}} #scr .ic{{width:104px;height:104px;border-radius:26px;color:#fff;font-size:74px;line-height:104px}} #scr h3{{margin:0;font-size:66px;font-weight:400}} #scr p{{margin:14px 0 22px;font-size:34px;color:#5A606E}}
#scr .fld{{margin:0 26px;padding:20px 24px;border-radius:18px;background:#fff;border:4px solid #E11D2E;text-align:left;font-size:34px;color:#8A8F9B}} #scr .err{{margin:16px 26px 40px;font-size:38px;line-height:1.14;color:#E11D2E;text-align:left}} #scr .btn{{margin:0 36px;padding:28px;border-radius:22px;color:#fff;font-size:40px}}
#scr .half{{position:absolute;left:0;width:1080px;height:960px;overflow:hidden}} #scr .half img{{width:1080px;height:960px;object-fit:cover;display:block}} #scr #eh1{{border-bottom:0}}
#scr .tag{{position:absolute;{FONT};font-size:54px;line-height:1;color:#0b0b0d;padding:18px 26px 16px;border-radius:16px;border:6px solid #0b0b0d}} #scr .tag small{{display:block;font-size:36px;margin-top:8px}}
#scr .q{{position:absolute;left:0;right:0;top:812px;text-align:center;{FONT};line-height:1.02;color:#fff;font-size:112px;-webkit-text-stroke:.17em #0b0b0d;paint-order:stroke fill;letter-spacing:-.01em}} #scr #eq2{{font-size:158px;color:#FFC61A}}
#scr .stars{{position:absolute;left:0;right:0;top:1086px;display:flex;justify-content:center;gap:10px}} #scr .stars span{{display:block}}
</style><div id="scr" data-composition-id="scr" data-width="1080" data-height="1920">{A}</div>
<script>const tl=gsap.timeline({{paused:true}});{"".join(J)}tl.set({{}},{{}},{END});window.__timelines["scr"]=tl;</script></template>'''
def index():
    host=lambda i,k,z,extra="": f'<div id="{i}" data-composition-id="{i}" data-composition-src="compositions/{i}.html" data-start="0" data-duration="{END}" data-track-index="{k}" data-width="1080" data-height="1920" style="position:absolute;inset:0;z-index:{z}" {extra}></div>'
    return f'''<!doctype html><html lang="de"><head><meta charset="utf-8"><title>Zwei Minuten</title><meta name="viewport" content="width=1080,height=1920"><script src="assets/gsap.min.js"></script>
<style>html,body{{margin:0;background:#0b0c0f}}#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:#0b0c0f}}#film{{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover}}
#titel{{position:absolute;left:0;right:0;top:196px;text-align:center;z-index:5}}#tin{{display:inline-block;{FONT};font-size:58px;line-height:1;color:#17140f;background:#F6B700;border:8px solid #17140f;border-radius:22px;padding:22px 34px 20px;box-shadow:0 12px 26px rgba(0,0,0,.45)}}#tin small{{display:block;font-size:33px;margin-top:10px}}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920">
<video id="film" class="clip" src="assets/film.mp4" data-start="0" data-duration="{END}" data-track-index="0" muted playsinline style="z-index:1"></video>
{host("scr",1,2)}{host("hud",2,3)}{host("cap",3,4,'data-track-kind="captions"')}
<div id="titel" class="clip" data-start="0" data-duration="2.2" data-track-index="4"><div id="tin">MANNI GEGEN UWE<small>FOLGE 1</small></div></div>
<audio id="ton" src="assets/ton.wav" data-start="0" data-duration="{END}" data-track-index="5" data-volume="1"></audio></div>
<script>window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});tl.fromTo("#tin",{{scale:1.12}},{{scale:1,duration:.3,ease:"power3.out"}},0);tl.set({{}},{{}},{END});window.__timelines["main"]=tl;</script></body></html>'''
for n,f in(("compositions/cap.html",captions),("compositions/hud.html",hud),("compositions/scr.html",screens),("index.html",index)): open(R(n),"w").write(f())
print("Untertitelgruppen",len(groups()))
