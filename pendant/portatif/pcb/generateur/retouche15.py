"""Petits deplacements apres routage : les pistes suivent."""
import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.ToMM; F=pcbnew.FromMM
dep=[]
for r,dy in(("C15",.14),("C16",.14),("D2",-.2),("C4",-.15)):
    f=b.FindFootprintByReference(r)
    for p in f.Pads(): dep.append((mm(p.GetPosition().x),mm(p.GetPosition().y),dy,p.GetNetname()))
    q=f.GetPosition(); f.SetPosition(pcbnew.VECTOR2I(q.x,q.y+F(dy)))
def mv(q,n):
    x,y=mm(q.x),mm(q.y)
    for a,c,dy,m in dep:
        if m==n and abs(x-a)+abs(y-c)<.2: return pcbnew.VECTOR2I(q.x,q.y+F(dy))
    return q
import math
def dist(t,x,y):
    a,c=t.GetStart(),t.GetEnd(); ax,ay,cx,cy=map(mm,(a.x,a.y,c.x,c.y)); L=(cx-ax)**2+(cy-ay)**2; u=0 if L==0 else max(0,min(1,((x-ax)*(cx-ax)+(y-ay)*(cy-ay))/L)); return math.hypot(ax+u*(cx-ax)-x,ay+u*(cy-ay)-y)
for t in list(b.GetTracks()):
    if t.GetNetname()=="SENSE_ADC" and t.GetClass()!="PCB_VIA" and any(abs(mm(q.x)-76.6)+abs(mm(q.y)-58.2)<.35 for q in(t.GetStart(),t.GetEnd())): print("bout2"); b.Delete(t); continue
    if t.GetNetname()=="SR_DOUT" and t.GetClass()!="PCB_VIA" and any(abs(mm(q.x)-105.41)+abs(mm(q.y)-55.65)<.02 for q in(t.GetStart(),t.GetEnd())): print("bout"); b.Delete(t); continue
    if t.GetClass()=="PCB_VIA":
        if t.GetNetname()=="ENC_CLK" and mm(t.GetPosition().y)<41: t.SetWidth(F(.6)); t.SetDrill(F(.3))
        continue
    for x,y,dy,m in dep:
        if t.GetNetname()!=m and dist(t,x,y+dy)<.8+.27+mm(t.GetWidth())/2: print("retire",t.GetNetname(),t.GetLayerName()); b.Delete(t); break
for t in b.GetTracks():
    n=t.GetNetname()
    if t.GetClass()=="PCB_VIA": t.SetPosition(mv(t.GetPosition(),n))
    else: t.SetStart(mv(t.GetStart(),n)); t.SetEnd(mv(t.GetEnd(),n))
b.Save(sys.argv[2])
