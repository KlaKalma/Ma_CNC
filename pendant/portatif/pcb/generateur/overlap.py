import pcbnew,itertools
b=pcbnew.LoadBoard("pendant.kicad_pcb"); fs=list(b.GetFootprints())
o=40
def bb(f):
    c=f.GetCourtyard(pcbnew.F_CrtYd)
    if c.OutlineCount()==0: return None
    r=c.BBox(); return [pcbnew.ToMM(v) for v in (r.GetLeft(),r.GetTop(),r.GetRight(),r.GetBottom())]
B={f.GetReference():bb(f) for f in fs}
for f in fs: f.BuildCourtyardCaches() if hasattr(f,'BuildCourtyardCaches') else None
B={f.GetReference():bb(f) for f in fs}
under={'U1'}
for (a,x),(c,y) in itertools.combinations(B.items(),2):
    if not x or not y: continue
    dx=min(x[2],y[2])-max(x[0],y[0]); dy=min(x[3],y[3])-max(x[1],y[1])
    if dx>0.05 and dy>0.05: print(a,c,"%.1f x %.1f"%(dx,dy))
for r,x in B.items():
    if x and (x[0]<o or x[1]<o or x[2]>o+140 or x[3]>o+90): print("hors carte",r,[round(v-o,1) for v in x])
