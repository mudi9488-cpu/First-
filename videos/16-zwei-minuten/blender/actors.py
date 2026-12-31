"""Figuren in die Einstellungen setzen: Platz, Blick, Mimik, Lippen nach der echten Tonspur, Gehen."""
import bpy, os, sys, math, subprocess, random
import numpy as np
from mathutils import Vector
from kit import *
import pose as P
import story
FALL="/tmp/claude-0/s/771202273759/scratchpad/chartest"
def _append(path,names):
    with bpy.data.libraries.load(path,link=False) as (a,b): b.collections=[c for c in a.collections if c in names]
    for c in b.collections: bpy.context.scene.collection.children.link(c)
    return b.collections
def props():
    if bpy.data.collections.get("props"): return
    p=os.path.join(HERE,"characters.blend"); _append(p if os.path.exists(p) else FALL+"/props.blend",["props"])
    for n in("cassette","thermos","phone","cb_handset"): P.show(n,False)
def person(name):
    p=os.path.join(HERE,"characters.blend")
    if not os.path.exists(p): p=f"{FALL}/{name}.blend"
    if not os.path.exists(p): return None
    if not bpy.data.collections.get(name): _append(p,[name])
    return Person(name)
_env={}
def envelope(src):
    if src not in _env:
        r=subprocess.run(["ffmpeg","-v","error","-i",os.path.join(HERE,"..","assets","source",src),"-ac","1","-ar","8000","-f","f32le","-"],capture_output=True); x=np.abs(np.frombuffer(r.stdout,np.float32)); k=240; e=np.convolve(x,np.ones(k)/k,"same"); _env[src]=e/np.percentile(e[e>e.max()*.1],92)
    return _env[src]
class Person:
    def __init__(s,n): s.n=n; s.root=bpy.data.objects[n+"_root"]; s.wheel=None; s.R=random.Random(sum(map(ord,n)))
    def fr(s,t): return None if t is None else round(t*S.auth)*(S.fps//S.auth)
    def place(s,loc,yaw=0,pose="stand"):
        P.set_pose(s.n,pose); z=P.stand_height(s.n) if s.n!="oma" else 0; s.root.location=Vector(loc)+Vector((0,0,z)); s.root.rotation_euler=(0,0,yaw); return s
    def pose(s,p,t=None,blend=8,**k):
        if s.wheel: k.setdefault("wheel",s.wheel)
        P.set_pose(s.n,p,frame=s.fr(t),blend=blend*(S.fps//S.auth),**k); return s
    def face(s,e,t=None,blend=4,amount=1.0): P.set_face(s.n,e,frame=s.fr(t),blend=blend*(S.fps//S.auth),amount=amount); return s
    def gaze(s,y,p,t=None,blend=2): P.set_gaze(s.n,y,p,frame=s.fr(t),blend=blend*(S.fps//S.auth)); return s
    def look(s,yaw,pitch,roll=None,eyes=.3):
        """yaw(t), pitch(t) in RAD-freien Einheiten: yaw in Radiant (Kompatibilitaet), pitch in Grad."""
        for f in frames(): t=T(f); P.look_at_angle(s.n,math.degrees(yaw(t)),pitch(t),frame=f,roll=roll(t) if roll else None,eyes=eyes,blend=0)
        return s
    def blinks(s,*ts):
        for t in ts: P.blink(s.n,s.fr(t),length=8 if S.auth==15 else max(3,round(S.fps*.17)))
        return s
    def talk(s,lid,amp=1.0):
        """Mund nach Lautstaerke der Aufnahme, Form nach dem Vokal im Wort."""
        L=next(l for l in story.LINES if l[0]==lid); _,src,a,b,t0,W=L; e=envelope(src); off=t0-S.t0
        for f in frames():
            ts=T(f)-off+a; w=next((q for q in W if q[1]-.03<=ts<=q[2]+.03),None); v="a"; o=0
            if w and a<=ts<=b:
                o=float(np.clip(e[min(len(e)-1,int(ts*8000))],0,1.15))**.75*.9; vs=[c for c in w[0].lower() if c in "aeiouäöü"] or ["a"]; c=vs[min(len(vs)-1,int((ts-w[1])/(max(.01,w[2]-w[1]))*len(vs)))]; v={"a":"a","ä":"a","e":"e","i":"e"}.get(c,"o")
            P.set_mouth(s.n,o*amp,frame=f,viseme=v)
        return s
    def walk(s,hz,phase0=0):
        for f in frames(): P.walk(s.n,phase0+hz*T(f)+1,frame=f)
        return s
    def lamp(s,fn):
        m=bpy.data.materials["oma_lamp"]; n=next(n for n in m.node_tree.nodes if n.type in("BSDF_PRINCIPLED","EMISSION")); so=n.inputs["Emission Strength"] if n.type=="BSDF_PRINCIPLED" else n.inputs["Strength"]; bake_input(so,fn)
    def ink(s,k): P.set_outline(s.n,k); return s
def seat(p,car,who="driver",ink=1.0):
    if p is None: return
    bpy.context.view_layer.update(); h=car.get("seat_"+who); w=car.get("steeringwheel"); inv=car.root.matrix_world.inverted(); hp=inv@h.matrix_world.translation; p.root.parent=car.root; p.root.matrix_parent_inverse.identity(); p.root.location=hp; p.root.rotation_euler=(0,0,0)
    if w and who=="driver":
        q=inv@w.matrix_world.translation-hp; n=(inv.to_3x3()@w.matrix_world.to_3x3()); d=max(w.dimensions)
        p.wheel=dict(diameter=d-.03,forward=q.y,up=q.z,offset=(q.x,0,0)); P.set_pose(p.n,"drive",wheel=p.wheel)
    else: P.set_pose(p.n,"sit" if who!="driver" else "drive")
    P.set_face(p.n,"default"); P.set_outline(p.n,ink); return p
def no_mirror(car):
    for s in('mirror_inner','mirror_glass'):
        o=car.get(s)
        if o: o.hide_render=True
def cabin(car,colr=(1,.80,.62),e=5,loc=(0,.45,1.28),size=.35):
    """Weiches Innenlicht, haengt am Auto."""
    l=lamp("innen","AREA",(0,0,0),e,colr,bpy.context.scene.collection,size); l.parent=car.root; l.location=loc; l.rotation_euler=(Vector(loc)-Vector((loc[0]*.2-.3,-.25,1.15))).to_track_quat("Z","Y").to_euler(); l.visible_glossy=False; l.visible_camera=False; return l
def give(prop,p,side="R",loc=None,rot=(0,0,0),t=None):
    props(); o=bpy.data.objects[prop]; P.show(prop,True); return P.give(prop,p.n,side,loc=tuple(o.get("hold",(0,0,0))) if loc is None else loc,rot=rot)
def quad(o):
    """Eckpunkte, Mitte, Normale (zur Vorderseite) und Hochachse einer Bildschirmflaeche in Weltkoordinaten."""
    bpy.context.view_layer.update(); me=o.data; M=o.matrix_world; f=max(me.polygons,key=lambda q:q.area); n=(M.to_3x3()@f.normal).normalized(); V=[M@me.vertices[i].co for i in range(len(me.vertices))]; uv=me.uv_layers.active.data
    L=list(f.loop_indices); a=max(L,key=lambda i:uv[i].uv[1]-uv[i].uv[0]*.01); b=min(L,key=lambda i:(uv[i].uv[1]+abs(uv[i].uv[0]-uv[a].uv[0]))); up=(M@me.vertices[me.loops[a].vertex_index].co-M@me.vertices[me.loops[b].vertex_index].co).normalized()
    up=(up-n*up.dot(n)).normalized(); r=up.cross(n).normalized(); c=sum(V,Vector())/len(V); w=max((v-c).dot(r) for v in V)-min((v-c).dot(r) for v in V); h=max((v-c).dot(up) for v in V)-min((v-c).dot(up) for v in V); return c,n,up,r,w,h
def front_cam(o,cx,cy,width,lens=35,name=None,car=None):
    """Kamera genau senkrecht vor der Bildflaeche, sodass sie im 1080x1920-Bild bei (cx,cy) mit dieser Breite liegt. Schreibt die Lage nach rects.json."""
    from mathutils import Matrix
    bpy.context.scene.frame_set(0); c,n,up,r,w,h=quad(o); d=w*lens/36/(width/1920); cam=camera((0,0,0),(0,1,0),lens); cam.matrix_world=Matrix((( r.x,up.x,n.x,0),(r.y,up.y,n.y,0),(r.z,up.z,n.z,0),(0,0,0,1))); cam.location=c+n*d; cam.data.shift_x=(540-cx)/1920; cam.data.shift_y=(cy-960)/1920
    if car: cam.parent=car.root; cam.matrix_parent_inverse=car.root.matrix_world.inverted()
    if name:
        import json; p=os.path.join(HERE,"..","assets","img","rects.json"); R=json.load(open(p)) if os.path.exists(p) else {}; hh=width*h/w; R[name]=[round(cx-width/2,1),round(cy-hh/2,1),round(width,1),round(hh,1)]; json.dump(R,open(p,"w"))
    return cam
def glow(o,png,s=1.5): screen_tex(o,os.path.join(HERE,"screens",png),s)
def kopf_weg(n):
    """Kopf ausblenden, wenn die Kamera mit den Augen der Figur schaut."""
    h=bpy.data.objects[n+"_head"]
    for o in [h,*h.children_recursive,bpy.data.objects.get(n+"_neck")]:
        if o: o.hide_render=True
class WorldCam:
    """Kamera im fahrenden Auto fuer die Wolken: liefert die Weltposition je Bild."""
    def __init__(s,c,car): s.c,s.car,s.name=c,car,"welt_"+c.name
