import re,pcbnew,collections
from design import C
t=open("sch.net").read(); S={}
for blk in re.split(r'\(net \(code',t)[1:]:
    n=re.search(r'\(name "([^"]*)"\)',blk)[1]
    for r,p in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)',blk): S[(r,p)]=n
b=pcbnew.LoadBoard("routed.kicad_pcb"); P={}
for f in b.GetFootprints():
    for p in f.Pads():
        if f.GetReference()[0]!="H": P[(f.GetReference(),p.GetNumber())]=p.GetNetname()
bad=[(k,S.get(k),v) for k,v in P.items() if v and S.get(k)!=v]+[(k,v,P.get(k)) for k,v in S.items() if not v.startswith("unconnected") and P.get(k)!=v]
print("pastilles avec net",sum(1 for v in P.values() if v),"| noeuds schema",sum(1 for v in S.values() if not v.startswith("unconnected")),"| ecarts",len(bad),bad[:8])
nets=collections.Counter(v for v in P.values() if v); print("nets a une seule pastille :",[n for n,c in nets.items() if c<2])
w=collections.defaultdict(lambda:collections.Counter())
for x in b.GetTracks():
    if x.GetClass()=="PCB_TRACK": w[x.GetNetname()][round(pcbnew.ToMM(x.GetWidth()),2)]+=1
print("largeurs puissance :",{n:dict(w[n]) for n in("+24V_IN","+24V_F","+24V","+5V","MOT_U","MOT_V","MOT_W","+5V_MCU","+3V3","+3V3_LCD")})
# firmware <-> carte
fw={"UH":"A8","UL":"B13","VH":"A9","VL":"B14","WH":"A10","WL":"B15","DIAG":"B12","ENC_CLK":"B3","ENC_DO":"B4","ENC_CSN":"B10","SPI_SCK":"A5","SPI_MOSI":"A7","LCD1_CS":"A4","LCD_DC":"B0","LCD_RST":"B1"}
nm={v:k for k,v in C["U1"]["names"].items() if v not in("GND","3V3","5V")}
print("broches validees dans le firmware conservees :",all(P[("U1",str(nm[p]))]==n for n,p in fw.items()))
# comparaison a la netlist EasyEDA
import json
d=json.load(open("/home/claude/klakalma/ma_cnc/pendant/pcb/netlist_2026-11-01_12h58.enet"))["components"]
for c in d.values():
    if c["props"].get("Designator")=="DRV1":
        ren={"VM":"+5V","DIAG TMC":"DIAG","SEN TMC":"SENSE","+3.3V":"+3V3","$1N25":"MOT_U","$1N26":"MOT_V","$1N27":"MOT_W"}
        print("TMC6300 identique a ta netlist :",all(ren.get(p["net"],p["net"])==P[("U2",n)] for n,p in c["pinInfoMap"].items()))
