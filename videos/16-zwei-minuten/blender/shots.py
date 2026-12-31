"""Alle Einstellungen von Folge 1.  python shots.py <id> [--probe 0.3,0.8] [--w 576] [--spp 20] [--threads 4] [--out ordner]"""
import sys,os,time,json,argparse,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(1,os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from kit import *
import story
from actors import *
TEX=os.path.join(HERE,'tex')
SH={s[0]:s for s in story.SHOTS}
def line(x,y0,v,z=0): return lambda t:(x,y0+v*t,z)                     # gerade Fahrt, v in m/s
def kmh(v): return v/3.6
# ---------------------------------------------------------------- Autobahn
def s05_uber_faehrt():
    sky(); autobahn(); v=kmh(90); u=load("uber"); u.drive(line(LANE[1],0,v)); d=T(S.n)
    c=follow_cam(u.pos,lambda t:lerp3((-3.6,7.6,1.05),(-5.6,5.2,.95),ease(t/d)),lambda t:(.1,.1,.72),31,.03); spray(u,c,v,.5)
def s14_300():
    sky(); autobahn(); v=kmh(300); m=load("minicar"); m.drive(line(LANE[0],0,v),roll=lambda t:.012*math.sin(t*23),pitch=lambda t:.01*math.sin(t*17)); d=T(S.n)
    if m.get("seat_driver"): seat(person("manni"),m)
    c=follow_cam(m.pos,lambda t:lerp3((3.0,6.8,.62),(1.9,4.9,.55),ease(t/d)),lambda t:(0,.2,.85),28,.10,roll=lambda t:-.06); spray(m,c,v,1)
def s15_porsche():
    sky(); autobahn(seed=9); vp=kmh(262); v=vp+8.5; p=load("sport"); m=load("minicar"); d=T(S.n)
    p.drive(line(LANE[1],0,vp)); m.drive(line(LANE[0],-12.5,v),roll=lambda t:.012*math.sin(t*23))
    if m.get("seat_driver"): seat(person("manni"),m)
    c=follow_cam(p.pos,lambda t:lerp3((-5.9,7.6,1.35),(-5.3,8.6,1.2),t/d),lambda t:lerp3((-.9,-1.6,.75),(-1.6,.8,.8),ease(t/d)),27,.09); spray(m,c,v,1); spray(p,c,vp,.7,5)
def s16_ice():
    sky(); autobahn(seed=14); no_trees(); gleis(); v=kmh(500); vi=v-19; r=ice(5); m=load("minicar"); d=T(S.n); x=LANE[2]-1.4; y0=-560
    bake(r,"location",lambda t:(22,y0+34+vi*t,.55)); m.drive(line(x,y0,v),roll=lambda t:.014*math.sin(t*25))
    if m.get("seat_driver"): seat(person("manni"),m)
    c=follow_cam(m.pos,lambda t:lerp3((-5.6,7.4,1.9),(-6.0,5.2,1.6),ease(t/d)),lambda t:lerp3((1.6,.3,1.15),(1.2,.6,1.1),t/d),25,.11); spray(m,c,v,1)
def s22_zwoelf():
    sky(); autobahn(seed=21); v=kmh(12); u=load("uber"); u.drive(line(LANE[2],0,v)); l=lkw("lkw"); vl=kmh(84); d=T(S.n); bake(l,"location",lambda t:(LANE[1],-31+vl*t,0))
    if u.get("seat_driver"): p=person("uwe"); seat(p,u); p.face("smile")
    follow_cam(u.pos,lambda t:lerp3((2.4,8.4,1.35),(2.0,7.6,1.3),t/d),lambda t:(-1.3,-1.2,1.15),26,lambda t:.02+.10*ease(t,.6,1.3)*(1-ease(t,1.7,2)))
def s23_oma():
    sky(); autobahn(seed=23); v=kmh(12); u=load("uber"); u.drive(line(LANE[2]-.4,0,v)); d=T(S.n); o=person("oma")
    if u.get("seat_driver"): p=person("uwe"); seat(p,u); p.face("shocked"); p.look(lambda t:-.9*ease(t,.9,1.3),lambda t:0)
    if o:
        bake(o.root,"location",lambda t:(11.35,-3.7+(v+2.15)*t,0)); o.walk(1.9); lampe=[(1.55,1.72),(1.86,2.03),(2.17,2.40)]; o.lamp(lambda t:260 if any(a<=t<b for a,b in lampe) else 6)
    follow_cam(u.pos,lambda t:lerp3((3.5,6.9,1.25),(3.1,7.3,1.15),t/d),lambda t:lerp3((1.45,-.6,.85),(1.95,1.2,.85),ease(t/d)),36,.012)
def s24b_licht():
    """Blick nach hinten wie im Rueckspiegel: erst nur ein Punkt, dann der gelbe Wagen mit einem Licht."""
    sky(); autobahn(seed=24); v=kmh(12); m=load("minicar"); d=T(S.n); hell(m,40); ref=lambda t:(LANE[2],800+v*t,0)
    def y(t): return 800+v*t-8.5-210*(1-ease(t/d,0,1.02))**1.7
    m.drive(lambda t:(LANE[2]-lerp(0,3.2,ease(t,d*.62,d)),y(t),0),roll=lambda t:.012*math.sin(t*23))
    if m.get("seat_driver"): seat(person("manni"),m)
    c=follow_cam(ref,lambda t:(-.3,-2.4,1.15),lambda t:(-1.0,-30,.7),lambda t:lerp(95,30,ease(t/d,.15,.95)),.02); spray(m,c,90,.8); halo(m,'minicar_headlight_L',c,lambda a:.42+a*.011)
def s27a_turbo():
    sky(); autobahn(seed=27); m=load("minicar"); d=T(S.n); m.drive(lambda t:(LANE[1],3.3*t+70*max(0,t-.12)**2,0),pitch=lambda t:.075*ease(t,.08,.25),spin=lambda t:.6)
    c=follow_cam(lambda t:(LANE[1],0,0),lambda t:(-1.6,-5.4,.55),lambda t:lerp3((0,0,.75),(0,9,.85),ease(t,.1,d)),24,.12)
    smoke(lambda t:[(LANE[1]+s*.72,m.pos(max(t,0))[1]-1.5,.2) for s in(-1,1)],c,56,.7,1.7,vel=lambda R:(R.uniform(-1.2,1.2),R.uniform(-3,-.5),R.uniform(.3,1.6)))
    for t0 in(.02,.16,.30,.46): sparks((LANE[1]-.5,m.pos(t0)[1]-2.2,.32),[t0],16,int(t0*100),direction=(0,-1.8,.25))      # Fehlzuendungen aus dem Auspuff
def mirrors(u):
    out=[]
    for s,k in(("L",-1),("R",1)):
        o=u.get("mirror_"+s)
        if o: loc=Vector(o.location)
        else: o=box("sp",-.1,.1,-.06,.06,-.07,.07,mat("schwarz",(.012,)*3,.5),bpy.context.scene.collection); loc=Vector((k*1.0,.62,1.0))
        o.parent=None; o.rotation_mode="XYZ"; out.append((o,k,loc))
    return out
def rip(u,t0,v):
    """Reisst beide Aussenspiegel ab und laesst sie fliegen."""
    for o,k,loc in mirrors(u):
        for f in frames():
            t=T(f); q=max(0,t-t0); vv=Vector((-1.4 if k<0 else 1.1,v+(11 if k<0 else 7),4.2 if k<0 else 3.2)); p=Vector(u.pos(min(t,t0)))+loc+vv*q+Vector((0,0,-4.9*q*q))
            if p.z<.09: p.z=.09+abs(math.sin(q*13))*.10
            o.location=p; o.rotation_euler=(11*q,7*q*k,13*q); o.keyframe_insert("location",frame=f); o.keyframe_insert("rotation_euler",frame=f)
def s27c_vorbei():
    sky(); autobahn(seed=28); v=kmh(12); u=load("uber"); m=load("minicar"); d=T(S.n); hit=.20
    w=lambda t:math.exp(-max(0,t-hit)*2.6)*(t>=hit); u.drive(line(LANE[2]-.55,0,v),yaw=lambda t:-.10*w(t)*math.sin((t-hit)*15),roll=lambda t:.10*w(t)*math.cos((t-hit)*17)); m.drive(lambda t:(LANE[1]+.15,-2+v*t+58*(t-hit),0),roll=lambda t:.02*math.sin(t*31))
    rip(u,hit,v)
    if u.get("seat_driver"): p=person("uwe"); seat(p,u); p.face("panic"); seat(person("manni"),m)
    c=follow_cam(u.pos,lambda t:(-1.0,8.3,1.0),lambda t:lerp3((-1.2,-1.0,.85),(-.5,.2,.85),ease(t,.25,.7)),27,lambda t:.03+.30*w(t)); spray(m,c,58,1)
def s28_ohne_spiegel():
    sky(); autobahn(seed=29); v=kmh(12); u=load("uber"); d=T(S.n); w=lambda t:math.exp(-t*1.5); u.drive(line(LANE[2]-.55,0,v),roll=lambda t:.035*w(t)*math.cos(t*13)); x=LANE[2]-.55
    for o,k,_ in mirrors(u):
        bake(o,"location",lambda t:(x+(-1.55-.28*t if k<0 else 1.3+.2*t),v*t+2.1+k*.2+2.75*(1-math.exp(-t*2.2))-.35*t,.09+abs(math.sin(t*8+k))*.34*math.exp(-t*2.0))); bake(o,"rotation_euler",lambda t:(8*(1-math.exp(-t*2)),5*k*(1-math.exp(-t*2)),6*(1-math.exp(-t*2))))
    if u.get("seat_driver"): p=person("uwe"); seat(p,u); p.face("shocked")
    follow_cam(u.pos,lambda t:lerp3((-2.9,7.0,.85),(-2.5,6.2,.75),t/d),lambda t:(-.35,.9,.62),30,.02)
# ---------------------------------------------------------------- Hamburg, Ladepark, Koeln
def s04_hamburg():
    sky(); hamburg(); m=load("minicar"); d=T(S.n); m.drive(lambda t:(-1.35,7.4,0),yaw=lambda t:math.pi-.62,spin=lambda t:0)
    if m.get("seat_driver"): seat(person("manni"),m)
    follow_cam(lambda t:(0,0,0),lambda t:lerp3((.9,-6.6,1.9),(.8,-5.4,1.6),ease(t/d)),lambda t:(.75,8,1.75),34,.01,shift=-.09)
def s13_start():
    sky(); hamburg(); m=load("minicar"); d=T(S.n); y=lambda t:12-46*max(0,t-.42)**2
    m.drive(lambda t:(-.9+.03*math.sin(t*60),y(t),0),yaw=lambda t:math.pi+.10*math.sin(t*9)*(t<.7),pitch=lambda t:.05*ease(t,.38,.55),spin=lambda t:-.6)
    if m.get("seat_driver"): seat(person("manni"),m)
    c=follow_cam(lambda t:(0,0,0),lambda t:(.9,2.2,.45),lambda t:(-.55,12,.95),24,lambda t:.02+.16*ease(t,.3,.7),shift=-.10)
    smoke(lambda t:[(-.9+s*.72,min(12,y(max(t,0)))+1.4,.2) for s in(-1,1)],c,80,.9,2.0,vel=lambda R:(R.uniform(-1.8,1.8),R.uniform(-.6,1.6),R.uniform(.4,1.9)))
def s18_saeule():
    sky(); C,scr=ladepark(); u=load("uber"); d=T(S.n); u.drive(lambda t:(2.35,2.15-7.5*(1-ease(t,-.6,1.35)),0),pitch=lambda t:-.02*math.exp(-max(0,t-1.2)*5)*math.sin(max(0,t-1.2)*18))
    if u.get("seat_driver"): seat(person("uwe"),u)
    follow_cam(lambda t:(0,0,0),lambda t:lerp3((-3.9,-6.2,1.75),(-3.2,-4.9,1.65),ease(t/d)),lambda t:(1.7,2.4,1.25),25,.015)
def s30_ankunft():
    sky("abend"); koeln(); m=load("minicar"); d=T(S.n); q=lambda t:1-ease(t,-.75,.62)
    m.drive(lambda t:(1.95-5.5*q(t),1.2-13*q(t),0),yaw=lambda t:-.10-1.25*q(t)**.8,roll=lambda t:-.1*q(t)+.03*math.exp(-max(0,t-.6)*4)*math.sin(max(0,t-.6)*16))
    if m.get("seat_driver"): seat(person("manni"),m)
    g=person("gast")
    if g: koffer((4.95,-.55,.14),1.6); g.ink(2); g.place((4.62,-1.15,.14),1.85); g.face("shocked"); g.talk("g2")
    c=follow_cam(lambda t:(0,0,0),lambda t:lerp3((3.5,-6.4,1.65),(3.7,-5.2,1.6),ease(t/d)),lambda t:(3.35,1,1.3),26,lambda t:.02+.05*q(t))
    smoke(lambda t:[(m.pos(max(t,0))[0]+s*.7,m.pos(max(t,0))[1]-1.6,.15) for s in(-1,1)],c,46,1.0,1.5,alpha=.8,rate=lambda b:b<.55)
def s32_schiebt():
    sky("abend"); koeln(); u=load("uber"); d=T(S.n); v=.75; y=lambda t:.6+v*t; u.drive(lambda t:(1.7,y(t),0)); p=person("uwe")
    if p: p.pose("push"); hz=P.stand_height("uwe"); vor=p.root.get("push_y",.62); bake(p.root,"location",lambda t:(1.7,y(t)-2.40-vor,hz)); p.ink(1.8); p.walk(1.15); p.face("panic"); p.look(lambda t:lerp(0,.95,ease(t,1.7,2.2)),lambda t:0)
    follow_cam(lambda t:(0,.6+v*.55*t,0),lambda t:lerp3((-1.7,-7.2,1.45),(-1.5,-6.6,1.40),t/d),lambda t:(1.45,-1.6,1.05),33,.012,shift=-.10)
# ---------------------------------------------------------------- Innen: Uwe
def uwe_drive(v,seed,lane=1,y0=0):
    sky(); autobahn(seed=seed); u=load("uber"); u.drive(line(LANE[lane],y0,v),roll=lambda t:.004*math.sin(t*9)); p=person("uwe"); seat(p,u); no_mirror(u); glow(u.get('screen'),'dash1.png' if v<5 else 'dash3.png'); return u,p,T(S.n)
def s06_uwe_innen():
    u,p,d=uwe_drive(kmh(90),31); cabin(u,e=6); p.face("polite"); p.look(lambda t:.10*math.sin(t*1.3),lambda t:-2+2*math.sin(t*1.9),lambda t:4*math.sin(t*1.7)); p.blinks(.7,2.1); p.gaze(-12,-14,1.55); p.gaze(0,0,2.2)
    car_cam(u,lambda t:lerp3((.06,.62,1.17),(.0,.55,1.17),ease(t/d)),lambda t:(-.33,-.18,1.08),21)
def s08_uwe_friert():
    u,p,d=uwe_drive(kmh(75),32); q=lambda x:x-S.t0; h,r,l=q(17.75),q(19.08),q(20.10); a=cabin(u,e=9); b=cabin(u,(.45,.65,1),5,(0,.5,1.0),.25)
    bake(a.data,"energy",lambda t:9*(1 if t<l else 0)); bake(b.data,"energy",lambda t:5*(1 if t<r else 0)); sc=bpy.context.scene
    for f in frames(): sc.view_settings.exposure=.52-.85*(T(f)>=l); sc.view_settings.keyframe_insert("exposure",frame=f)
    p.face("polite"); p.face("neutral",h+.1); p.face("shocked",r+.1,amount=.6); p.face("panic",l+.05,amount=.8)
    z=lambda t:ease(t,h+.3,h+1.2); p.look(lambda t:-.35*(ease(t,h-.35,h-.1)-ease(t,h+.1,h+.4)+ease(t,r-.3,r-.08)-ease(t,r+.1,r+.4)+ease(t,l-.3,l-.08)-ease(t,l+.05,l+.3))+.035*z(t)*math.sin(t*44),lambda t:-9*(ease(t,h-.35,h-.1)-ease(t,h+.1,h+.4)+ease(t,r-.3,r-.08)-ease(t,r+.1,r+.4)+ease(t,l-.3,l-.08)-ease(t,l+.05,l+.3)),lambda t:1.5*z(t)*math.sin(t*51))
    for x in(h,r,l): p.pose("reach_radio",x,blend=6,target=(.33,.60,.36)); p.pose("drive",x+.42,blend=7)
    c=car_cam(u,lambda t:lerp3((.10,.62,1.17),(.03,.54,1.17),ease(t/d)),lambda t:(-.30,-.18,1.09),21); v=kmh(75)
    for b in(h+.95,r+.75,l+.30):                              # Atemwolken, sobald die Heizung aus ist
        puffs(lambda t:[(u.pos(max(t,0))[0]-.36,u.pos(max(t,0))[1]+.10,1.13)],14,.95,lambda R:(R.uniform(.02,.12),v+R.uniform(.10,.24),R.uniform(.01,.09)),lambda a:.012+.10*a**.7,WorldCam(c,u),puff_mat("atem",(.85,.9,.95),.5),int(b*10),.9,lambda q,b=b:b<=q<=b+.30)
def s10_gruen():
    u,p,d=uwe_drive(kmh(55),33); cabin(u,(.55,1,.62),7); p.face("polite",amount=1.25); p.talk("u1"); p.look(lambda t:.04*math.sin(t*40)*(t>1.2),lambda t:1,lambda t:5*ease(t,.1,.5)); p.blinks(1.75); p.gaze(0,2)
    car_cam(u,lambda t:lerp3((-.18,.62,1.22),(-.26,.50,1.22),ease(t/d)),lambda t:(-.37,-.18,1.20),27)
def s24a_blick():
    u,p,d=uwe_drive(kmh(12),34,2); cabin(u,e=6); p.face("neutral"); p.face("sceptical" if False else "shocked",.75,amount=.7); p.look(lambda t:-.42*ease(t,.35,.62),lambda t:7*ease(t,.35,.62)); p.gaze(-22,12,.55); p.blinks(1.05)
    l=lamp("hinten","SPOT",(0,0,0),0,(1,.88,.66),bpy.context.scene.collection,.08); l.parent=u.root; l.location=(.2,-9,1.0); l.rotation_euler=(math.pi/2,0,0); l.data.spot_size=.5; bake(l.data,"energy",lambda t:900*ease(t,.4,1.5))
    car_cam(u,lambda t:lerp3((-.05,.66,1.24),(-.12,.56,1.24),ease(t/d)),lambda t:(-.36,-.18,1.18),27)
def s27b_nein():
    u,p,d=uwe_drive(kmh(12),35,2); cabin(u,e=6); p.face("panic"); p.pose("arms_up",.14,blend=4); p.talk("u2",1.1); p.look(lambda t:.22*math.sin(t*21)*ease(t,.05,.2),lambda t:5,lambda t:6*math.sin(t*13))
    l=cabin(u,(1,.86,.60),0,(-.9,-1.6,1.25),.5); l.rotation_euler=(Vector((-.9,-1.6,1.25))-Vector((-.37,-.1,1.15))).to_track_quat("Z","Y").to_euler(); bake(l.data,"energy",lambda t:5+230*ease(t,.1,1.15)**2)
    car_cam(u,lambda t:lerp3((.02,.80,1.18),(-.08,.60,1.20),ease(t/d)),lambda t:(-.36,-.18,1.13),24,lambda t:.004+.03*ease(t,.6,1.1))
def s29b_starrt():
    u,p,d=uwe_drive(kmh(12),36,2); cabin(u,(.6,1,.7),6); p.face("neutral"); p.face("bored",1.55,amount=.8); p.look(lambda t:-.40*(1-ease(t,1.2,1.7)),lambda t:-12*(1-ease(t,1.2,1.7))); p.gaze(-14,-12); p.gaze(0,0,1.6); p.blinks(.6,2.05)
    car_cam(u,lambda t:(-.14,.60,1.21),lambda t:(-.36,-.18,1.16),26)
# ---------------------------------------------------------------- Fahrgast und Koeln
def hell(car,k):
    m=bpy.data.materials.get(car.name+"_headlight_L")
    if m: next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED").inputs["Emission Strength"].default_value=k
def koffer(loc,yaw=0):
    k=bpy.data.objects.get("gast_suitcase_root")
    if not k: return
    if loc is None: P.show("gast_suitcase_root",False); return
    k.parent=None; k.location=loc; k.rotation_euler=(0,0,yaw)
def s01_gast_ruft():
    sky("abend"); koeln(); g=person("gast"); d=T(S.n); g.place((5.0,.9,.14),2.75,"stand"); g.pose("hold_phone",target=(.20,.27,.40)); give("phone",g); g.face("angry",amount=.75); g.talk("g1",1.1); g.look(lambda t:.10*math.sin(t*3.1),lambda t:-9+4*math.sin(t*7),lambda t:5*math.sin(t*2.3)); g.blinks(1.15,1.85); g.ink(1.4)
    k=bpy.data.objects.get("gast_suitcase_root")
    if k: k.parent=None; k.location=(5.55,.72,.14); k.rotation_euler=(0,0,2.75)
    lamp("schluessel","AREA",(3.4,-1.3,2.6),42,(1,.80,.60),bpy.context.scene.collection,.9,((Vector((3.4,-1.3,2.6))-Vector((5,.9,1.4))).to_track_quat("Z","Y").to_euler()))
    follow_cam(lambda t:(0,0,0),lambda t:lerp3((4.65,-.55,1.61),(4.72,-.28,1.64),ease(t/d)),lambda t:(4.97,.9,1.50),29,.012,shift=-.06)
def s03_koeln():
    sky("abend"); koeln(); g=person("gast"); d=T(S.n); g.place((4.75,2.6,.14),2.95,"stand"); g.face("sceptical"); g.look(lambda t:-.8+1.5*ease(t,.5,1.25),lambda t:0); g.ink(3)
    k=bpy.data.objects.get("gast_suitcase_root")
    if k: k.parent=None; k.location=(5.25,2.45,.14); k.rotation_euler=(0,0,2.95)
    follow_cam(lambda t:(0,0,0),lambda t:lerp3((1.1,-6.8,1.35),(1.6,-5.2,1.30),ease(t/d)),lambda t:(3.55,5.0,2.75),24,.01,shift=-.04)
def s31_achteuro():
    sky("abend"); koeln(); m=load("minicar"); d=T(S.n); m.drive(lambda t:(1.95,1.2,0),yaw=lambda t:-.10); p=person("manni"); seat(p,m); no_mirror(m); g=person("gast"); seat(g,m,"passenger"); koffer(None); cabin(m,e=7,loc=(.05,.50,1.40)); q=m.get("taxameter_display") or m.get("taxameter")
    p.face("bored"); p.face("smile",1.35,amount=.9); p.talk("m3"); p.look(lambda t:-.62*ease(t,.0,.25)+.50*ease(t,1.45,1.7),lambda t:0,lambda t:5*ease(t,.1,.5)); p.pose("hold_phone",.05,blend=2,target=(.24,.30,.26)); p.blinks(1.1)
    g.face("shocked"); g.look(lambda t:.45,lambda t:-4); g.blinks(.8,1.9)
    car_cam(m,lambda t:(.03,.70,1.25),lambda t:(-.01,-.18,1.17),lambda t:lerp(15.6,16.8,ease(t/d)),shift=-.07)
# ---------------------------------------------------------------- Innen: Manni
def manni_in(v=None,seed=41,lane=0,ort=None,mood="day"):
    if ort=="hamburg": sky(); hamburg()
    else: sky(); autobahn(seed=seed)
    m=load("minicar"); d=T(S.n)
    if v is None: m.drive(lambda t:(-1.35,7.4,0),yaw=lambda t:math.pi-.62,spin=lambda t:0)
    else: m.drive(line(LANE[lane],0,v),roll=lambda t:.006*math.sin(t*19),pitch=lambda t:.004*math.sin(t*23))
    p=person("manni"); seat(p,m); no_mirror(m); return m,p,d
def s02_manni_funk():
    m,p,d=manni_in(ort="hamburg"); cabin(m,e=7); give("cb_handset",p); p.pose("hold_phone",target=(.17,.25,.545)); p.face("bored"); p.talk("m1"); p.look(lambda t:-.10+.05*math.sin(t*2),lambda t:-3,lambda t:4*ease(t,.2,.6)); p.blinks(1.75); p.gaze(-6,-2)
    car_cam(m,lambda t:lerp3((-.02,.66,1.33),(-.08,.54,1.33),ease(t/d)),lambda t:(-.35,-.18,1.25),25)
def s11_kaffee():
    m,p,d=manni_in(ort="hamburg"); cabin(m,e=7); give("thermos",p); p.face("bored"); p.pose("drink",tilt=0); p.pose("drink",.55,blend=5,tilt=48); p.pose("drink",1.35,blend=2,tilt=62); p.pose("hold_phone",1.85,blend=5,target=(.26,.30,.22)); p.face("smile",1.95,amount=.7)
    p.look(lambda t:0,lambda t:22*(ease(t,.3,.6)-ease(t,1.55,1.85))); p.blinks(.75,2.1)
    car_cam(m,lambda t:lerp3((.04,.64,1.32),(-.02,.56,1.32),ease(t/d)),lambda t:(-.35,-.18,1.24),24)
def kassette(b):
    """Gleiches Bild fuer beide Seiten: Kassette gross vorn, Manni dahinter. b: erst A zeigen, dann auf B drehen."""
    m,p,d=manni_in(**(dict(v=kmh(14),seed=26,lane=1) if b else dict(ort="hamburg"))); cabin(m,(1,.52,.40) if b else (1,.80,.62),8); h=(-.004,.0,.046); o=give("cassette",p,loc=h,rot=(0,0,180)); p.pose("hold_phone",target=(.15,.42,.40)); p.face("bored"); p.look(lambda t:-.12,lambda t:-6); p.gaze(-8,-6); p.blinks(.45)
    q=lambda x:x-S.t0; x0=o.rotation_euler[2]
    if b: k0,k1=q(64.05),q(64.85); bake(o,"rotation_euler",lambda t:x0+math.pi*ease(t,k0,k1),2); p.face("smile",k1+.15,amount=1.0); raus=d-.55
    else: p.face("smile",.9,amount=.5); raus=d-.62
    p.pose("reach_radio",raus+.42,blend=max(3,round(.36*S.auth)),target=(.36,.55,.30)); return m,p,d,o
def kass_cam(m,p,o,d):
    bpy.context.scene.frame_set(0); bpy.context.view_layer.update(); W=m.root.matrix_world.inverted(); c=W@o.matrix_world.translation; e=W@bpy.data.objects["manni_head"].matrix_world.translation+Vector((0,.08,.18)); r=(c-e).normalized(); a=c+r*.205+Vector((.012,0,.0))
    car_cam(m,lambda t:tuple(a+r*.03*(1-ease(t/d))),lambda t:tuple(c+Vector((-.012,0,.030))),30,.002,dof=.25,fstop=7,shift=-.13)
def s12_kassette_a(): m,p,d,o=kassette(False); kass_cam(m,p,o,d)
def s26_kassette_b(): m,p,d,o=kassette(True); kass_cam(m,p,o,d)
def s17_ice_innen():
    sky(); autobahn(seed=17); no_trees(); gleis(); v=kmh(500); vi=v-9; r=ice(5); m=load("minicar"); d=T(S.n); x=LANE[2]; y0=-560; bake(r,"location",lambda t:(17.5,y0+40+(vi-v)*t+v*t,.35)); m.drive(line(x,y0,v),roll=lambda t:.008*math.sin(t*21)); p=person("manni"); seat(p,m); no_mirror(m); cabin(m,e=6,loc=(-.55,.45,1.25))
    j=40.45-S.t0; p.face("bored"); p.look(lambda t:1.12*ease(t,j-.1,j+.25),lambda t:0,lambda t:4*ease(t,j,j+.3)); p.gaze(14,0,j-.1); p.gaze(0,0,j+.35); p.face("smile",j+.5,amount=1.0); p.blinks(.8,2.0)
    w=m.get("glass_side")
    follow_cam(m.pos,lambda t:lerp3((-2.30,.80,1.30),(-1.95,.66,1.30),ease(t/d)),lambda t:(-.32,-.02,1.20),36,.02,shift=-.09)
def s25_schrott():
    m,p,d=manni_in(kmh(14),25,1); cabin(m,e=6); p.face("bored"); p.talk("m2"); p.look(lambda t:-.16+.34*math.sin(max(0,min(1,(t-1.6)/.12))*math.pi*0)+.05*math.sin(t*2),lambda t:-2-3*ease(t,.2,.5),lambda t:-4*ease(t,.2,.6)); p.blinks(1.75)
    car_cam(m,lambda t:lerp3((.0,.66,1.30),(-.10,.50,1.31),ease(t/d)),lambda t:(-.35,-.18,1.24),26)
# ---------------------------------------------------------------- Ladesaeule kaputt
def s20_defekt():
    sky(); C,scr=ladepark(); u=load("uber"); d=T(S.n); u.drive(lambda t:(.4,3.2,0),yaw=lambda t:.0,spin=lambda t:0); k=48.0-S.t0-.75; glow(scr,"saeule_aus.png",2.2); p=person("uwe"); p.place((2.02,5.05,0),2.55,"stand"); p.ink(1.6); p.pose("arms_up",k+.25,blend=2); p.face("polite"); p.face("shocked",k+.12,blend=2)
    p.look(lambda t:-.55*(1-ease(t,k+.5,k+.8)),lambda t:4)
    lamp("schluessel","AREA",(1.6,2.6,2.7),60,(.85,.95,1),bpy.context.scene.collection,.9,((Vector((1.6,2.6,2.7))-Vector((2.4,5.3,1.4))).to_track_quat("Z","Y").to_euler()))
    sparks((3.0,5.70,2.0),[k,k+.18,k+.55,k+1.0],34,20,direction=(0,-1.2,.5)); l=lamp("blitz","POINT",(3.0,5.35,2.0),0,(1,.72,.35),bpy.context.scene.collection,.1); bake(l.data,"energy",lambda t:130*max([math.exp(-(t-z)*16) if t>=z else 0 for z in(k,k+.18,k+.55,k+1.0)]))
    c=follow_cam(lambda t:(0,0,0),lambda t:lerp3((2.40,2.30,1.55),(2.48,2.78,1.55),ease(t/d)),lambda t:(2.52,5.4,1.42),25,lambda t:.01+.05*ease(t,k-.02,k)*math.exp(-max(0,t-k)*3),shift=-.05); smoke(lambda t:[(3.0,5.72,2.1)],c,30,1.3,.75,alpha=.9,vel=lambda R:(R.uniform(-.25,.25),R.uniform(-.3,0),R.uniform(.5,1.0)),rate=lambda b:b>k)
# ---------------------------------------------------------------- Standbilder
def still_dash(name,v,dark=False,write=False):
    u,p,d=uwe_drive(v,39,2); kopf_weg("uwe")
    s=u.get("screen"); glow(s,"schwarz.png",0.2); l=cabin(u,(.45,.65,1) if dark else (1,.86,.70),16 if dark else 60,(-.05,-.35,1.22),.5); l.rotation_euler=(Vector((-.05,-.35,1.22))-Vector((0,.7,.60))).to_track_quat('Z','Y').to_euler(); [setattr(cabin(u,(.35,.6,1) if dark else (1,.9,.8),e,p,.25),'rotation_euler',(Vector(p)-Vector(z)).to_track_quat('Z','Y').to_euler()) for e,p,z in ((9 if dark else 26,(.05,.05,.95),(0,.5,.55)),)]; p.pose("drive"); front_cam(s,540,742,1000,24,"screen" if write else None,u)
def dash_hell(): still_dash("hell",kmh(75),False,True)
def dash_dunkel(): still_dash("dunkel",kmh(12),True)
def phone():
    sky(); ladepark(); p=person("uwe"); p.place((2.02,5.05,0),2.55,"stand"); p.pose("hold_phone",target=(.16,.36,.42)); o=give("phone",p); kopf_weg("uwe")
    c=front_cam(bpy.data.objects["phone_screen"],540,670,500,38,"phone"); glow(bpy.data.objects["phone_screen"],os.environ.get("HANDY","schwarz.png"),1.0); c.data.dof.use_dof=True; c.data.dof.focus_distance=quad(bpy.data.objects["phone_screen"])[4]*38/36/(500/1920); c.data.dof.aperture_fstop=4
def ende_manni():
    m,p,d=manni_in(kmh(120),43,1); cabin(m,e=8); p.face("smile"); p.look(lambda t:-.18,lambda t:2,lambda t:5); p.gaze(-4,0); car_cam(m,lambda t:(-.12,.56,1.36),lambda t:(-.33,-.18,1.30),30)
def ende_uwe():
    u,p,d=uwe_drive(kmh(12),44,2); cabin(u,(.75,.88,1),7); p.face("panic",amount=.9); p.look(lambda t:-.18,lambda t:0,lambda t:-6); p.gaze(-4,2); car_cam(u,lambda t:(-.14,.54,1.24),lambda t:(-.35,-.18,1.18),30,shift=.02)
SHOT_FN={k:v for k,v in globals().items() if (k[:1]=="s" and k[1:3].isdigit() or k in("dash_hell","dash_dunkel","phone","ende_manni","ende_uwe")) and callable(v)}
HALF={"ende_manni","ende_uwe"}                   # Querformat 1080x960
def order(n,fps,stufe):
    """Stufe 0: Kontrollbilder, 1: jedes zweite Bild (15 pro Sekunde), 2: alle."""
    k=fps//15
    return [f for f in range(n) if (f%(6*k)==0 or f==n-1 if stufe==0 else f%k==0 if stufe==1 else True)]
def main():
    a=argparse.ArgumentParser(); a.add_argument("id"); a.add_argument("--probe"); a.add_argument("--w",type=int,default=576); a.add_argument("--spp",type=int,default=8); a.add_argument("--stufe",type=int,default=2); a.add_argument("--threads",type=int,default=4); a.add_argument("--out",default="/tmp/claude-0/s/771202273759/scratchpad/render"); a=a.parse_args()
    _,t0,t1,fps=SH.get(a.id) or (a.id,0,.1,0); S.fps=fps or 30; S.t0=t0; S.auth=15 if a.id in story.RUHIG else S.fps; S.n=max(1,round((t1-t0)*S.auth)*(S.fps//S.auth)) if fps else 1
    q=time.time(); SHOT_FN[a.id](); settings(a.w,round(a.w*8/9 if a.id in HALF else a.w*16/9),a.spp,True,a.threads); sc=bpy.context.scene; sc.render.fps=S.fps; sc.render.motion_blur_shutter=.5*S.fps/S.auth; b=time.time()-q; os.makedirs(a.out,exist_ok=True)
    if a.probe:
        for p in a.probe.split(","):
            f=round(float(p)*(S.n-1)); sc.frame_set(f); sc.render.filepath=f"{a.out}/{a.id}_{p}.png"; q=time.time(); bpy.ops.render.render(write_still=True); print(f"{a.id} Aufbau {b:.1f}s Bild {time.time()-q:.1f}s",flush=True)
        return
    d=f"{a.out}/{a.id}"; os.makedirs(d,exist_ok=True)
    ende=float(os.environ.get("RENDER_ENDE","inf"))
    for f in order(story.bilder(a.id),fps,a.stufe):
        if time.time()>ende: return
        fp=f"{d}/{f:04d}.png"
        if os.path.exists(fp): continue
        sc.frame_set(f); sc.render.filepath=fp+".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(fp+".tmp.png",fp)
    print("fertig",a.id,S.n,flush=True)
if __name__=="__main__": main()
