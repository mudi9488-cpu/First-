"""Werkzeug fuer die Einstellungen: Autos laden, Bewegung je Bild festschreiben, Gischt, Rauch, Funken, Kamera."""
import bpy, math, random, os, sys
from mathutils import Vector, Euler, noise
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from world import *
from sets import *
KMH=1/3.6
bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
class S: fps=30; auth=30; n=30; t0=0.0                       # laufende Einstellung
def T(f): return f/S.fps
def ease(x,a=0,b=1):
    x=max(0,min(1,(x-a)/(b-a))) if b!=a else float(x>=a); return x*x*(3-2*x)
def lerp(a,b,x): return a+(b-a)*x
def lerp3(a,b,x): return tuple(p+(q-p)*x for p,q in zip(a,b))
def frames(): return range(-1,S.n+2)
def bake(o,prop,fn,idx=None):
    """fn(t in Sekunden) -> Wert, fuer jedes Bild ein Schluessel (linear)."""
    for f in frames():
        v=fn(T(f))
        if idx is None: setattr(o,prop,v)
        else: getattr(o,prop)[idx]=v
        o.keyframe_insert(prop,index=-1 if idx is None else idx,frame=f)
def bake_input(sock,fn):
    for f in frames(): sock.default_value=fn(T(f)); sock.keyframe_insert("default_value",frame=f)
def empty(name,c=None):
    o=bpy.data.objects.new(name,None); (c or bpy.context.scene.collection).objects.link(o); return o
class Car:
    def __init__(s,name,root,wheels): s.name,s.root,s.wheels=name,root,wheels
    def get(s,suffix): return bpy.data.objects.get(f"{s.name}_{suffix}")
    def drive(s,pos,yaw=lambda t:0,roll=lambda t:0,pitch=lambda t:0,spin=None):
        """pos(t)->(x,y,z). Raeder drehen passend, bei hohem Tempo begrenzt, damit die Unschaerfe sauber bleibt."""
        s.pos=pos; bake(s.root,"location",pos); bake(s.root,"rotation_euler",lambda t:(pitch(t),roll(t),yaw(t)))
        a=[];ang=0
        for f in frames():
            if f>-1:
                d=(Vector(pos(T(f)))-Vector(pos(T(f-1)))).length*(1 if pos(T(f))[1]>=pos(T(f-1))[1]-1e-6 else -1); w=d/.33 if spin is None else spin(T(f)); ang-=max(-.62,min(.62,w))
            a.append(ang)
        for w in s.wheels:
            for f,v in zip(frames(),a): w.rotation_euler[0]=v; w.keyframe_insert("rotation_euler",index=0,frame=f)
def warm(n,hue=.482):
    """Gelb etwas Richtung Orange drehen, sonst wirkt es unter dem tuerkisen Himmel gruenlich."""
    nt=bpy.data.materials[n].node_tree; p=next(q for q in nt.nodes if q.type=="BSDF_PRINCIPLED"); s=p.inputs["Base Color"]
    if s.is_linked: q=s.links[0].from_socket; h=nt.nodes.new("ShaderNodeHueSaturation"); h.inputs["Hue"].default_value=hue; nt.links.new(q,h.inputs["Color"]); nt.links.new(h.outputs[0],s)
def load(name):
    """Holt die Sammlung aus <name>.blend, sonst ein Platzhalter mit den richtigen Massen."""
    p=os.path.join(HERE,name+".blend")
    if not os.path.exists(p): p=f"/tmp/claude-0/s/771202273759/scratchpad/work/{name}_wip.blend"      # Zwischenstand
    if os.path.exists(p):
        with bpy.data.libraries.load(p,link=False) as (src,dst): dst.collections=[c for c in src.collections if c==name]
        c=dst.collections[0]; bpy.context.scene.collection.children.link(c); root=bpy.data.objects[name+"_root"]
        if name=="minicar": warm("minicar_paint")
        return Car(name,root,[o for o in c.all_objects if o.name.startswith(name+"_wheel_")])
    c=col(name); root=empty(name+"_root",c); L,W,Hh,cl={"uber":(4.78,1.86,1.44,(.01,.01,.012)),"minicar":(4.32,1.74,1.66,(.85,.50,.02)),"sport":(4.4,1.8,1.3,(.5,.5,.52))}[name]
    m=mat(name+"_ph",cl,.15); 
    for q in(box("k1",-W/2,W/2,-L/2,L/2,.28,.92,m,c),box("k2",-W/2+.12,W/2-.12,-L/2+.1,L/2-1.3,.92,Hh,mat("ph_glas",(.05,.07,.09),.05),c),box("li",.45,.8,L/2-.02,L/2+.03,.55,.72,mat("ph_li",(1,.95,.8),.3,emit=25),c)): q.parent=root
    ws=[]
    for a,x in(("L",-W/2+.12),("R",W/2-.12)):
        for b,y in(("F",1.35),("R",-1.35)):
            w=cyl(f"{name}_wheel_{b}{a}",0,0,-.1,.1,.33,.33,mat("schwarz",(.012,)*3,.5),c,24); w.data.transform(Euler((0,math.pi/2,0)).to_matrix().to_4x4()); w.location=(x,y,.33); w.parent=root; ws.append(w)
    return Car(name,root,ws)
def follow_cam(ref,off,look,lens=28,shake=.0,dof=None,fstop=2.8,roll=None,seed=0,shift=-.13):
    """Kamera relativ zum Bezugspunkt ref(t); off(t), look(t) sind Versatz und Blickpunkt relativ dazu."""
    o=camera((0,0,0),(0,1,0),lens if not callable(lens) else lens(0),dof if not callable(dof) else dof(0),fstop); o.data.shift_y=shift
    def nz(t,k): return noise.noise(Vector((t*7.3+k*17.1+seed,k*3.7,seed*1.3)))
    for f in frames():
        t=T(f); r=Vector(ref(t)); sh=shake(t) if callable(shake) else shake
        p=r+Vector(off(t))+Vector((nz(t,0),nz(t,1),nz(t,2)))*sh*.35; q=r+Vector(look(t))+Vector((nz(t,3),nz(t,4),nz(t,5)))*sh
        o.location=p; e=(q-p).to_track_quat("-Z","Y").to_euler()
        if roll: e=(( (q-p).to_track_quat("-Z","Y")) @ Euler((0,0,roll(t))).to_quaternion()).to_euler()
        if f>-1: e.make_compatible(last)
        last=e.copy(); o.rotation_euler=e; o.keyframe_insert("location",frame=f); o.keyframe_insert("rotation_euler",frame=f)
        if callable(lens): o.data.lens=lens(t); o.data.keyframe_insert("lens",frame=f)
        if callable(dof): o.data.dof.focus_distance=dof(t); o.data.dof.keyframe_insert("focus_distance",frame=f)
    return o
def car_cam(car,off,look,lens=26,shake=.004,shift=-.11,dof=None,fstop=2.8,seed=0,clip=.02):
    """Kamera fest im Auto (Autokoordinaten), macht dessen Bewegung mit."""
    o=follow_cam(lambda t:(0,0,0),off,look,lens,shake,dof,fstop,seed=seed,shift=shift); o.parent=car.root; o.data.clip_start=clip; return o
def puff_mat(name,colr,dens,emit=0):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; N.clear(); out=N.new("ShaderNodeOutputMaterial"); mx=N.new("ShaderNodeMixShader"); tr=N.new("ShaderNodeBsdfTransparent"); di=N.new("ShaderNodeBsdfDiffuse"); tl=N.new("ShaderNodeBsdfTranslucent"); ad=N.new("ShaderNodeMixShader"); di.inputs[0].default_value=tl.inputs[0].default_value=(*colr,1); L.new(di.outputs[0],ad.inputs[1]); L.new(tl.outputs[0],ad.inputs[2]); em=N.new("ShaderNodeEmission"); em.inputs[0].default_value=(colr[0]*1.0,colr[1]*.93,colr[2]*.90,1); em.inputs[1].default_value=.42; gm=N.new("ShaderNodeAddShader"); L.new(ad.outputs[0],gm.inputs[0]); L.new(em.outputs[0],gm.inputs[1])
    tc=N.new("ShaderNodeTexCoord"); oi=N.new("ShaderNodeObjectInfo"); ln=N.new("ShaderNodeVectorMath"); ln.operation="LENGTH"; L.new(tc.outputs["Object"],ln.inputs[0])
    fall=N.new("ShaderNodeMapRange"); fall.interpolation_type="SMOOTHSTEP"; fall.inputs[1].default_value=1.0; fall.inputs[2].default_value=.1; L.new(ln.outputs["Value"],fall.inputs[0])
    no=N.new("ShaderNodeTexNoise"); no.noise_dimensions="4D"; no.inputs["Scale"].default_value=1.9; no.inputs["Detail"].default_value=5; L.new(tc.outputs["Object"],no.inputs["Vector"]); mu=N.new("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.inputs[1].default_value=91; L.new(oi.outputs["Random"],mu.inputs[0]); L.new(mu.outputs[0],no.inputs["W"])
    nr=N.new("ShaderNodeMapRange"); nr.inputs[1].default_value=.34; nr.inputs[2].default_value=.72; L.new(no.outputs[0],nr.inputs[0]); a=N.new("ShaderNodeMath"); a.operation="MULTIPLY"; L.new(fall.outputs[0],a.inputs[0]); L.new(nr.outputs[0],a.inputs[1]); b=N.new("ShaderNodeMath"); b.operation="MULTIPLY"; L.new(a.outputs[0],b.inputs[0]); L.new(oi.outputs["Alpha"],b.inputs[1]); c=N.new("ShaderNodeMath"); c.operation="MULTIPLY"; c.inputs[1].default_value=dens; L.new(b.outputs[0],c.inputs[0])
    L.new(c.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(gm.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0]); return m
def puffs(emit,n,life,vel,size,cam,m,seed=1,alpha=1.0,rate=None):
    """Weiche Wolken: emit(t)->Liste von Startpunkten, vel(R)->Weg pro Sekunde, size(a)->Radius ueber das Alter. Immer zur Kamera gedreht."""
    R=random.Random(seed); C=bpy.data.collections.get("wolken") or col("wolken"); me=bpy.data.meshes.new("wolke"); me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]); me.materials.append(m)
    dur=T(S.n)+life
    for i in range(n):
        o=bpy.data.objects.new("wolke",me); C.objects.link(o); o.visible_shadow=False; o.visible_glossy=False; birth=-life+dur*i/n+R.uniform(0,dur/n); pts=emit(max(birth,-1/S.auth) if birth>-1/S.auth else birth); p0=Vector(R.choice(pts)); v=Vector(vel(R)); rz=R.uniform(0,6.28); vr=R.uniform(-1.5,1.5); k=R.uniform(.7,1.3)
        for f in frames():
            t=T(f); a=(t-birth)/life; on=0<=a<=1 and (rate is None or rate(birth))
            o.location=p0+v*max(0,t-birth); s=size(max(0,min(1,a)))*k if on else 0; o.scale=(s,s,s); o.color=(1,1,1,alpha*min(1,a*6)*(1-a)**1.2 if on else 0)
            cam_l=CAMP(f,cam); o.rotation_euler=((cam_l-o.location).to_track_quat("Z","Y") @ Euler((0,0,rz+vr*t)).to_quaternion()).to_euler()
            for pr in("location","scale","rotation_euler","color"): o.keyframe_insert(pr,frame=f)
def fcurves(o):
    ad=o.animation_data; a=ad.action
    try: return a.fcurves
    except AttributeError: return a.layers[0].strips[0].channelbag(ad.action_slot).fcurves
def CAMP(f,cam):
    if not hasattr(cam,"_p") and "_pc" not in globals(): globals()["_pc"]={}
    pc=globals()["_pc"]; k=(cam.name,f)
    if k not in pc and hasattr(cam,'car'):
        q=CAMP(f,cam.c); pc[k]=Vector(cam.car.pos(T(f)))+q
    if k not in pc:
        fc=[c for c in fcurves(cam) if c.data_path=="location"]; pc[k]=Vector([c.evaluate(f) for c in sorted(fc,key=lambda c:c.array_index)])
    return pc[k]
def spray(car,cam,v,strength=1.0,seed=1):
    """Gischt hinter den Hinterraedern. v in m/s."""
    m=puff_mat("gischt",(.80,.79,.80),.62)
    def em(t): x,y,z=car.pos(t); return [(x+s*.72,y-1.75,.22) for s in(-1,1)]+[(x+s*.35,y-2.3,.25) for s in(-1,1)]
    puffs(em,int(26*min(3.2,T(S.n)+.45)),.42,lambda R:(R.uniform(-.8,.8),v*R.uniform(.55,.86),R.uniform(.5,1.9)),lambda a:.18+1.0*a**.7,cam,m,seed,strength)
def smoke(emit,cam,n=60,life=1.1,size=1.7,seed=2,alpha=1.0,vel=None,dens=.55,colr=(.72,.70,.68),rate=None):
    puffs(emit,n,life,vel or (lambda R:(R.uniform(-.9,.9),R.uniform(-2.2,-.4),R.uniform(.4,1.3))),lambda a:.25+size*a**.6,cam,puff_mat("rauch%.2f"%dens,colr,dens),seed,alpha,rate)
def halo(car,matname,cam,size,strength=9,colr=(1,.80,.50)):
    """Lichtschein um einen Scheinwerfer, immer zur Kamera gedreht; size(abstand)->Radius. Rein additiv, verdeckt also nichts."""
    pts=[]
    bpy.context.view_layer.update(); inv=car.root.matrix_world.inverted()
    for o in car.root.children_recursive:
        if o.type!="MESH": continue
        ids=[i for i,s in enumerate(o.material_slots) if s.material and s.material.name==matname]
        for p in o.data.polygons:
            if p.material_index in ids: pts.append(inv@o.matrix_world@p.center)
    y=max(p.y for p in pts); vorn=[p for p in pts if p.y>y-.25]; c0=sum(vorn,Vector())/len(vorn); c0.y=y+.12
    m=bpy.data.materials.new("schein"); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    tc=N("ShaderNodeTexCoord"); ln=N("ShaderNodeVectorMath"); ln.operation="LENGTH"; L(tc.outputs["Object"],ln.inputs[0])
    mr=N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=0; mr.inputs["From Max"].default_value=1; mr.inputs["To Min"].default_value=1; mr.inputs["To Max"].default_value=0; L(ln.outputs["Value"],mr.inputs["Value"])
    pw=N("ShaderNodeMath"); pw.operation="POWER"; pw.inputs[1].default_value=3.2; L(mr.outputs[0],pw.inputs[0]); mu=N("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.inputs[1].default_value=strength; L(pw.outputs[0],mu.inputs[0])
    em=N("ShaderNodeEmission"); em.inputs[0].default_value=(*colr,1); L(mu.outputs[0],em.inputs[1]); ad=N("ShaderNodeAddShader"); tr=N("ShaderNodeBsdfTransparent"); L(em.outputs[0],ad.inputs[0]); L(tr.outputs[0],ad.inputs[1]); ou=N("ShaderNodeOutputMaterial"); L(ad.outputs[0],ou.inputs[0])
    me=bpy.data.meshes.new("schein"); me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]); me.materials.append(m); o=bpy.data.objects.new("schein",me); (bpy.data.collections.get("wolken") or col("wolken")).objects.link(o); o.visible_shadow=False; o.visible_diffuse=False
    for f in frames():
        q=CAMP(f,cam); p=Vector(car.pos(T(f)))+c0; o.location=p; o.rotation_euler=(q-p).to_track_quat("Z","Y").to_euler(); s=size((q-p).length); o.scale=(s,s,s)
        for pr in("location","scale","rotation_euler"): o.keyframe_insert(pr,frame=f)
def sparks(origin,times,n=26,seed=3,colr=(1,.62,.18),e=60,direction=(0,-1,.6)):
    R=random.Random(seed); m=mat("funken",colr,.4,emit=e); C=bpy.data.collections.get("funken") or col("funken"); me=mesh("funke0",[(0,0,.011),(.011,0,0),(0,.011,0),(-.011,0,0),(0,-.011,0),(0,0,-.011)],[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)],m,C).data
    for t0 in times:
        for i in range(n):
            o=bpy.data.objects.new("funke",me); C.objects.link(o); d=Vector(direction)+Vector((R.uniform(-1.2,1.2),R.uniform(-.7,.5),R.uniform(-.5,1.1))); v=d*R.uniform(1.2,3.4); life=R.uniform(.25,.75)
            for f in frames():
                t=T(f)-t0; on=0<=t<=life; q=max(0,t); p=Vector(origin)+v*q+Vector((0,0,-4.6*q*q)); p.z=max(p.z,.02); s=R.uniform(.7,1.2)*(1-t/life*.6) if on else 0; o.location=p; o.scale=(s,)*3; o.keyframe_insert("location",frame=f); o.keyframe_insert("scale",frame=f)
def no_trees(x0=15,x1=30):
    c=bpy.data.collections.get("wald")
    for o in list(c.objects):
        if x0<o.location.x<x1: bpy.data.objects.remove(o)
def screen_tex(obj,png,strength=1.6):
    """Bild auf eine Bildschirmflaeche mit UV legen."""
    m=bpy.data.materials.new("bild_"+os.path.basename(png)); m.use_nodes=True; nt=m.node_tree; p=nt.nodes["Principled BSDF"]; im=nt.nodes.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(png,check_existing=True); nt.links.new(im.outputs[0],p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value=strength; p.inputs["Base Color"].default_value=(.01,.01,.01,1); p.inputs["Roughness"].default_value=.15; obj.data.materials.clear(); obj.data.materials.append(m); return p
