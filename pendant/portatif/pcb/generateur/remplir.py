import pcbnew,sys,math
MM=pcbnew.FromMM; mm=pcbnew.ToMM
b=pcbnew.LoadBoard(sys.argv[1]); g=b.FindNet("GND")
outer=[z for z in b.Zones() if z.GetNetname()=="GND" and z.GetLayer() in(pcbnew.F_Cu,pcbnew.B_Cu)]
total=0
for tour in range(3):
    for z in outer: z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pads=[(p.GetPosition(),max(p.GetSize().x,p.GetSize().y)/2 if p.GetShape() in(pcbnew.PAD_SHAPE_CIRCLE,pcbnew.PAD_SHAPE_OVAL) else math.hypot(p.GetSize().x,p.GetSize().y)/2,p.GetNetname(),p) for p in b.GetPads()]
    trk=[t for t in b.GetTracks() if t.GetClass()!="PCB_VIA"]; vias=[t for t in b.GetTracks() if t.GetClass()=="PCB_VIA"]
    texts=[d.GetBoundingBox() for d in b.GetDrawings() if d.GetClass()=="PCB_TEXT" and d.GetLayer()==pcbnew.F_SilkS]
    def libre(c,strict):
        for p,r,n,_ in pads:
            if (p-c).EuclideanNorm()<r+MM(.4+.33): return False
        for v in vias:
            if (v.GetPosition()-c).EuclideanNorm()<MM(.4+.4+(.33 if v.GetNetname()!="GND" else .25)): return False
        for t in trk:
            if t.GetNetname()!="GND" and t.HitTest(c,MM(.4+.33)): return False
        return not(strict and any(x.Contains(c) for x in texts))
    n=0
    for z in outer:
        P=z.GetFilledPolysList(z.GetLayer())
        for i in range(P.OutlineCount()):
            q=pcbnew.SHAPE_POLY_SET(P.Outline(i)); ar=q.Area()/1e12
            if ar<1.6: continue
            if any(v.GetNetname()=="GND" and q.Contains(v.GetPosition()) for v in vias): continue
            # une pastille GND dans ou contre l'ilot suffit
            tou=False
            for p,r,nn,pad in pads:
                if nn=="GND" and any(q.Contains(pcbnew.VECTOR2I(int(p.x+(r+MM(.45))*math.cos(a)),int(p.y+(r+MM(.45))*math.sin(a)))) for a in [k*math.pi/8 for k in range(16)]): tou=True;break
            if tou: continue
            bb=q.BBox(); best=None
            for strict in(True,False):
                y=bb.GetTop()
                while y<bb.GetBottom() and not best:
                    x=bb.GetLeft()
                    while x<bb.GetRight() and not best:
                        c=pcbnew.VECTOR2I(int(x),int(y))
                        if q.Contains(c) and libre(c,strict): best=c
                        x+=MM(.3)
                    y+=MM(.3)
                if best: break
            if best:
                v=pcbnew.PCB_VIA(b); v.SetPosition(best); v.SetWidth(MM(.8)); v.SetDrill(MM(.4)); v.SetNet(g); b.Add(v); vias.append(v); n+=1
    total+=n; print("tour",tour,"vias ajoutes",n)
    if not n: break
for z in outer: z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2])
b=pcbnew.LoadBoard(sys.argv[2]); pcbnew.WriteDRCReport(b,"drc.txt",pcbnew.EDA_UNITS_MILLIMETRES,True)
