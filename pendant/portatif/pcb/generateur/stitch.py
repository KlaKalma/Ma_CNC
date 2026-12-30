import pcbnew
def add(b,step=9.0):
    ox=oy=40.0; MM=pcbnew.FromMM; g=b.FindNet("GND"); zs={z.GetLayer():z for z in b.Zones() if z.GetNetname()=="GND"}
    P={l:zs[l].GetFilledPolysList(l) for l in zs}; n=0
    items=[t for t in b.GetTracks()]; pads=list(b.GetPads()); draws=[d for f in b.GetFootprints() for d in f.GraphicalItems()]
    y=4.5
    while y<88:
        x=4.5
        while x<138:
            c=pcbnew.VECTOR2I(MM(ox+x),MM(oy+y)); ok=True
            for l,pp in P.items():
                for dx,dy in((0,0),(.75,0),(-.75,0),(0,.75),(0,-.75),(.55,.55),(-.55,.55),(.55,-.55),(-.55,-.55)):
                    if not pp.Contains(pcbnew.VECTOR2I(c.x+MM(dx),c.y+MM(dy))): ok=False;break
                if not ok: break
            if ok and any((p.GetPosition()-c).EuclideanNorm()<MM(2.6) for p in pads): ok=False
            if ok:
                for f in b.GetFootprints():
                    for t in [f.Reference()]:
                        if t.IsVisible() and t.GetBoundingBox().Contains(c): ok=False
                for d in b.GetDrawings():
                    if d.GetClass()=="PCB_TEXT" and d.GetLayer()==pcbnew.F_SilkS and d.GetBoundingBox().Inflate(MM(.4)) .Contains(c) : ok=False
            if ok:
                v=pcbnew.PCB_VIA(b); v.SetPosition(c); v.SetWidth(MM(.8)); v.SetDrill(MM(.4)); v.SetNet(g); b.Add(v); n+=1
            x+=step
        y+=step
    return n
