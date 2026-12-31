"""Profilbild der Serie: Manni und Uwe zusammen, quadratisch.  python profil.py <auto|flaeche> <ausgabe.png> [--w 512] [--spp 24] [--threads 4]"""
import sys,os,argparse,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(1,os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from kit import *
from actors import *
a=argparse.ArgumentParser(); a.add_argument("art"); a.add_argument("out"); a.add_argument("--w",type=int,default=512); a.add_argument("--spp",type=int,default=24); a.add_argument("--threads",type=int,default=4); a.add_argument("--kz",type=float,default=1.16); a.add_argument("--breit",type=float,default=.92); a.add_argument("--hoch",type=float,default=.5); a.add_argument("--mx",type=float,default=.45); a.add_argument("--ux",type=float,default=-1.25); a=a.parse_args()
S.fps=S.auth=30; S.n=1; X=5.6                                          # Blick geht nach -Y, Bild-links ist +X
sky()
if a.art=="auto":
    autobahn(seed=24); m=load("minicar"); u=load("uber")
    m.drive(lambda t:(X+a.mx,-3.0,a.hoch),yaw=lambda t:-.10,spin=lambda t:0); u.drive(lambda t:(X+a.ux,-2.7,a.hoch+.12),yaw=lambda t:.30,spin=lambda t:0)   # etwas angehoben, der Boden ist nicht im Bild
    for mt in bpy.data.materials:                                        # Uber soll schwarz wirken, nicht himmelblau spiegeln
        if mt.name.startswith("uber_paint"):
            b=next(n for n in mt.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); b.inputs["Specular IOR Level"].default_value=.12; b.inputs["Coat Weight"].default_value=.10; print("Lack",mt.name,tuple(b.inputs["Base Color"].default_value),b.inputs["Metallic"].default_value); b.inputs["Metallic"].default_value=0
p=person("manni"); q=person("uwe"); zm,zu=P.stand_height("manni"),P.stand_height("uwe"); print("Hoehe",zm,zu,P.spec("manni")["neck"],P.spec("uwe")["neck"])
p.place((X+.205,.16,.10),.06); q.place((X-(.195 if a.art=="auto" else .135),-.22,0),-.12)
p.face("smile"); p.look(lambda t:.04,lambda t:-1,lambda t:4); p.gaze(1,-3)
q.face("panic",amount=.9); q.look(lambda t:-.20,lambda t:-3,lambda t:7); q.gaze(-17,-5)
for z in(p,q): z.ink(1.3)
def area(n,loc,ziel,e,c,size): l=lamp(n,"AREA",loc,e,c,bpy.context.scene.collection,size,(Vector(loc)-Vector(ziel)).to_track_quat("Z","Y").to_euler()); l.visible_glossy=False; l.visible_camera=False; return l
bpy.context.view_layer.update(); km,ku=[bpy.data.objects[n+"_head"].matrix_world.translation.copy() for n in("manni","uwe")]; print("Koepfe",km,ku); mitte=(km+ku)/2
area("schluessel",(X+1.3,2.0,2.7),mitte,70,(1,.86,.70),1.0); area("fuell",(X-1.6,1.7,1.5),mitte,26,(.70,.88,1),1.2)
area("kante_l",(X+1.2,-1.1,2.5),km,60,(1,.72,.38),.5); area("kante_r",(X-1.2,-1.3,2.5),ku,60,(.55,.82,1),.5)
D=2.75; cx,cz=(X+.02,.055) if a.art=="auto" else (X+.085,.095); camera((cx,D,a.kz),(cx,0,mitte.z+cz),36*(D-.0)/a.breit,D-.2,13)
settings(a.w,a.w,a.spp,False,a.threads); sc=bpy.context.scene; sc.frame_set(0)
c=sc.cycles; c.adaptive_threshold=.03; c.denoising_prefilter="ACCURATE"; c.denoising_quality="HIGH"
if a.art!="auto":                                                       # ohne Strasse kommt sonst zu viel Himmelslicht von unten
    next(n for n in sc.world.node_tree.nodes if n.type=="BACKGROUND").inputs[1].default_value=.38; sc.render.film_transparent=True; sc.render.image_settings.color_mode="RGBA"
sc.render.filepath=a.out; bpy.ops.render.render(write_still=True)
