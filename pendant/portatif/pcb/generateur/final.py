"""Projet KiCad propre : carte liee au schema, bibliotheque tiree de la carte, empilage JLCPCB, classes de nets."""
import pcbnew,json,re,uuid,glob,os,sys
from design import C
U=lambda s: str(uuid.uuid5(uuid.NAMESPACE_URL,"pendant-cnc/"+s)); mm=pcbnew.ToMM
loc=json.load(open("noms_nets.json")); OUT="pendant_final.kicad_pcb"
b=pcbnew.LoadBoard("f0.kicad_pcb")
# feuille et uuid de chaque symbole, lus dans le schema
lieu={}
for f in glob.glob("*.kicad_sch"):
    t=open(f).read()
    for blk in re.split(r'\n\(symbol \(lib_id ',t)[1:]:
        u=re.search(r'\(uuid ([0-9a-f-]{36})\)',blk); r=re.search(r'\(property "Reference" "([^"]+)"',blk)
        if r and not r[1].startswith("#"): lieu[r[1]]=(f,u[1])
root=open("pendant.kicad_sch").read(); feuille={}
for blk in re.split(r'\n\(sheet ',root)[1:]:
    fn=re.search(r'"Sheet ?file" "([^"]+)"',blk)[1]; feuille[fn]=(re.search(r'\(uuid ([0-9a-f-]{36})\)',blk)[1],re.search(r'"Sheet ?name" "([^"]+)"',blk)[1])
manque=[]
for f in b.GetFootprints():
    if f.GetReference().startswith("TP"): f.SetAttributes(f.GetAttributes()|pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES)
for f in b.GetFootprints():
    r=f.GetReference()
    if r not in lieu: manque.append(r); continue
    fi,u=lieu[r]; f.SetPath(pcbnew.KIID_PATH("/"+(feuille[fi][0]+"/" if fi in feuille else "")+u))
    if fi in feuille: f.SetProperty("Sheetfile",fi); f.SetProperty("Sheetname",feuille[fi][1])
print("empreintes sans symbole",manque)
# bibliotheque = copie exacte de ce qui est sur la carte
vus=set()
for x in glob.glob("pendant.pretty/*"): os.remove(x)
for f in b.GetFootprints():
    n=str(f.GetFPID().GetLibItemName())
    if n in vus: continue
    vus.add(n); g=pcbnew.Cast_to_FOOTPRINT(f.Duplicate()); 
    if g.IsFlipped(): g.Flip(g.GetPosition(),False)
    g.SetOrientationDegrees(0); g.SetPosition(pcbnew.VECTOR2I(0,0)); g.SetReference("REF**"); g.SetPath(pcbnew.KIID_PATH())
    for p in g.Pads(): p.SetNetCode(0); p.SetZoneConnection(pcbnew.ZONE_CONNECTION_INHERITED)
    pcbnew.FootprintSave("pendant.pretty",g)
# champs du schema recopies dans les empreintes (controle de concordance de KiCad 8 et plus)
for f in b.GetFootprints():
    d=C.get(f.GetReference(),{"desc":"Trou de fixation M3","mpn":""})
    if d["desc"]: f.SetProperty("ki_description",d["desc"])
    if d["mpn"]: f.SetProperty("MPN",d["mpn"])
# pastilles libres : meme nom de net que dans le schema, pour que le controle schema/carte de KiCad soit muet
libre={}
for m in re.finditer(r'\(net \(code "\d+"\) \(name "(unconnected-[^"]+)"\)(.*?)(?=\n    \(net |\Z)',open("sch.net").read(),re.S):
    for r,p in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)',m[2]): libre[(r,p)]=m[1]
n_=0
for f in b.GetFootprints():
    for p in f.Pads():
        k=(f.GetReference(),p.GetNumber())
        if k in libre and not p.GetNetname():
            q=b.FindNet(libre[k])
            if q is None: q=pcbnew.NETINFO_ITEM(b,libre[k]); b.Add(q)
            p.SetNet(q); n_+=1
print("pastilles libres nommees",n_,"sur",len(libre))
b.Save(OUT); t=open(OUT).read()
t=re.sub(r'\(net (\d+) "([^"]*)"\)',lambda m:f'(net {m[1]} "{loc.get(m[2],m[2])}")',t); t=re.sub(r'\(net_name "([^"]*)"\)',lambda m:f'(net_name "{loc.get(m[1],m[1])}")',t)
EMP='''(stackup
      (layer "F.SilkS" (type "Top Silk Screen") (color "White"))
      (layer "F.Paste" (type "Top Solder Paste"))
      (layer "F.Mask" (type "Top Solder Mask") (color "Green") (thickness 0.01))
      (layer "F.Cu" (type "copper") (thickness 0.035))
      (layer "dielectric 1" (type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02))
      (layer "In1.Cu" (type "copper") (thickness 0.0152))
      (layer "dielectric 2" (type "core") (thickness 1.065) (material "FR4") (epsilon_r 4.6) (loss_tangent 0.02))
      (layer "In2.Cu" (type "copper") (thickness 0.0152))
      (layer "dielectric 3" (type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02))
      (layer "B.Cu" (type "copper") (thickness 0.035))
      (layer "B.Mask" (type "Bottom Solder Mask") (color "Green") (thickness 0.01))
      (layer "B.Paste" (type "Bottom Solder Paste"))
      (layer "B.SilkS" (type "Bottom Silk Screen") (color "White"))
      (copper_finish "HAL lead-free")
      (dielectric_constraints no)
    )
    '''
t=re.sub(r'\(stackup.*?\n    \)\n\s*','',t,flags=re.S); t=t.replace("(setup\n    ","(setup\n    "+EMP,1)
t=re.sub(r'\(title_block.*?\n  \)\n','',t,flags=re.S); t=re.sub(r'(\(paper "[^"]+"\)\n)',r'\1  (title_block (title "Pendant CNC - carte principale") (date "2026-12-30") (rev "1.6"))\n',t,count=1)
open(OUT,"w").write(t)
pro=json.load(open("pendant.kicad_pro")); 
for p in pro["net_settings"]["netclass_patterns"]: p["pattern"]=loc.get(p["pattern"],p["pattern"])
pro["sheets"]=[[re.search(r'\(uuid ([0-9a-f-]{36})\)',root)[1],""]]+[[u,n] for u,n in feuille.values()]
pro["schematic"]={"legacy_lib_dir":"","legacy_lib_list":[]}; pro["libraries"]={"pinned_footprint_libs":["pendant"],"pinned_symbol_libs":["pendant"]}
json.dump(pro,open("pendant_final.kicad_pro","w"),indent=2,ensure_ascii=False)
d=open("pendant.kicad_dru").read()
for a in("+24V_IN","+24V_F"): d=d.replace(f"'{a}'",f"'{loc.get(a,a)}'")
open("pendant_final.kicad_dru","w").write(d)
b=pcbnew.LoadBoard(OUT); pcbnew.WriteDRCReport(b,"drc.txt",pcbnew.EDA_UNITS_MILLIMETRES,True)
import collections; print(collections.Counter(re.findall(r'^\[(\w+)\]',open("drc.txt").read(),re.M)), re.findall(r'Found (\d+) unconnected',open("drc.txt").read()))
