import pcbnew,json,os,math
from pcbnew import VECTOR2I,FromMM as MM
from design import *
OX,OY=40.0,40.0
LIB="/usr/share/kicad/footprints/"
P=lambda x,y: VECTOR2I(MM(OX+x),MM(OY+y))
# ---- empreintes maison
def pad(n,x,y,d,s,shape="circle"): return f'  (pad "{n}" thru_hole {shape} (at {x:.3f} {y:.3f}) (size {s} {s}) (drill {d}) (layers *.Cu *.Mask))\n'
def line(l,x0,y0,x1,y1,w): return f'  (fp_line (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) (stroke (width {w}) (type solid)) (layer "{l}"))\n'
def rect(l,x0,y0,x1,y1,w): return line(l,x0,y0,x1,y0,w)+line(l,x1,y0,x1,y1,w)+line(l,x1,y1,x0,y1,w)+line(l,x0,y1,x0,y0,w)
def txt(kind,t,x,y,l,s=1.0,r=0): return f'  (fp_text {kind} "{t}" (at {x:.3f} {y:.3f} {r}) (layer "{l}") (effects (font (size {s} {s}) (thickness {0.15*s:.3f}))))\n'
def head(name,descr): return f'(footprint "{name}" (version 20221018) (generator pendant) (layer "F.Cu")\n  (descr "{descr}")\n  (attr through_hole)\n'
MOD=lambda f,o="0 0 0",r="0 0 0": f'  (model "{f}" (offset (xyz {o})) (scale (xyz 1 1 1)) (rotate (xyz {r})))\n'
K3="${KICAD6_3DMODEL_DIR}/"
import shutil as _s; _s.rmtree("pendant.pretty",ignore_errors=True); os.makedirs("pendant.pretty",exist_ok=True)
s=head("WeAct_STM32G474_Long","WeAct STM32G474 Core Board Long V1.0, 61.42 x 18.24 mm, cotes officielles WeAct")
s+=txt("reference","REF**",30.7,3.2,"F.SilkS")+txt("value","WeAct",30.7,5,"F.Fab")
x0=(61.42-23*2.54)/2
for i in range(24):
    s+=pad(i+1,x0+2.54*i,7.62,1.0,1.7,"rect" if i==0 else "circle")
    s+=pad(48-i,x0+2.54*i,-7.62,1.0,1.7)
s+=rect("F.Fab",0,-9.12,61.42,9.12,0.1)+rect("F.CrtYd",0,-9.15,61.67,-6.4,0.05)+rect("F.CrtYd",0,6.4,61.67,9.15,0.05)
s+=line("F.SilkS",2.2,-9.25,61.55,-9.25,0.12)+line("F.SilkS",61.55,-9.25,61.55,9.25,0.12)+line("F.SilkS",61.55,9.25,2.2,9.25,0.12)
s+=rect("F.SilkS",0.4,-4.5,7.0,4.5,0.12)+txt("user","USB-C",3.7,0,"F.SilkS",0.9,90)+MOD("${KIPRJMOD}/3d/weact_stm32g474.step")+")\n"
open("pendant.pretty/WeAct_STM32G474_Long.kicad_mod","w").write(s)
s=head("TMC6300_SparkFun","Module TMC6300 format SparkFun ROB-21867, 20.32 x 15.24 mm, rangees a 12.7 mm")
s+=txt("reference","REF**",0,1.2,"F.SilkS")+txt("value","TMC6300",0,-3,"F.Fab")
for i in range(8):
    s+=pad(i+1,-8.89+2.54*i,-6.35,1.0,1.7,"rect" if i==0 else "circle")
    s+=pad(16-i,-8.89+2.54*i,6.35,1.0,1.7)
s+=rect("F.Fab",-10.16,-7.62,10.16,7.62,0.1)+rect("F.CrtYd",-10.41,-7.87,10.41,7.87,0.05)+rect("F.SilkS",-10.28,-7.74,10.28,7.74,0.12)
s+=txt("user","TMC6300",0,-0.8,"F.SilkS",1.1)+txt("user","11 V MAX",0,3.0,"F.SilkS",0.9)+MOD("${KIPRJMOD}/3d/tmc6300.step")+")\n"
open("pendant.pretty/TMC6300_SparkFun.kicad_mod","w").write(s)

s=head("C_Ceramique_P2.54","Condensateur ceramique disque 5 mm, pas 2.54 mm")
s+=txt("reference","REF**",1.27,-2.4,"F.SilkS",0.8)+txt("value","C",1.27,2.4,"F.Fab",0.8)
s+=pad(1,0,0,0.9,1.6)+pad(2,2.54,0,0.9,1.6)
s+=line("F.SilkS",-0.9,-1.1,3.44,-1.1,0.12)+line("F.SilkS",-0.9,1.1,3.44,1.1,0.12)+rect("F.Fab",-1.23,-1.25,3.77,1.25,0.1)+rect("F.CrtYd",-1.3,-1.24,3.84,1.24,0.05)+MOD(K3+"Capacitor_THT.3dshapes/C_Disc_D5.0mm_W2.5mm_P2.50mm.wrl")+")\n"
open("pendant.pretty/C_Ceramique_P2.54.kicad_mod","w").write(s)
s=head("Test_Masse_D4.2_T2.2","Point de test masse, trou 2,2 mm ou la pointe noire du multimetre tient")
s+=txt("reference","REF**",0,-3,"F.SilkS",0.8)+txt("value","GND",0,3,"F.Fab",0.8)+pad(1,0,0,2.2,4.2)+'  (fp_circle (center 0 0) (end 2.4 0) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))\n'+")\n"
open("pendant.pretty/Test_Masse_D4.2_T2.2.kicad_mod","w").write(s)
for n in range(2,7):   # connecteurs XH chinois : pas 2,54 mm, trou 1,1 mm (accepte aussi le pas de 2,5)
    xr=2.54*(n-1); s=head(f"XH_2.54_1x{n:02d}",f"Connecteur XH droit, pas 2,54 mm, {n} broches")
    s+=txt("reference","REF**",xr/2,-3.6,"F.SilkS",0.8)+txt("value","XH",xr/2,4.6,"F.Fab",0.8)
    for i in range(n): s+=f'  (pad "{i+1}" thru_hole {"roundrect" if i==0 else "oval"} (at {2.54*i:.3f} 0) (size 1.7 2.0) (drill 1.1) (layers *.Cu *.Mask){" (roundrect_rratio 0.147)" if i==0 else ""})\n'
    a,c=-2.45,xr+2.45
    s+=rect("F.Fab",a,-2.35,c,3.4,0.1)+rect("F.CrtYd",a-.2,-2.75,c+.2,3.8,0.05)+rect("F.SilkS",a-.1,-2.45,c+.1,3.5,0.12)+line("F.SilkS",a+.8,2.75,c-.8,2.75,0.12)+line("F.SilkS",a+.8,-0.2,a+.8,2.75,0.12)+line("F.SilkS",c-.8,-0.2,c-.8,2.75,0.12)+line("F.SilkS",a-.4,-2.75,a+.9,-2.75,0.12)+line("F.SilkS",a-.4,-2.75,a-.4,-1.4,0.12)+MOD(K3+f"Connector_JST.3dshapes/JST_XH_B{n}B-XH-A_1x{n:02d}_P2.50mm_Vertical.wrl")+")\n"
    open(f"pendant.pretty/XH_2.54_1x{n:02d}.kicad_mod","w").write(s)
# ---- projet : classes de nets et regles
PW=["+24V_IN","+24V_F","+24V","+5V"]; MO=["MOT_U","MOT_V","MOT_W"]; HA=["UH","UL","VH","VL","WH","WL"]; RA=["SPI_SCK","SPI_MOSI","LCD1_SCK","LCD1_MOSI","LCD2_SCK","LCD2_MOSI","LED_5V","LED_DIN","LED_3V3","SR_CLK","SR_CLK_M","SR_DOUT","LV_SER","LV_CLK","LV_RCK","H_LED","H_SER","H_CLK","H_RCK"]; AR=["AU_A","AU_B"]; AN=["POT_W","POT_ADC","SENSE","SENSE_ADC"]; CO=["ENC_CLK_M","ENC_CLK","ENC_DO","ENC_CSN","JOG_A","JOG_B","JOG_A_IN","JOG_B_IN"]; MID=["+5V_MCU","+3V3","+3V3_LCD","VOY1","VOY2","VOY3","VOY4","VOY5","VOY6","VOY7","VOY_AU","JOG_VCC"]
def cls(n,w,c,v,d): return {"bus_width":12,"clearance":c,"diff_pair_gap":0.25,"diff_pair_via_gap":0.25,"diff_pair_width":0.2,"line_style":0,"microvia_diameter":0.3,"microvia_drill":0.1,"name":n,"pcb_color":"rgba(0, 0, 0, 0.000)","schematic_color":"rgba(0, 0, 0, 0.000)","track_width":w,"via_diameter":v,"via_drill":d,"wire_width":6}
pro={"board":{"design_settings":{"rules":{"min_clearance":0.2,"min_track_width":0.2,"min_via_diameter":0.6,"min_through_hole_diameter":0.3,"min_hole_to_hole":0.25,"min_copper_edge_clearance":0.4,"min_silk_clearance":0.0,"min_text_height":0.8,"min_text_thickness":0.08,"min_resolved_spokes":1}}},
 "meta":{"filename":"pendant.kicad_pro","version":1},
 "net_settings":{"classes":[cls("Default",0.3,0.22,0.8,0.4),cls("Puissance",1.2,0.25,1.2,0.6),cls("Alim",0.6,0.22,0.9,0.4),cls("Moteur",1.2,0.3,1.2,0.6),cls("Hachage",0.3,0.26,0.8,0.4),cls("Rapide",0.3,0.26,0.8,0.4),cls("Analogique",0.3,0.26,0.8,0.4),cls("Codeurs",0.3,0.26,0.8,0.4),cls("Arret",1.2,0.3,1.2,0.6)],"meta":{"version":3},"net_colors":None,"netclass_assignments":None,
 "netclass_patterns":[{"netclass":"Puissance","pattern":n} for n in PW]+[{"netclass":"Alim","pattern":n} for n in MID]+[{"netclass":k,"pattern":n} for k,l in(("Moteur",MO),("Hachage",HA),("Rapide",RA),("Analogique",AN),("Codeurs",CO),("Arret",AR)) for n in l]}}
json.dump(pro,open("pendant.kicad_pro","w"),indent=1)
open("pendant.kicad_dru","w").write("""(version 1)
# Regles propres au pendant. Les limites generales viennent de JLCPCB, 4 couches, avec une marge.
(rule "Arret d'urgence loin du 24 V"
  (constraint clearance (min 1.5mm))
  (condition "A.NetClass == 'Arret' && (B.NetName == '+24V' || B.NetName == '+24V_IN' || B.NetName == '+24V_F')"))
(rule "Moteur loin du codeur et de l'analogique"
  (constraint clearance (min 0.5mm))
  (condition "A.NetClass == 'Moteur' && (B.NetClass == 'Codeurs' || B.NetClass == 'Analogique') && B.NetName != '*/SENSE'"))
(rule "Boucle d'arret : AU A loin de AU B"
  (constraint clearance (min 1.5mm))
  (condition "A.NetName == '/Alimentation et arret/AU_A' && B.NetName == '/Alimentation et arret/AU_B'"))
(rule "Boucle d'arret : piste large"
  (constraint track_width (min 1.0mm))
  (condition "A.NetClass == 'Arret'"))
(rule "Anneau de cuivre"
  (constraint annular_width (min 0.15mm)))
(rule "Trou a trou"
  (constraint hole_to_hole (min 0.4mm)))
(rule "Cuivre au bord"
  (constraint edge_clearance (min 0.4mm)))
""")
if os.path.exists("pendant.kicad_pcb"): os.remove("pendant.kicad_pcb")
b=pcbnew.NewBoard("pendant.kicad_pcb")
nets={}
def net(n):
    if n not in nets:
        ni=pcbnew.NETINFO_ITEM(b,n); b.Add(ni); nets[n]=ni
    return nets[n]
net("GND")
def text(t,x,y,size=1.0,rot=0,layer=pcbnew.F_SilkS,thick=None,just=0):
    o=pcbnew.PCB_TEXT(b); o.SetText(t); o.SetPosition(P(x,y)); o.SetLayer(layer); o.SetTextSize(VECTOR2I(MM(size),MM(size))); o.SetTextThickness(MM(thick or size*0.16)); o.SetTextAngleDegrees(rot)
    if just: o.SetHorizJustify(just)
    if layer==pcbnew.B_SilkS: o.SetMirrored(True)
    b.Add(o); return o
import uuid,shutil
def suid(ref): return str(uuid.uuid5(uuid.NAMESPACE_URL,"pendant-cnc/"+ref))
for d in C.values():
    if d["fp"][0]!="pendant": shutil.copy(LIB+d["fp"][0]+".pretty/"+d["fp"][1]+".kicad_mod","pendant.pretty/")
shutil.copy(LIB+"MountingHole.pretty/MountingHole_3.2mm_M3.kicad_mod","pendant.pretty/")
open("fp-lib-table","w").write('(fp_lib_table\n  (lib (name "pendant")(type "KiCad")(uri "${KIPRJMOD}/pendant.pretty")(options "")(descr "Empreintes du pendant"))\n)\n')
open("sym-lib-table","w").write('(sym_lib_table\n  (lib (name "pendant")(type "KiCad")(uri "${KIPRJMOD}/pendant.kicad_sym")(options "")(descr "Symboles du pendant"))\n)\n')
for ref,d in C.items():
    lib,name=d["fp"]
    f=pcbnew.FootprintLoad("pendant.pretty" if lib=="pendant" else LIB+lib+".pretty",name)
    assert f,(lib,name)
    f.SetFPIDAsString("pendant:"+name); f.SetPath(pcbnew.KIID_PATH("/"+suid(ref))); f.SetReference(ref); f.SetValue(d["val"]); b.Add(f)
    f.SetPosition(P(d["x"],d["y"])); f.SetOrientationDegrees(d["rot"])
    pads={p.GetNumber() for p in f.Pads()}
    for k in d["nets"]: assert k in pads,(ref,k,pads)
    for p in f.Pads():
        n=d["nets"].get(p.GetNumber())
        if n: p.SetNet(net(n))
    f.Value().SetVisible(False)
    for g_ in f.GraphicalItems():
        if g_.GetClass()=='MGRAPHIC' and g_.GetLayer()==pcbnew.F_SilkS and 0<g_.GetWidth()<MM(.15): g_.SetWidth(MM(.15))
    r=f.Reference(); r.SetTextSize(VECTOR2I(MM(0.8),MM(0.8))); r.SetTextThickness(MM(0.13))
    if ref.startswith("TP"): r.SetVisible(False)
b.BuildListOfNets()
# contour arrondi R3
def seg(x0,y0,x1,y1):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(P(x0,y0)); s.SetEnd(P(x1,y1)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); b.Add(s)
def arc(x0,y0,xm,ym,x1,y1):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetArcGeometry(P(x0,y0),P(xm,ym),P(x1,y1)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); b.Add(s)
R=3;k=R*(1-math.sqrt(.5))
seg(R,0,W-R,0);seg(W,R,W,H-R);seg(W-R,H,R,H);seg(0,H-R,0,R)
arc(0,R,k,k,R,0);arc(W-R,0,W-k,k,W,R);arc(W,H-R,W-k,H-k,W-R,H);arc(R,H,k,H-k,0,H-R)
for i,(x,y) in enumerate(HOLES):
    f=pcbnew.FootprintLoad(LIB+"MountingHole.pretty","MountingHole_3.2mm_M3"); f.SetFPIDAsString("pendant:MountingHole_3.2mm_M3"); f.SetReference(f"H{i+1}"); f.SetValue("M3"); b.Add(f); f.SetPosition(P(x,y)); f.Reference().SetVisible(False); f.Value().SetVisible(False)
for i,(x,y) in enumerate(HOLES):   # pas de cuivre sous la tete des vis
    z=pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetZoneName(f"VIS_H{i+1}")
    l=pcbnew.LSET(); [l.AddLayer(q) for q in(pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu)]; z.SetLayerSet(l); o=z.Outline(); o.NewOutline()
    for k_ in range(24): o.Append(MM(OX+x+3.4*math.cos(k_*math.pi/12)),MM(OY+y+3.4*math.sin(k_*math.pi/12)))
    b.Add(z)
# 4 couches : signaux / masse / 5 V et 24 V / signaux
b.SetCopperLayerCount(4); b.SetLayerType(pcbnew.In1_Cu,pcbnew.LT_POWER); b.SetLayerType(pcbnew.In2_Cu,pcbnew.LT_POWER)
FULL=((0.5,0.5),(W-0.5,0.5),(W-0.5,H-0.5),(0.5,H-0.5))
XD=W-8.8   # bande 24 V au bord droit
P24=((0.5,57.9),(43.9,57.9),(43.9,77.6),(XD,77.6),(XD,44.2),(149.0,44.2),(149.0,38.2),(XD,38.2),(XD,8.8),(W-0.5,8.8),(W-0.5,H-0.5),(41.5,H-0.5),(41.5,80.0),(31.0,80.0),(31.0,65.8),(0.5,65.8))
GAU=((0.5,66.4),(30.4,66.4),(30.4,80.6),(40.9,80.6),(40.9,H-0.5),(0.5,H-0.5))   # sous la boucle d'arret : masse, pas de 24 V
P5=((0.5,0.5),(W-0.5,0.5),(W-0.5,8.2),(XD-.6,8.2),(XD-.6,37.6),(148.4,37.6),(148.4,44.8),(XD-.6,44.8),(XD-.6,77.0),(44.5,77.0),(44.5,57.3),(0.5,57.3))
for l,nn,pts,nom in ((pcbnew.F_Cu,"GND",FULL,"MASSE_DESSUS"),(pcbnew.In1_Cu,"GND",FULL,"PLAN_MASSE"),(pcbnew.B_Cu,"GND",FULL,"MASSE_DESSOUS"),(pcbnew.In2_Cu,"+5V",P5,"PLAN_5V"),(pcbnew.In2_Cu,"+24V",P24,"PLAN_24V"),(pcbnew.In2_Cu,"GND",GAU,"MASSE_ARRET")):
    z=pcbnew.ZONE(b); z.SetLayer(l); z.SetNet(net(nn)); o=z.Outline(); o.NewOutline()
    for x,y in pts: o.Append(MM(OX+x),MM(OY+y))
    z.SetLocalClearance(MM(0.32)); z.SetMinThickness(MM(0.25)); z.SetThermalReliefGap(MM(0.3)); z.SetThermalReliefSpokeWidth(MM(0.5)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); z.SetZoneName(nom); b.Add(z)
# pas de pastille inutile dans les couches internes : les plans restent continus entre les broches
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH: p.SetRemoveUnconnected(True); p.SetKeepTopBottom(True)
import silk; silk.draw(b,text,C,pcbnew)
b.Save("pendant.kicad_pcb")
print("composants",len(C),"nets",len(nets))
