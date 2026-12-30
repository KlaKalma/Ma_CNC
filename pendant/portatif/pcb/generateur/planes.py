import pcbnew,collections,math,sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.ToMM
A=167*89
Z={}
for z in [q_ for q_ in b.Zones() if not q_.GetIsRuleArea()]:
    p=z.GetFilledPolysList(z.GetLayer()); Z.setdefault((b.GetLayerName(z.GetLayer()),z.GetNetname()),p); print(b.GetLayerName(z.GetLayer()),z.GetNetname(),"morceaux",p.OutlineCount(),"aire %.0f mm2 = %.0f %%"%(p.Area()/1e12,100*p.Area()/1e12/A))
c=collections.Counter(); L=collections.Counter(); hors=collections.Counter(); nv=0; split=set()
g=Z[("In1.Cu","GND")]; p5=Z[("In2.Cu","+5V")]; p24=Z[("In2.Cu","+24V")]
for t in b.GetTracks():
    if t.GetClass()=="PCB_VIA": nv+=1; continue
    l=b.GetLayerName(t.GetLayer()); L[l]+=mm(t.GetLength()); n=max(1,int(mm(t.GetLength())/0.25))
    s,e=t.GetStart(),t.GetEnd(); prev=None
    for i in range(n):
        f=(i+.5)/n; q=pcbnew.VECTOR2I(int(s.x+(e.x-s.x)*f),int(s.y+(e.y-s.y)*f))
        c["pt"]+=1
        if not g.Contains(q): hors[t.GetNetname()]+=1
        if l=="B.Cu":
            w="5" if p5.Contains(q) else "24" if p24.Contains(q) else None
            if w and prev and w!=prev: split.add(t.GetNetname())
            prev=w or prev
print("pistes (mm)",{k:round(v) for k,v in L.items()},"vias",nv); print("points de piste hors plan de masse : %.1f %%"%(100*sum(hors.values())/c["pt"]),hors.most_common(6)); print("dessous, a cheval sur la coupure 5V/24V :",sorted(split))
# plus grand trou du plan de masse : distance max a un cuivre de masse
import numpy as np
from math import hypot
bad=0;tot=0;mx=0
for i in range(2,334):
    for j in range(2,178):
        x,y=40+i*.5,40+j*.5; q=pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)); tot+=1
        if not g.Contains(q): bad+=1
print("surface sans plan de masse : %.1f %% (trous des broches)"%(100*bad/tot))
G={"moteur":{"UH","UL","VH","VL","WH","WL","MOT_U","MOT_V","MOT_W"},"analogique":{"POT_W","POT_ADC","SENSE_ADC"},"codeur":{"ENC_CLK","ENC_DO","ENC_CSN"},"ecrans":{"SPI_SCK","SPI_MOSI","LCD1_SCK","LCD1_MOSI","LCD2_SCK","LCD2_MOSI"}}
S=collections.defaultdict(list)
for t in b.GetTracks():
    if t.GetClass()!="PCB_VIA":
        for k,v in G.items():
            if t.GetNetname() in v: S[k].append(t)
def paral(a,b_):
    r=0
    for t in a:
        n=max(1,int(mm(t.GetLength())/0.5))
        for i in range(n):
            f=(i+.5)/n; q=pcbnew.VECTOR2I(int(t.GetStart().x+(t.GetEnd().x-t.GetStart().x)*f),int(t.GetStart().y+(t.GetEnd().y-t.GetStart().y)*f))
            if any(o.GetLayer()==t.GetLayer() and o.HitTest(q,pcbnew.FromMM(0.9)) for o in b_): r+=mm(t.GetLength())/n
    return round(r,1)
for x,y in(("analogique","moteur"),("codeur","moteur"),("analogique","ecrans"),("codeur","ecrans"),("ecrans","moteur")): print(x,"a moins de 0,9 mm de",y,":",paral(S[x],S[y]),"mm")
