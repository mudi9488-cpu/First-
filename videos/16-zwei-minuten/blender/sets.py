"""Weitere Schauplaetze und Statisten: Koeln, Hamburg, Ladepark, ICE, LKW."""
import bpy, math, random
from world import *
def lamp(name,kind,loc,energy,colr,c,size=.3,rot=(0,0,0)):
    l=bpy.data.lights.new(name,kind); l.energy=energy; l.color=colr
    if kind=="AREA": l.size=size
    elif kind!="SUN": l.shadow_soft_size=size
    o=bpy.data.objects.new(name,l); o.location=loc; o.rotation_euler=rot; c.objects.link(o); return o
def wet_ground(name,x0,x1,y0,y1,c,z=0):
    m=bpy.data.materials.get("asphalt_nass") or road_mat(); return mesh(name,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],m,c)
def cyl(name,x,y,z0,z1,r0,r1,m,c,n=16):
    v=[(x+math.cos(6.2832*i/n)*r,y+math.sin(6.2832*i/n)*r,z) for z,r in((z0,r0),(z1,r1)) for i in range(n)]
    return mesh(name,v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n)),tuple(reversed(range(n)))],m,c)
def spire(x,y,w,h0,h1,m,c):
    b=[(x-w,x+w,y-w,y+w,0,h0)]
    for i in range(5):                                   # Strebepfeiler
        t=-w+2*w*i/4; z=h0*(.75+.2*(i%2)); b+=[(x+t-.35,x+t+.35,y-w-.7,y-w,0,z),(x-w-.7,x-w,y+t-.35,y+t+.35,0,z),(x+w,x+w+.7,y+t-.35,y+t+.35,0,z)]
    boxes("turm",b,m,c)
    n=8; v=[(x+math.cos(6.2832*(i+.5)/n)*w*1.05,y+math.sin(6.2832*(i+.5)/n)*w*1.05,h0) for i in range(n)]+[(x,y,h1)]; mesh("spitze",v,[(i,(i+1)%n,n) for i in range(n)],m,c)
    for sx in(-1,1):
        for sy in(-1,1): cx,cy=x+sx*w,y+sy*w; mesh("fiale",[(cx-.6,cy-.6,h0-2),(cx+.6,cy-.6,h0-2),(cx+.6,cy+.6,h0-2),(cx-.6,cy+.6,h0-2),(cx,cy,h0+9)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],m,c)
    for i in range(1,7):                                 # Krabben am Helm
        t=i/7; r=w*1.05*(1-t); z=h0+(h1-h0)*t
        boxes("krabbe",[(x+math.cos(a)*r-.22,x+math.cos(a)*r+.22,y+math.sin(a)*r-.22,y+math.sin(a)*r+.22,z-.3,z+.5) for a in [6.2832*(j+.5)/n for j in range(n)]],m,c)
def house_row(y,x0,x1,c,seed=2,face=-1,hmin=9,hmax=15):
    """Haeuserzeile entlang X, Fassade zeigt nach -Y."""
    R=random.Random(seed); x=x0; lit=mat("fenster_an",(1,.62,.28),.4,emit=2.2); dark=mat("fenster_aus",(.03,.045,.06),.08); fr=mat("rahmen",(.7,.68,.64),.5)
    pal=[(.46,.30,.20),(.55,.46,.33),(.34,.36,.36),(.52,.24,.18),(.60,.55,.46),(.30,.33,.40)]
    while x<x1:
        w=R.uniform(6,9.5); h=R.uniform(hmin,hmax); cl=R.choice(pal); m=mat("fassade%d"%pal.index(cl),cl,.8); box("haus",x,x+w-.05,y,y+9,0,h,m,c); roof=mat("dach",(.10,.055,.045),.7)
        mesh("dach",[(x-.2,y-.4,h),(x+w+.1,y-.4,h),(x+w+.1,y+9.4,h),(x-.2,y+9.4,h),(x-.2,y+4.5,h+3.6),(x+w+.1,y+4.5,h+3.6)],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)],roof,c)
        nx=int(w/2.1); A=[];B=[];F=[]
        for fl in range(int(h/3)):
            for i in range(nx):
                cx=x+w*(i+.5)/nx; z=fl*3+(1.0 if fl else .6); ww=.55 if fl else .85; hh=1.6 if fl else 1.9
                F.append((cx-ww-.08,cx+ww+.08,y-.06,y,z-.08,z+hh+.08)); (A if R.random()<(.42 if fl else .7) else B).append((cx-ww,cx+ww,y-.09,y-.05,z,z+hh))
        boxes("rahmen",F,fr,c)
        if A: boxes("an",A,lit,c)
        if B: boxes("aus",B,dark,c)
        x+=w
def laterne(x,y,c,dirx=1):
    s=mat("laterne",(.05,.06,.06),.4,.6); cyl("mast",x,y,0,5.4,.07,.05,s,c); box("arm",min(x,x+dirx*1.1),max(x,x+dirx*1.1),y-.035,y+.035,5.32,5.4,s,c)
    box("leuchte",x+dirx*1.1-.3,x+dirx*1.1+.3,y-.14,y+.14,5.24,5.33,mat("licht_warm",(1,.72,.40),.4,emit=14),c); lamp("lat","AREA",(x+dirx*1.1,y,5.2),170,(1,.70,.40),c,.5)
def koeln():
    """Bordstein vor dem Bahnhof. Strasse entlang Y (x -4..4), Gehweg rechts x 4..9, Haeuser dahinter, Dom im Hintergrund."""
    C=col("koeln"); wet_ground("strasse",-40,4,-60,160,C)
    pl=bpy.data.materials.new("gehweg"); pl.use_nodes=True; nt=pl.node_tree; p=nt.nodes["Principled BSDF"]; g=nt.nodes.new("ShaderNodeNewGeometry"); br=nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value=1.6; br.inputs["Color1"].default_value=(.16,.15,.14,1); br.inputs["Color2"].default_value=(.11,.105,.10,1); br.inputs["Mortar"].default_value=(.03,.03,.03,1); br.inputs["Mortar Size"].default_value=.012; nt.links.new(g.outputs["Position"],br.inputs["Vector"]); nt.links.new(br.outputs[0],p.inputs["Base Color"]); p.inputs["Roughness"].default_value=.32
    box("gehweg",4,60,-60,160,0,.14,pl,C); box("bord",3.86,4.0,-60,160,0,.145,mat("bordstein",(.36,.35,.34),.4),C)
    w=mat("markierung",(.72,.72,.70),.35); boxes("strich",[(-.08,.08,-60+i*7,-57+i*7,.003,.006) for i in range(30)],w,C)
    house_row(46,-34,-6,C,3); house_row(46,16,58,C,8)
    st=mat("domstein",(.075,.070,.068),.85); spire(-1.5,96,5.2,46,92,st,C); spire(11.5,96,5.2,46,92,st,C); box("schiff",-6,16,99,160,0,36,st,C); mesh("schiffdach",[(-6,99,36),(16,99,36),(16,160,36),(-6,160,36),(5,99,50),(5,160,50)],[(0,1,4),(1,2,5,4),(3,0,4,5),(2,3,5)],st,C)
    gl=mat("domfenster",(1,.55,.25),.4,emit=.9); boxes("rose",[(4.1,5.9,95.6,98.9,20,34)],gl,C); boxes("portal",[(x-.7,x+.7,90.0,90.2,8,30) for x in(-3,0,10,13)],gl,C)
    for y in(-14,-1,12,25): laterne(5.0,y,C,-1)
    for y in(6,30): laterne(-7.5,y,C,1)
    b=mat("taxischild",(.95,.66,.02),.4,emit=.5); k=mat("schwarz",(.012,)*3,.5); cyl("hmast",4.9,5.2,.14,2.75,.03,.03,k,C); box("hschild",4.5,5.3,5.17,5.21,2.2,2.75,b,C); text("ht","KÖLN",.24,k,C,(4.9,5.155,2.56),(math.pi/2,0,0),font=FONT); text("ht2","HAUPTBAHNHOF",.088,k,C,(4.9,5.155,2.34),(math.pi/2,0,0),font=FONT)
    return C
def hamburg():
    """Parkbucht am Hafen, Kraene im Hintergrund, gelbes Ortsschild."""
    C=col("hamburg"); wet_ground("strasse",-30,30,-40,26,C); box("kante",-60,60,26,27,-1,.5,mat("beton",(.25,.25,.25),.7),C)
    wa=mat("wasser",(.012,.03,.04),.12); mesh("wasser",[(-400,27,-1),(400,27,-1),(400,700,-1),(-400,700,-1)],[(0,1,2,3)],wa,C)
    kr=mat("kran",(.035,.10,.20),.5); kr2=mat("kran_rot",(.35,.045,.03),.5); con=[mat("cont%d"%i,c,.6) for i,c in enumerate([(.35,.05,.03),(.03,.12,.28),(.42,.22,.03),(.05,.20,.12),(.35,.35,.34)])]
    R=random.Random(5)
    box("kai",-260,260,150,330,-1,2,mat("beton",(.25,.25,.25),.7),C)
    for i in range(5):
        x=-95+i*46; m=kr if i%2 else kr2; y=158; b=[(x+a-.9,x+a+.9,y+d-.9,y+d+.9,2,44) for a in(-9,9) for d in(0,20)]; b+=[(x-10,x+10,y+d-.8,y+d+.8,42,44.5) for d in(0,20)]+[(x-1.6,x+1.6,y-46,y+34,44,46.6),(x-.9,x+.9,y+9,y+11,46,64)]; boxes("kran",b,m,C)
        for d in(-40,28):
            L=math.hypot(d-10,17); mesh("seil",[(x-.25,y+10,63),(x+.25,y+10,63),(x+.25,y+d,46),(x-.25,y+d,46)],[(0,1,2,3)],m,C)
    for i in range(170):
        x=R.uniform(-150,150); y=R.uniform(186,250); k=R.randint(1,5); L=[(x,x+12,y,y+2.4,2+j*2.6,4.5+j*2.6) for j in range(k)]; boxes("container",L,R.choice(con),C)
    ye=mat("ortsschild",(.95,.60,.01),.35,emit=.10); k=mat("schwarz",(.012,)*3,.5); s=mat("leitplanke",(.55,.57,.6),.28,.9)
    for x in(2.55,4.35): cyl("smast",x,9.0,0,2.5,.035,.035,s,C)
    box("sch",2.35,4.55,8.93,8.97,1.45,2.55,k,C); box("sch",2.39,4.51,8.915,8.935,1.49,2.51,ye,C); text("sh","Hamburg",.44,k,C,(3.45,8.905,2.12),(math.pi/2,0,0),font=FONT); text("sh2","Köln 430 km",.20,k,C,(3.45,8.905,1.70),(math.pi/2,0,0),font=FONT)
    laterne(-4.6,7,C,1); laterne(7.5,14,C,-1); return C
def ladepark(sx=3.0,sy=6.0):
    """Ladeplatz neben der Autobahn. Saeule bei (sx,sy), Bildschirm zeigt nach -Y. Rueckgabe: Objekt des Bildschirms."""
    C=col("ladepark"); wet_ground("platz",-30,30,-30,60,C); w=mat("markierung",(.72,.72,.70),.35); gr=mat("lade_gruen",(.02,.38,.16),.4)
    boxes("bucht",[(x-.06,x+.06,sy-6.5,sy-.7,.003,.006) for x in(-3.6,-.6,2.4+3.1,8.6)],w,C)
    bd=mat("saeule_weiss",(.80,.82,.82),.25); dk=mat("saeule_dunkel",(.02,.025,.03),.2); scr=None
    for i,x in enumerate((sx-6.2,sx-3.1,sx,sx+3.1)):
        box("sockel",x-.55,x+.55,sy-.35,sy+.35,0,.16,mat("beton",(.25,.25,.25),.7),C); o=box("saeule",x-.42,x+.42,sy-.24,sy+.24,.16,2.25,bd,C); bv=o.modifiers.new("b","BEVEL"); bv.width=.05; bv.segments=3
        box("streif",x-.425,x+.425,sy-.245,sy+.245,2.0,2.12,gr if x!=sx else mat("lade_rot",(.8,.03,.02),.4,emit=3),C); box("blende",x-.31,x+.31,sy-.262,sy-.24,1.12,1.92,dk,C)
        me=mesh("schirm",[(x-.27,sy-.268,1.18),(x+.27,sy-.268,1.18),(x+.27,sy-.268,1.86),(x-.27,sy-.268,1.86)],[(0,1,2,3)],mat("schirm_gruen",(.03,.5,.22),.3,emit=1.2),C); uv=me.data.uv_layers.new(name="UVMap")
        for l,q in zip(uv.data,((0,0),(1,0),(1,1),(0,1))): l.uv=q
        if x==sx: scr=me
        cu=bpy.data.curves.new("kabel","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.022; sp=cu.splines.new("BEZIER"); sp.bezier_points.add(2)
        for b,q in zip(sp.bezier_points,((x+.43,sy-.1,1.5),(x+.62,sy-.32,.42),(x+.36,sy-.30,1.02))): b.co=q; b.handle_left_type=b.handle_right_type="AUTO"
        cu.materials.append(dk); C.objects.link(bpy.data.objects.new("kabel",cu)); cyl("stecker",x+.36,sy-.30,.95,1.16,.045,.055,dk,C)
    roof=mat("dachplatte",(.55,.57,.58),.4); box("vordach",-7,10,sy-5,sy+1.6,4.3,4.55,roof,C); box("kante",-7.03,10.03,sy-5.03,sy-4.98,4.28,4.58,gr,C)
    for x in(-6,9): cyl("stuetze",x,sy+1.0,0,4.3,.10,.10,roof,C)
    box("leuchtband",-5.5,8.5,sy-2.2,sy-2.0,4.27,4.30,mat("licht_kalt",(.8,.95,1),.4,emit=9),C); lamp("dachlicht","AREA",(1.5,sy-2.1,4.2),260,(.80,.93,1),C,3).visible_glossy=False
    # Waldkante
    lib=bpy.data.collections.new("lp_lib"); bark=mat("rinde",(.05,.032,.022),.9); lm=bpy.data.materials.get("laub") or leaf_mat("laub",[(.10,.13,.02),(.30,.12,.015),(.20,.17,.025),(.42,.13,.012),(.07,.10,.02)]); nm=bpy.data.materials.get("nadeln") or leaf_mat("nadeln",[(.018,.040,.016),(.030,.055,.020)])
    T=[leaf_tree(f"lpl{i}",i+20,lib,lm,bark) for i in range(3)]+[conifer(f"lpn{i}",70+i,lib,nm,bark) for i in range(2)]; R=random.Random(3)
    for i in range(110):
        o=bpy.data.objects.new("b",R.choice(T).data); s=R.uniform(.8,1.4); o.scale=(s,)*3; o.location=(R.uniform(-32,34),R.uniform(sy+9,sy+34),0); o.rotation_euler=(0,0,R.uniform(0,6)); C.objects.link(o)
    return C,scr
def ice(cars=5,x=22.0):
    """Weisser Schnellzug mit rotem Streifen, Spitze zeigt nach +Y, Root ice_root am Boden der Lok."""
    C=col("ice"); root=bpy.data.objects.new("ice_root",None); C.objects.link(root); wh=mat("ice_weiss",(.80,.81,.82),.16); rd=mat("ice_rot",(.62,.015,.02),.25); gl=mat("ice_glas",(.012,.016,.022),.05); dk=mat("ice_grau",(.10,.105,.11),.4)
    sec=[(1.30,.45),(1.48,.9),(1.50,2.0),(1.42,2.9),(1.10,3.55),(.55,3.85),(0,3.90)]; pr=[(a,z) for a,z in sec]+[(-a,z) for a,z in reversed(sec[:-1])]; n=len(pr)
    def body(y0,y1,nose=False):
        st=[(y0,1,1)]+([(y1-9,1,1),(y1-6.5,.98,.955),(y1-4.4,.92,.84),(y1-2.7,.80,.66),(y1-1.3,.62,.47),(y1-.35,.38,.32),(y1,.12,.24)] if nose else [(y1,1,1)]); v=[(a*w,y,.45+(z-.45)*h) for y,w,h in st for a,z in pr]
        f=[(k*n+i,k*n+(i+1),(k+1)*n+i+1,(k+1)*n+i) for k in range(len(st)-1) for i in range(n-1)]+[tuple(range(n)),tuple(reversed(range((len(st)-1)*n,len(st)*n)))]; o=mesh("wagen",v,f,wh,C,True); o.parent=root; return o
    def add(o): o.parent=root; return o
    body(-20,9,True); add(mesh("cockpit",[(-.80,3.4,3.52),(.80,3.4,3.52),(.86,5.0,2.80),(-.86,5.0,2.80)],[(0,1,2,3)],gl,C))
    for s in(-1,1):
        add(boxes("lichter",[(s*.62-.13,s*.62+.13,7.05,7.45,1.18,1.36)],mat("ice_licht",(1,.95,.85),.3,emit=30),C)); add(boxes("streif",[(s*1.495,s*1.512,-20,1.2,1.05,1.32)],rd,C)); add(boxes("fband",[(s*1.485,s*1.507,-19,-1,1.85,2.75)],gl,C))
    for k in range(1,cars):
        y1=-20.7-(k-1)*25.4; body(y1-24.7,y1); add(box("uebergang",-1.2,1.2,y1,y1+.7,.5,3.5,dk,C))
        for s in(-1,1): add(boxes("streif",[(s*1.495,s*1.512,y1-24.7,y1,1.05,1.32)],rd,C)); add(boxes("fband",[(s*1.485,s*1.507,y1-23.4,y1-1.3,1.85,2.75)],gl,C)); add(boxes("fenster",[(s*1.50,s*1.511,y1-22.8+i*2.2,y1-21.3+i*2.2,1.95,2.65) for i in range(10)],mat("ice_fenster",(1,.74,.44),.3,emit=.9),C))
    add(boxes("drehgestell",[(-1.2,1.2,y-1.6,y+1.6,.1,.5) for k in range(cars) for y in((-16,-1) if k==0 else (-20.7-(k-1)*25.4-21,-20.7-(k-1)*25.4-3.7))],dk,C)); root.location=(x,0,.55); return root
def gleis(x=22.0,y0=-600,y1=2600):
    C=col("gleis"); sch=mat("schotter",(.12,.105,.095),.95); mesh("damm",[(x-3.6,y0,0),(x-2.2,y0,.42),(x+2.2,y0,.42),(x+3.6,y0,0),(x-3.6,y1,0),(x-2.2,y1,.42),(x+2.2,y1,.42),(x+3.6,y1,0)],[(0,4,5,1),(1,5,6,2),(2,6,7,3)],sch,C)
    st=mat("schiene",(.5,.47,.44),.22,.95); boxes("schienen",[(x+a-.035,x+a+.035,y0,y1,.45,.60) for a in(-.72,.72)],st,C); boxes("schwellen",[(x-1.3,x+1.3,y0+i*.65,y0+i*.65+.25,.40,.48) for i in range(int((y1-y0)/.65))],mat("beton",(.25,.25,.25),.7),C)
    m=mat("leitplanke",(.55,.57,.6),.28,.9); b=[]
    for i in range(int((y1-y0)/55)): y=y0+i*55; b+=[(x+2.9,x+3.12,y,y+.22,0,7.2),(x-.5,x+3.1,y+.06,y+.16,6.3,6.42)]
    boxes("mast",b,m,C); boxes("draht",[(x-.012,x+.012,y0,y1,5.6,5.625)],mat("schwarz",(.012,)*3,.5),C); return C
def lkw(name,planecol=(.10,.22,.34),label="SPEDITION SCHNARCH"):
    C=col(name); root=bpy.data.objects.new(name+"_root",None); C.objects.link(root); L=[]
    pl=mat(name+"_plane",planecol,.55); cab=mat(name+"_kab",(.72,.73,.74),.25); dk=mat("schwarz",(.012,)*3,.5); gl=mat("ice_glas",(.012,.016,.022),.05)
    L+=[box("koffer",-1.25,1.25,-8.2,5.2,1.15,4.0,pl,C),box("rahmen",-1.1,1.1,-8.2,8.0,.75,1.15,dk,C)]; o=box("kabine",-1.24,1.24,5.7,8.0,.55,3.75,cab,C); b=o.modifiers.new("b","BEVEL"); b.width=.16; b.segments=4; L.append(o)
    L+=[box("scheibe",-1.05,1.05,7.95,8.02,2.0,3.2,gl,C),box("ruecklicht",-1.2,-.85,-8.26,-8.2,.8,.98,mat("rot_licht",(1,.02,.01),.3,emit=12),C),box("ruecklicht",.85,1.2,-8.26,-8.2,.8,.98,mat("rot_licht",(1,.02,.01),.3,emit=12),C),box("lichter",-1.1,-.7,8.0,8.05,.8,1.05,mat("ice_licht",(1,.95,.85),.3,emit=30),C),box("lichter",.7,1.1,8.0,8.05,.8,1.05,mat("ice_licht",(1,.95,.85),.3,emit=30),C)]
    for y in(-6.6,-5.3,-4.0,3.6,6.9):
        for s in(-1,1):
            w=cyl("rad",0,0,-.16,.16,.5,.5,dk,C,24); w.rotation_euler=(0,math.pi/2,0); w.location=(s*1.08,y,.5); L.append(w)
    L+=[text("ls",label,.62,mat("schild_weiss",(.85,.85,.85),.4,emit=.15),C,(s*1.262,-1.5,2.7),(math.pi/2,0,s*math.pi/2),font=FONT) for s in(-1,1)]+[text("lh","ICH ÜBERHOLE NIE",.23,mat("schild_weiss",(.85,.85,.85),.4,emit=.15),C,(0,-8.215,2.7),(math.pi/2,0,0),font=FONT)]
    for o in L: o.parent=root
    return root
