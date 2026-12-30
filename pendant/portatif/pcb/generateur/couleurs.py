"""Vue coloree par fonction, couche par couche. usage : couleurs.py carte.kicad_pcb sortie.svg"""
import pcbnew,sys,html,re,collections
from design import C
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.ToMM; X=lambda v:round(mm(v)-40,2)
G=collections.OrderedDict([("gnd","#8b949a"),("v24","#8a4b1f"),("v5","#f08a00"),("v33","#d9b400"),("lien","#4d5a63"),("mol","#7f9200"),("lum","#e5368a"),("btn","#0f8f49"),("ecr","#0a5be0"),("cod","#00a3b8"),("mot","#7a2bc4"),("au","#e00b0b")])
def grp(n):
    n=n.split("/")[-1]
    if n=="GND": return "gnd"
    if n.startswith("+24V"): return "v24"
    if n.startswith("+5V"): return "v5"
    if n.startswith("+3V3"): return "v33"
    if n.startswith("AU_"): return "au"
    if n.startswith("LIEN"): return "lien"
    if n.startswith(("JOG","POT")): return "mol"
    if n.startswith(("VOY","LV_","LED_","H_")) or n=="SR_DOUT": return "lum"
    if n.startswith("ENC_"): return "cod"
    if n.startswith(("SPI_","LCD")): return "ecr"
    if n in("UH","UL","VH","VL","WH","WL","DIAG","SENSE","SENSE_ADC") or n.startswith("MOT_"): return "mot"
    if not n or n.startswith("unconnected"): return "nc"
    return "btn"
NOM={"U1":"STM32","U2":"TMC6300","U3":"74HC165","U4":"74HC165","U8":"74HC165","U9":"74HC165","U5":"3,3 > 5 V","U6":"Voyants","U7":"3,3 V","PS1":"24 > 5 V"}
LAY=[("l4",pcbnew.B_Cu,"4  Dessous : pistes et masse"),("l3",pcbnew.In2_Cu,"3  Alimentations : 5 V et 24 V"),("l2",pcbnew.In1_Cu,"2  Masse"),("l1",pcbnew.F_Cu,"1  Dessus : pistes et masse")]
def poly(ps):
    ps.Simplify(pcbnew.SHAPE_POLY_SET.PM_FAST); d=[]
    def ch(c):
        p=[(X(c.CPoint(i).x),X(c.CPoint(i).y)) for i in range(c.PointCount())]; q=p[:1]
        for i in range(1,len(p)-1):   # retire les points presque alignes
            (x0,y0),(x1,y1),(x2,y2)=q[-1],p[i],p[i+1]; L=((x2-x0)**2+(y2-y0)**2)**.5 or 1
            if abs((x2-x0)*(y0-y1)-(x0-x1)*(y2-y0))/L>.03: q.append(p[i])
        q+=p[-1:]; return "M"+"L".join(f"{x:g} {y:g}" for x,y in q)+"Z"
    for i in range(ps.OutlineCount()):
        d.append(ch(ps.Outline(i)))
        for h in range(ps.HoleCount(i)): d.append(ch(ps.Hole(i,h)))
    return "".join(d)
svg={}
for key,l,tit in LAY:
    o=['<rect class="fond" width="168" height="90" rx="3"/>']; Z=collections.defaultdict(list); T=collections.defaultdict(lambda: collections.defaultdict(list)); V=collections.defaultdict(list)
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(l): Z[grp(z.GetNetname())].append(poly(pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(l))))
    for t in b.GetTracks():
        g=grp(t.GetNetname()); p=t.GetStart()
        if t.GetClass()=="PCB_VIA": V[g].append((X(p.x),X(p.y),round(mm(t.GetWidth())/2,2)))
        elif t.GetLayer()==l: q=t.GetEnd(); T[g][round(mm(t.GetWidth()),2)].append(f"M{X(p.x):g} {X(p.y):g}L{X(q.x):g} {X(q.y):g}")
    P=collections.defaultdict(list)
    for f in b.GetFootprints():
        for p in f.Pads():
            if not p.IsOnLayer(l): continue
            bb=p.GetBoundingBox(); w,h=mm(bb.GetWidth()),mm(bb.GetHeight()); c=p.GetPosition()
            if p.GetShape()==pcbnew.PAD_SHAPE_RECT: r=.15
            else: r=min(w,h)/2
            P[grp(p.GetNetname())].append(f'<rect x="{X(c.x)-w/2:.2f}" y="{X(c.y)-h/2:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r:.2f}"/>')
    for g in list(G)+["nc"]:
        s=""
        if Z[g]: s+=f'<path class="plan" fill-rule="evenodd" d="{"".join(Z[g])}"/>'
        for w,d in sorted(T[g].items()): s+=f'<path class="piste" stroke-width="{max(w,.42):g}" d="{"".join(d)}"/>'
        if V[g]: s+='<g class="via">'+"".join(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}"/>' for x,y,r in V[g])+"</g>"
        if P[g]: s+='<g class="past">'+"".join(P[g])+"</g>"
        if s: o.append(f'<g class="f {g}">{s}</g>')
    hs="".join(f'<circle cx="{X(p.GetPosition().x):g}" cy="{X(p.GetPosition().y):g}" r="{mm(p.GetDrillSize().x)/2:.2f}"/>' for p in b.GetPads() if p.GetDrillSize().x)
    o.append(f'<g class="trou">{hs}</g><text class="nomc" x="2" y="97">{tit}</text>'); svg[key]="".join(o)
# composants
o=[]
for f in b.GetFootprints():
    r=f.GetReference(); f.BuildCourtyardCaches(); c=f.GetCourtyard(pcbnew.F_CrtYd)
    if c.OutlineCount()==0: continue
    bb=c.BBox(); x0,y0,x1,y1=[X(v) for v in(bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())]; d=C.get(r)
    if r[0]=="H": continue
    gs={grp(n) for n in (d["nets"].values() if d else [])}; fort=gs-{"gnd","v5","v33","v24"} or gs-{"gnd"} or gs
    if r in("U1",): fort=set(G)-{"v24"}
    if r in("J1",): fort|={"v24"}
    if r in("J15","J27"): fort|={"v24"}
    if r in("PS1","D3","JP1","U7"): fort=gs-{"gnd"}
    if r.startswith("TP"): cl="tp"
    elif r[0]=="J" and not r.startswith("JP"): cl="con"
    elif r[0]=="U" or r=="PS1": cl="puce"
    else: cl="pt"
    lab=(d or {}).get("label") or ""; nom=NOM.get(r,lab if cl=="con" else ""); w,h=x1-x0,y1-y0
    k=" ".join(sorted(fort)); tx=""
    if cl in("con","puce"):
        long_=max(w,h); vert=h>w*1.15; n1=r+(" "+nom if nom else ""); fs=min(2.3 if cl=="con" else 2.9,(long_-.6)/max(len(n1),1)*1.62); cx,cy=(x0+x1)/2,(y0+y1)/2
        if r=="U1": fs=4.4; n1="STM32G474 (carte WeAct)"; vert=False
        if r=="U2": fs=2.6; n1="TMC6300"; vert=False
        tx=f'<text x="{cx:.2f}" y="{cy:.2f}" style="font-size:{fs:.2f}px"'+(f' transform="rotate(-90 {cx:.2f} {cy:.2f})"' if vert else "")+f'>{html.escape(n1)}</text>'
    ds=html.escape((d or {}).get("desc","") or "",True); v=html.escape((d or {}).get("val","") or "",True)
    o.append(f'<g class="c {cl}" data-f="{k}" data-r="{r}" data-v="{v}" data-d="{ds}"><rect x="{x0:.2f}" y="{y0:.2f}" width="{w:.2f}" height="{h:.2f}" rx=".6"/>{tx}</g>')
o.sort(key=lambda s:{"pt":1,"tp":1}.get(re.search(r'class="c (\w+)"',s)[1],0)); svg["comp"]="".join(o)
STY=".fond{fill:#fff;stroke:#1c2226;stroke-width:.35}.piste{fill:none;stroke-linecap:round;stroke-linejoin:round}.trou circle{fill:#fff}.nomc{font:700 5px sans-serif;fill:#1c2226}.nc{color:#c5cacd}"+"".join(f".{g}{{color:{c}}}" for g,c in G.items())+".plan,.via,.past{fill:currentColor}.piste{stroke:currentColor}.c rect{fill:none;stroke:#1c2226;stroke-width:.18}.c text{font-family:sans-serif;font-weight:700;fill:#1c2226;text-anchor:middle;dominant-baseline:central}"
if __name__=="__main__":
    import json; json.dump(svg,open(sys.argv[2],"w")); print({k:len(v)//1024 for k,v in svg.items()},"ko", collections.Counter(re.findall(r'class="f (\w+)"'," ".join(svg.values()))))
