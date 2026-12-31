"""Autobahn im Abendlicht nach Regen. Fahrtrichtung +Y, eigene Fahrbahn x 0..11.25 (3 Spuren), Mittelstreifen links davon."""
import bpy, math, random
from mathutils import Vector
LANE=[1.9,5.6,9.3]   # Mitte linke, mittlere, rechte Spur
LEN=3200.0
def mat(name,col,rough=.6,metal=0,emit=0,**k):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value=(*col,1); p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metal
    if emit: p.inputs["Emission Color"].default_value=(*col,1); p.inputs["Emission Strength"].default_value=emit
    return m
def col(name,parent=None):
    c=bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c); return c
def mesh(name,verts,faces,m,c,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    if smooth: me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); 
    for x in (m if isinstance(m,(list,tuple)) else [m]): me.materials.append(x)
    c.objects.link(o); return o
def box(name,x0,x1,y0,y1,z0,z1,m,c):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
    return mesh(name,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,c)
def boxes(name,lst,m,c):
    v=[];f=[]
    for x0,x1,y0,y1,z0,z1 in lst:
        n=len(v); v+=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
        f+=[tuple(n+i for i in q) for q in[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]]
    return mesh(name,v,f,m,c)

def sky(mood="abend"):
    s=bpy.context.scene; w=bpy.data.worlds.new("himmel"); s.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes; L=nt.links; N.clear()
    out=N.new("ShaderNodeOutputWorld"); bg=N.new("ShaderNodeBackground"); L.new(bg.outputs[0],out.inputs[0])
    tc=N.new("ShaderNodeTexCoord"); sep=N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"],sep.inputs[0])
    r=N.new("ShaderNodeValToRGB"); L.new(sep.outputs["Z"],r.inputs[0]); e=r.color_ramp.elements
    P={"abend":[(0,(.95,.48,.33)),(.05,(.98,.52,.40)),(.13,(.88,.50,.47)),(.24,(.40,.50,.56)),(.40,(.10,.36,.46)),(1,(.02,.16,.26))],
       "nacht":[(0,(.10,.07,.10)),(.08,(.05,.05,.10)),(.3,(.015,.025,.06)),(1,(.004,.008,.02))]}[mood]
    e[0].position,e[0].color=P[0][0],(*P[0][1],1); e[1].position,e[1].color=P[-1][0],(*P[-1][1],1)
    for p,c in P[1:-1]: x=e.new(p); x.color=(*c,1)
    # Wolken, zum Horizont gestreckt
    mp=N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(2.2,2.2,7); L.new(tc.outputs["Generated"],mp.inputs[0])
    no=N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=2.4; no.inputs["Detail"].default_value=7; no.inputs["Roughness"].default_value=.62; L.new(mp.outputs[0],no.inputs["Vector"])
    cr=N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=.54; cr.color_ramp.elements[1].position=.72; L.new(no.outputs[0],cr.inputs[0])
    mul=N.new("ShaderNodeMath"); mul.operation="MULTIPLY"; mul.inputs[1].default_value=.55; L.new(cr.outputs[0],mul.inputs[0])
    mix=N.new("ShaderNodeMix"); mix.data_type="RGBA"; L.new(mul.outputs[0],mix.inputs["Factor"]); L.new(r.outputs[0],mix.inputs["A"]); mix.inputs["B"].default_value=(.62,.40,.45,1) if mood=="abend" else (.05,.05,.08,1)
    # Sonnenschein um die Sonnenrichtung (tief, voraus links)
    sd=Vector((-.25,1,.085)).normalized() if mood=="abend" else Vector((0,0,-1))
    dot=N.new("ShaderNodeVectorMath"); dot.operation="DOT_PRODUCT"; L.new(tc.outputs["Generated"],dot.inputs[0]); dot.inputs[1].default_value=sd
    pw=N.new("ShaderNodeMath"); pw.operation="POWER"; cl=N.new("ShaderNodeClamp"); L.new(dot.outputs["Value"],cl.inputs[0]); L.new(cl.outputs[0],pw.inputs[0]); pw.inputs[1].default_value=26
    gl=N.new("ShaderNodeMix"); gl.data_type="RGBA"; gl.blend_type="ADD"; L.new(pw.outputs[0],gl.inputs["Factor"]); L.new(mix.outputs["Result"],gl.inputs["A"]); gl.inputs["B"].default_value=(1.5,.75,.30,1)
    L.new(gl.outputs["Result"],bg.inputs[0]); bg.inputs[1].default_value=1.0
    la=bpy.data.lights.new("sonne","SUN"); la.energy=2.6 if mood=="abend" else .12; la.color=(1,.66,.42) if mood=="abend" else (.5,.6,1); la.angle=.03
    o=bpy.data.objects.new("sonne",la); s.collection.objects.link(o); v=Vector((-.75,-.55,.34)) if mood=="abend" else Vector((-.4,-.5,.7)); o.rotation_euler=v.to_track_quat("Z","Y").to_euler()
    return w

def road_mat():
    m=bpy.data.materials.new("asphalt_nass"); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; p=N["Principled BSDF"]
    g=N.new("ShaderNodeNewGeometry"); 
    big=N.new("ShaderNodeTexNoise"); mp=N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(.38,.045,1); L.new(g.outputs["Position"],mp.inputs[0]); L.new(mp.outputs[0],big.inputs["Vector"]); big.inputs["Detail"].default_value=4
    cr=N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=.40; cr.color_ramp.elements[0].color=(.09,)*3+(1,); cr.color_ramp.elements[1].position=.66; cr.color_ramp.elements[1].color=(.34,)*3+(1,); L.new(big.outputs[0],cr.inputs[0]); L.new(cr.outputs[0],p.inputs["Roughness"])
    c2=N.new("ShaderNodeValToRGB"); c2.color_ramp.elements[0].color=(.012,.014,.017,1); c2.color_ramp.elements[1].color=(.045,.045,.047,1); L.new(big.outputs[0],c2.inputs[0]); L.new(c2.outputs[0],p.inputs["Base Color"])
    fine=N.new("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value=26; L.new(g.outputs["Position"],fine.inputs["Vector"]); b=N.new("ShaderNodeBump"); b.inputs["Strength"].default_value=.05; b.inputs["Distance"].default_value=.02; L.new(fine.outputs[0],b.inputs["Height"]); L.new(b.outputs[0],p.inputs["Normal"])
    return m
def leaf_mat(name,cols):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; p=N["Principled BSDF"]
    oi=N.new("ShaderNodeObjectInfo"); r=N.new("ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].color=(*cols[0],1); e[1].color=(*cols[-1],1)
    for i,c in enumerate(cols[1:-1],1): x=e.new(i/(len(cols)-1)); x.color=(*c,1)
    L.new(oi.outputs["Random"],r.inputs[0])
    g=N.new("ShaderNodeNewGeometry"); hs=N.new("ShaderNodeHueSaturation"); L.new(r.outputs[0],hs.inputs["Color"]); mr=N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value=.55; mr.inputs["To Max"].default_value=1.45; L.new(g.outputs["Random Per Island"],mr.inputs[0]); L.new(mr.outputs[0],hs.inputs["Value"]); L.new(hs.outputs[0],p.inputs["Base Color"])
    p.inputs["Roughness"].default_value=.75; p.inputs["Specular IOR Level"].default_value=.2
    return m
def leaf_tree(name,seed,c,lm,bark,n=1500):
    R=random.Random(seed); v=[];f=[]; blobs=[]
    for i in range(9):
        a=R.uniform(0,6.28); d=R.uniform(0,1.9); blobs.append((math.cos(a)*d,math.sin(a)*d,R.uniform(3.6,7.4),R.uniform(1.1,1.9)))
    for i in range(n):
        bx,by,bz,br=R.choice(blobs); u=R.uniform(-1,1); t=R.uniform(0,6.28); q=math.sqrt(1-u*u); rr=br*R.uniform(.72,1.05)
        c0=Vector((bx+q*math.cos(t)*rr,by+q*math.sin(t)*rr,bz+u*rr)); s=R.uniform(.16,.34); nrm=Vector((q*math.cos(t)+R.uniform(-.6,.6),q*math.sin(t)+R.uniform(-.6,.6),u+R.uniform(-.5,.5))).normalized(); a=nrm.orthogonal().normalized(); b=nrm.cross(a)
        k=len(v); v+=[c0+a*s,c0+b*s*.7,c0-a*s,c0-b*s*.7]; f.append((k,k+1,k+2,k+3))
    k=len(v)
    for z,r in((0,.24),(4.6,.13)):
        for j in range(7): v.append((math.cos(j*.898)*r,math.sin(j*.898)*r,z))
    tr=[(k+j,k+(j+1)%7,k+7+(j+1)%7,k+7+j) for j in range(7)]
    o=mesh(name,v,f+tr,[lm,bark],c); mi=[0]*len(f)+[1]*len(tr); o.data.polygons.foreach_set("material_index",mi); return o
def conifer(name,seed,c,lm,bark):
    R=random.Random(seed); v=[];f=[]; H=R.uniform(9,13)
    for i in range(1500):
        t=R.random()**.75; z=1.0+(H-1.0)*t; rad=(1-t)*2.15+.08; ring=.65+.35*math.sin(z*5.2)**2; a=R.uniform(0,6.28); d=rad*ring*R.uniform(.35,1.05)
        c0=Vector((math.cos(a)*d,math.sin(a)*d,z-d*.32)); out=Vector((math.cos(a),math.sin(a),-.45)).normalized(); sd=Vector((-math.sin(a),math.cos(a),0)); s=R.uniform(.22,.42)*(1.15-t*.6)
        k=len(v); v+=[c0+out*s*1.2,c0+sd*s*.5,c0-out*s*.6,c0-sd*s*.5]; f.append((k,k+1,k+2,k+3))
    k=len(v)
    for z,r in((0,.2),(H*.8,.05)):
        for j in range(6): v.append((math.cos(j*1.047)*r,math.sin(j*1.047)*r,z))
    tr=[(k+j,k+(j+1)%6,k+6+(j+1)%6,k+6+j) for j in range(6)]
    o=mesh(name,v,f+tr,[lm,bark],c); o.data.polygons.foreach_set("material_index",[0]*len(f)+[1]*len(tr)); return o

def text(name,s,size,m,c,loc,rot,align="CENTER",font=None,extrude=.004):
    cu=bpy.data.curves.new(name,"FONT"); cu.body=s; cu.size=size; cu.align_x=align; cu.align_y="CENTER"; cu.extrude=extrude
    if font: cu.font=bpy.data.fonts.load(font,check_existing=True)
    cu.materials.append(m); o=bpy.data.objects.new(name,cu); o.location=loc; o.rotation_euler=rot; c.objects.link(o); return o
FONT="/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

def autobahn(seed=4,signs=True):
    C=col("autobahn"); y0,y1=-600,LEN-600
    rm=road_mat(); mesh("fahrbahn",[(-14.6,y0,0),(14.4,y0,0),(14.4,y1,0),(-14.6,y1,0)],[(0,1,2,3)],rm,C)
    grass=bpy.data.materials.new("gras"); grass.use_nodes=True; nt=grass.node_tree; p=nt.nodes["Principled BSDF"]; g=nt.nodes.new("ShaderNodeNewGeometry"); no=nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=1.3; no.inputs["Detail"].default_value=6; nt.links.new(g.outputs["Position"],no.inputs["Vector"]); r=nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color=(.035,.05,.012,1); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].color=(.17,.15,.045,1); r.color_ramp.elements[1].position=.7; nt.links.new(no.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],p.inputs["Base Color"]); p.inputs["Roughness"].default_value=.9
    ys=[y0+i*20 for i in range(int(LEN/20)+1)]; R=random.Random(seed)
    def verge(name,xs,zs):
        v=[(x+(R.uniform(-.5,.5) if 0<i<len(xs)-1 else 0),y,z+(R.uniform(-.12,.12) if i>0 else 0)) for y in ys for i,(x,z) in enumerate(zip(xs,zs))]; n=len(xs); f=[(a*n+i,a*n+i+1,(a+1)*n+i+1,(a+1)*n+i) for a in range(len(ys)-1) for i in range(n-1)]; return mesh(name,v,f,grass,C,True)
    verge("rand_r",[14.4,16,19,26,60,190],[-.02,-.15,.2,1.1,2.2,3]); o=verge("rand_l",[-190,-60,-26,-19,-16,-14.6],[3,2.2,1.1,.2,-.15,-.02])
    # Mittelstreifen mit Beton und Bewuchs
    box("mitte",-1.75,-.35,y0,y1,0,.10,grass,C)
    white=mat("markierung",(.72,.72,.70),.35)
    L=[(.02,.17,y0,y1,.003,.006),(11.2,11.5,y0,y1,.003,.006),(-2.3,-2.05,y0,y1,.003,.006),(-13.6,-13.3,y0,y1,.003,.006)]
    for x in(3.75,7.5,-5.9,-9.6): L+=[(x-.075,x+.075,y0+i*18,y0+i*18+6,.003,.006) for i in range(int(LEN/18))]
    boxes("linien",L,white,C)
    steel=mat("leitplanke",(.55,.57,.6),.28,.9)
    prof=[(0,.45),(.05,.50),(.05,.56),(0,.60),(0,.64),(.05,.68),(.05,.74),(0,.79)]
    for x,s in((-.55,1),(-1.55,-1),(13.9,-1),(-14.1,1)):
        v=[(x+s*px,y,z) for y in(y0,y1) for px,z in prof]; n=len(prof); mesh("planke",v,[(i,i+1,n+i+1,n+i) for i in range(n-1)],steel,C)
        boxes("pfosten",[(x-s*.10-.03,x-s*.10+.03,y0+i*4,y0+i*4+.08,0,.74) for i in range(int(LEN/4))],steel,C)
    # Leitpfosten
    pw=mat("leitpfosten",(.8,.8,.78),.4); pb=mat("leitpfosten_s",(.02,.02,.02),.4)
    boxes("pf1",[(14.75,14.87,y0+i*50,y0+i*50+.1,0,1.0) for i in range(int(LEN/50))],pw,C); boxes("pf2",[(14.74,14.88,y0+i*50-.01,y0+i*50+.11,.72,.9) for i in range(int(LEN/50))],pb,C)
    # Baeume als Instanzen
    lib=bpy.data.collections.new("baeume_lib"); bark=mat("rinde",(.05,.032,.022),.9)
    herbst=leaf_mat("laub",[(.10,.13,.02),(.30,.12,.015),(.20,.17,.025),(.42,.13,.012),(.07,.10,.02)]); nadel=leaf_mat("nadeln",[(.018,.040,.016),(.030,.055,.020)])
    T=[leaf_tree(f"laub{i}",i,lib,herbst,bark) for i in range(5)]; K=[conifer(f"fichte{i}",50+i,lib,nadel,bark) for i in range(4)]
    Tc=col("wald",C)
    for side in(1,-1):
        y=y0
        while y<y1:
            y+=R.uniform(2.6,6.2)
            for row,(a,b) in enumerate(((21,27),(28,37),(39,52))):
                if R.random()<(.62,.8,.85)[row]:
                    src=R.choice(K if R.random()<.36 else T); o=bpy.data.objects.new("b",src.data); s=R.uniform(.75,1.35)*(1+.12*row); o.scale=(s*R.uniform(.9,1.15),s*R.uniform(.9,1.15),s*R.uniform(.9,1.2)); x=R.uniform(a,b); o.location=(side*x,y+R.uniform(-2,2),(.3 if row==0 else 1.2)); o.rotation_euler=(0,0,R.uniform(0,6.28)); Tc.objects.link(o)
    # Buesche im Mittelstreifen
    for i in range(int(LEN/9)):
        if R.random()<.5: continue
        o=bpy.data.objects.new("busch",R.choice(T).data); s=R.uniform(.13,.2); o.scale=(s,s*1.6,s); o.location=(-1.05,y0+i*9+R.uniform(-3,3),-.42); o.rotation_euler=(0,0,R.uniform(0,6)); Tc.objects.link(o)
    if signs:
        blue=mat("schild_blau",(.004,.05,.30),.35); wt=mat("schild_weiss",(.85,.85,.85),.4,emit=.15)
        for i,(t1,t2) in enumerate((("Köln","8 km"),("Köln","4 km"),("Köln-Zentrum","2 km"))):
            y=300+i*900; box("mast",12.9,13.15,y,y+.25,0,7.6,steel,C); box("mast",-.95,-.7,y,y+.25,0,7.6,steel,C); box("traverse",-.95,13.15,y,y+.3,6.9,7.3,steel,C)
            box("schild",3.2,10.6,y-.12,y-.04,5.6,8.3,blue,C); box("schildrand",3.12,10.68,y-.06,y-.02,5.52,8.38,wt,C)
            text("st",t1,1.0,wt,C,(6.9,y-.14,7.45),(math.pi/2,0,0),font=FONT); text("st",t2,.8,wt,C,(6.9,y-.14,6.35),(math.pi/2,0,0),font=FONT)
    return C

def settings(w=576,h=1024,samples=24,blur=True,threads=4):
    s=bpy.context.scene; r=s.render; r.engine="CYCLES"; c=s.cycles; c.device="CPU"; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.12; c.adaptive_min_samples=4; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"
    c.denoising_prefilter="FAST"; c.denoising_quality="BALANCED"; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=4; c.transparent_max_bounces=32; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4
    r.resolution_x=w; r.resolution_y=h; r.use_motion_blur=blur; r.motion_blur_shutter=.5; r.use_persistent_data=True; r.threads_mode="FIXED"; r.threads=threads; r.fps=30
    s.view_settings.view_transform="AgX"; s.view_settings.look="AgX - Medium High Contrast"; s.view_settings.exposure=.52
    r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGB"
def camera(loc,target,lens=35,dof=None,fstop=2.8):
    cd=bpy.data.cameras.new("cam"); o=bpy.data.objects.new("cam",cd); bpy.context.scene.collection.objects.link(o); cd.lens=lens; cd.sensor_fit="VERTICAL"; cd.sensor_height=36; cd.clip_end=3000; cd.clip_start=.02
    o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); bpy.context.scene.camera=o
    if dof: cd.dof.use_dof=True; cd.dof.focus_distance=dof; cd.dof.aperture_fstop=fstop
    return o
