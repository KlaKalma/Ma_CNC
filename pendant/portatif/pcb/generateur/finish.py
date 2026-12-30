import pcbnew,sys,re,sesimp,stitch,collections
src,ses,out=sys.argv[1:4]
b=pcbnew.LoadBoard(src)
for t in list(b.GetTracks()): b.Delete(t)
print("ses",sesimp.load(b,ses))
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(out); import subprocess; print(subprocess.run([sys.executable,'stitch_run.py',out],capture_output=True,text=True).stdout)
def bridge(b):
    """relie les ilots de masse isoles au plan principal par un via"""
    MM=pcbnew.FromMM; zs={z.GetLayer():z for z in b.Zones() if z.GetNetname()=="GND"}; g=b.FindNet("GND"); outs=[]
    for l,z in zs.items():
        P=z.GetFilledPolysList(l)
        for i in range(P.OutlineCount()): q=pcbnew.SHAPE_POLY_SET(P.Outline(i)); outs.append((l,q,P,i))
    par=list(range(len(outs)))
    def fd(i):
        while par[i]!=i: i=par[i]
        return i
    pts=[p.GetPosition() for p in b.GetPads() if p.GetNetname()=="GND"]+[t.GetPosition() for t in b.GetTracks() if t.GetClass()=="PCB_VIA" and t.GetNetname()=="GND"]
    def touch(o,c): 
        l,q,P,i=o; return any(q.Contains(pcbnew.VECTOR2I(c.x+MM(dx),c.y+MM(dy))) for dx,dy in((0,0),(1.25,0),(-1.25,0),(0,1.25),(0,-1.25),(1.6,0),(-1.6,0),(0,1.6),(0,-1.6)))
    for c in pts:
        h=[i for i,o in enumerate(outs) if touch(o,c)]
        for j in h[1:]: par[fd(j)]=fd(h[0])
    area=collections.Counter()
    for i,o in enumerate(outs): area[fd(i)]+=o[1].Area()
    main=area.most_common(1)[0][0]; n=0; rest=[r for r in area if r!=main]
    ring=[(0,0)]+[(.66*a,.66*c) for a,c in((1,0),(-1,0),(0,1),(0,-1),(.7,.7),(-.7,.7),(.7,-.7),(-.7,-.7))]
    pads=list(b.GetPads())
    for r in rest:
        ok=False
        for i,o in enumerate(outs):
            if fd(i)!=r: continue
            bb=o[1].BBox(); y=bb.GetTop()
            while y<bb.GetBottom() and not ok:
                x=bb.GetLeft()
                while x<bb.GetRight() and not ok:
                    ps=[pcbnew.VECTOR2I(int(x+MM(dx)),int(y+MM(dy))) for dx,dy in ring]
                    if all(o[1].Contains(p) for p in ps) and any(fd(j)==main and q[0]!=o[0] and all(q[1].Contains(p) for p in ps) for j,q in enumerate(outs)) and all((p.GetPosition()-ps[0]).EuclideanNorm()>MM(1.6) for p in pads):
                        v=pcbnew.PCB_VIA(b); v.SetPosition(ps[0]); v.SetWidth(MM(.8)); v.SetDrill(MM(.4)); v.SetNet(g); b.Add(v); ok=True; n+=1
                    x+=MM(.4)
                y+=MM(.4)
        if not ok: print("ilot sans via possible, aire mm2",area[r]/1e12, [ (o[0],round(pcbnew.ToMM(o[1].BBox().GetCenter().x)-40,1),round(pcbnew.ToMM(o[1].BBox().GetCenter().y)-40,1)) for i,o in enumerate(outs) if fd(i)==r])
    return n,len(rest)
full=set()
for k in range(6):
    b=pcbnew.LoadBoard(out); pcbnew.WriteDRCReport(b,"drc.txt",pcbnew.EDA_UNITS_MILLIMETRES,True); t=open("drc.txt").read()
    bad=set()
    for blk in re.findall(r'\[unconnected_items\].*?(?=\n\[|\Z)',t,re.S): bad|=set(re.findall(r'PTH pad (\w+) \[GND\] of (\w+)',blk))
    bad-=full
    if not bad:
        if 'unconnected_items' not in t: break
        r=bridge(b); print('ilots relies',r)
        if not r[0]: break
        pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(out); continue
    for f in b.GetFootprints():
        for p in f.Pads():
            if (p.GetNumber(),f.GetReference()) in bad: p.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    full|=bad; pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(out)
print("raccord plein :",sorted(full)); print(collections.Counter(re.findall(r'^\[(\w+)\]',t,re.M)),re.findall(r'\*\* Found.*unconn.*',t))
