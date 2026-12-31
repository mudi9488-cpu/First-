"""Zeitleiste von Folge 1. Einzige Quelle fuer Ton, Untertitel und Bildschnitt.
Jede Sprachzeile: (id, Quelle, Start in der Quelle, Ende in der Quelle, Start im Film, Untertitel-Woerter).
Untertitel: 'Wort@Start-Ende' in Sekunden der Quelle, {y:} gelb, {r:} rot."""
E="erzaehler.mp3"; M="manni_a.mp3"; U="uwe_a.mp3"; S="auto.mp3"; G="gast_a.mp3"
def W(s):
    out=[]
    for tok in s.split():
        w,t=tok.rsplit("@",1); a,b=t.split("-"); col="w"
        if w[:2] in("y:","r:"): col,w=w[0],w[2:]
        out.append((w.replace("_"," "),float(a),float(b),col))
    return out
LINES=[
 ("g1",G,0.00,1.72,0.30,W("Wo@.08-.24 bleiben@.32-.72 Sie@.8-.96 y:denn?@1.04-1.6")),
 ("m1",M,0.12,1.42,2.60,W("y:Zwei@.16-.4 y:Minuten.@.48-1.32")),
 ("e1",E,0.04,2.02,4.45,W("Der@.08-.24 y:Fahrgast@.32-.8 steht@.88-1.04 in@1.12-1.2 y:Köln.@1.28-1.92")),
 ("e2",E,2.10,3.86,6.65,W("y:Manni@2.16-2.56 steht@2.64-2.8 in@2.88-2.96 y:Hamburg.@3.04-3.76")),
 ("e3",E,3.94,6.38,8.75,W("y:Uwe@4-4.32 fährt@4.4-4.64 y:Uber.@4.72-5.28 r:Elektro.@5.52-6.28")),
 ("e4",E,6.43,9.22,11.35,W("Er@6.48-6.56 ist@6.68-6.8 fast@6.88-7.2 da.@7.32-7.6 Noch@7.76-8 y:acht@8.08-8.24 y:Kilometer.@8.32-9.12")),
 ("s1",S,0.00,2.10,14.35,W("Akku:@0-.56 r:drei@.88-1.04 r:Prozent.@1.12-2")),
 ("e5",E,9.30,13.14,16.75,W("Uwe@9.36-9.6 macht@9.64-9.76 die@9.84-9.92 y:Heizung@9.96-10.32 aus.@10.4-10.84 Dann@10.96-11.12 das@11.2-11.28 y:Radio.@11.56-11.96 Dann@12.08-12.24 das@12.32-12.4 y:Licht.@12.48-13.04")),
 ("s2",S,2.18,3.46,20.85,W("r:Zwei@2.24-2.4 r:Prozent.@2.48-3.36")),
 ("u1",U,0.10,1.82,22.45,W("Alles@.16-.56 im@.64-.72 y:grünen@.76-1.04 y:Bereich!@1.12-1.72")),
 ("e6",E,13.22,15.20,24.45,W("y:Manni@13.28-13.6 trinkt@13.64-13.88 seinen@13.92-14.16 y:Kaffee@14.24-14.56 aus.@14.64-15.12")),
 ("e7",E,15.22,16.24,26.80,W("y:Kassette@15.28-15.68 rein.@15.76-16.16")),
 ("e8",E,16.26,17.18,28.05,W("Seite@16.32-16.56 r:A.@16.72-17.08")),
 ("e9",E,17.22,18.20,30.55,W("r:300.@17.28-18.08")),
 ("e10",E,18.26,19.98,32.00,W("Er@18.32-18.4 überholt@18.52-18.88 einen@18.92-19.12 y:Porsche.@19.2-19.88")),
 ("e11",E,20.02,20.96,34.70,W("r:500.@20.08-20.88")),
 ("e12",E,20.98,23.08,35.95,W("Er@21.04-21.12 überholt@21.2-21.68 einen@21.76-21.92 y:ICE.@22-22.96")),
 ("e13",E,23.14,25.04,38.30,W("Der@23.2-23.28 y:ICE@23.36-23.84 hat@23.92-24 r:Verspätung.@24.08-24.96")),
 ("e14",E,25.06,26.10,40.45,W("y:Manni@25.12-25.44 nicht.@25.48-26")),
 ("e15",E,26.18,28.22,41.75,W("Endlich,@26.24-26.88 eine@26.96-27.12 y:Ladesäule.@27.2-28.12")),
 ("e16",E,28.26,29.78,43.95,W("Uwe@28.32-28.64 braucht@28.72-28.96 eine@29.04-29.2 y:App.@29.28-29.68")),
 ("e17",E,29.80,31.14,45.60,W("Dann@29.84-30.08 noch@30.16-30.32 eine@30.4-30.56 y:App.@30.64-31.04")),
 ("e18",E,31.16,32.86,47.10,W("Dann@31.2-31.44 ist@31.52-31.6 die@31.68-31.76 Säule@31.84-32.08 r:kaputt.@32.16-32.76")),
 ("s3",S,3.54,4.74,49.15,W("r:Ein@3.6-3.76 r:Prozent.@3.84-4.64")),
 ("e19",E,32.90,34.66,50.65,W("Uwe@32.96-33.2 fährt@33.28-33.52 jetzt@33.6-33.84 r:zwölf.@33.92-34.56")),
 ("e20",E,34.68,37.04,52.60,W("Eine@34.72-34.88 y:Oma@34.96-35.2 mit@35.28-35.36 y:Rollator@35.44-35.92 gibt@36-36.16 r:Lichthupe.@36.24-36.96")),
 ("e21",E,37.06,39.44,56.00,W("Dann@37.12-37.36 sieht@37.44-37.6 Uwe@37.68-37.92 im@37.96-38 y:Rückspiegel@38.08-38.64 ein@38.72-38.8 y:Licht.@38.88-39.36")),
 ("e22",E,39.46,41.86,58.55,W("Nur@39.52-39.68 y:eins.@39.76-40.24 Das@40.4-40.56 andere@40.64-40.96 ist@41.04-41.12 r:kaputt.@41.2-41.76")),
 ("m2",M,1.46,2.98,61.55,W("r:Elektroschrott.@1.6-2.84")),
 ("e23",E,41.94,43.62,63.45,W("y:Manni@42-42.24 dreht@42.32-42.56 die@42.6-42.64 y:Kassette@42.72-43.12 um.@43.2-43.52")),
 ("e24",E,43.64,44.62,65.25,W("Seite@43.68-44 r:B.@44.08-44.52")),
 ("u2",U,1.94,3.40,67.10,W("r:Nein,@2-2.28 r:nein,@2.32-2.507 r:nein,@2.533-2.68 r:nein!@2.72-3.28")),
 ("e25",E,44.66,46.66,69.60,W("Uwe@44.72-44.96 hat@45.04-45.2 jetzt@45.24-45.44 keine@45.52-45.68 y:Spiegel@45.76-46.16 mehr.@46.2-46.56")),
 ("e26",E,46.68,49.10,71.85,W("Aber@46.72-46.96 der@47.04-47.2 y:Fahrtwind@47.28-47.76 hat@47.84-47.92 den@48-48.08 y:Akku@48.16-48.32 geladen.@48.4-49")),
 ("s4",S,4.82,7.04,74.35,W("y:Vier@4.88-5.04 y:Prozent.@5.12-5.92 Danke,@6.16-6.48 y:Manni.@6.587-7.0")),
 ("g2",G,1.86,3.52,76.95,W("Oh.@1.92-2.4 Was@2.64-2.8 macht@2.88-3.04 y:das?@3.2-3.5")),
 ("m3",M,3.06,4.96,78.95,W("y:Acht@3.184-3.36 y:Euro.@3.44-4.04 Nur@4.24-4.4 r:bar.@4.48-4.94")),
 ("e27",E,49.14,50.58,81.20,W("y:Uwe@49.2-49.44 kommt@49.52-49.76 auch@49.8-49.92 noch@50-50.16 an.@50.24-50.48")),
 ("e28",E,50.58,51.56,82.95,W("Er@50.64-50.8 r:schiebt.@50.88-51.44")),
 ("e29",E,51.60,53.20,84.75,W("Wem@51.68-51.84 gibst@51.92-52.16 du@52.24-52.32 y:fünf@52.36-52.56 y:Sterne?@52.68-53.2")),
]
# Einstellungen: id, Start, Ende, Bilder pro Sekunde beim Rendern (0 = Standbild mit Bewegung aus HyperFrames)
SHOTS=[
 ("s01_gast_ruft",0,2.2,30),("s02_manni_funk",2.2,4.35,30),("s03_koeln",4.35,6.55,30),("s04_hamburg",6.55,8.65,30),
 ("s05_uber_faehrt",8.65,11.25,30),("s06_uwe_innen",11.25,14.25,30),("s07_akku3",14.25,16.6,0),("s08_uwe_friert",16.6,20.75,30),
 ("s09_akku2",20.75,22.3,0),("s10_gruen",22.3,24.3,30),("s11_kaffee",24.3,26.7,30),("s12_kassette_a",26.7,29.2,30),
 ("s13_start",29.2,30.45,30),("s14_300",30.45,31.9,30),("s15_porsche",31.9,34.6,30),("s16_ice",34.6,38.2,30),("s17_ice_innen",38.2,41.6,30),
 ("s18_saeule",41.6,43.85,30),("s19_apps",43.85,47.0,0),("s20_defekt",47.0,49.05,30),("s21_akku1",49.05,50.5,0),("s22_zwoelf",50.5,52.5,30),
 ("s23_oma",52.5,55.85,30),("s24a_blick",55.85,57.45,30),("s24b_licht",57.45,61.2,30),("s25_schrott",61.2,63.3,30),("s26_kassette_b",63.3,66.4,30),
 ("s27a_turbo",66.4,67.05,30),("s27b_nein",67.05,68.2,30),("s27c_vorbei",68.2,69.4,30),("s28_ohne_spiegel",69.4,71.75,30),("s29_akku4",71.75,74.2,0),("s29b_starrt",74.2,76.7,30),("s30_ankunft",76.7,78.8,30),
 ("s31_achteuro",78.8,81.05,30),("s32_schiebt",81.05,84.4,30),("s33_ende",84.4,88.0,0)]
END=88.0
if __name__=="__main__":
    last=0
    for i,src,a,b,t,w in LINES:
        assert t>=last-0.02,(i,"ueberlappt",last,t); last=t+(b-a)
        for x,s,e,c in w: assert a-0.05<=s<e<=b+0.05,(i,x,s,e,a,b)
    assert all(SHOTS[k][2]==SHOTS[k+1][1] for k in range(len(SHOTS)-1)) and SHOTS[-1][2]==END
    print("Zeilen",len(LINES),"Woerter",sum(len(l[5]) for l in LINES),"Einstellungen",len(SHOTS),"zu rendernde Bilder",sum(round((b-a)*f) if f else 1 for _,a,b,f in SHOTS))
# Diese Einstellungen wurden in 15er-Schritten angelegt: Uebergaenge zaehlen dort doppelt, gerechnet wird trotzdem mit 30 Bildern pro Sekunde.
RUHIG=set("s01_gast_ruft s02_manni_funk s03_koeln s04_hamburg s11_kaffee s12_kassette_a s18_saeule s20_defekt s26_kassette_b s29b_starrt s30_ankunft s31_achteuro s32_schiebt".split())
def bilder(i):
    """So viele Bilder braucht die Einstellung im fertigen Film (30 pro Sekunde)."""
    a,b=next((q[1],q[2]) for q in SHOTS if q[0]==i); return round(b*30)-round(a*30)
