"""Reprend les textes et empreintes de build_pcb.py en gardant les pistes deja routees."""
import pcbnew,sys
a=pcbnew.LoadBoard(sys.argv[1]); b=pcbnew.LoadBoard("pendant.kicad_pcb")
for t in a.GetTracks():
    n=t.GetNetname()
    if t.GetClass()=="PCB_VIA": k=pcbnew.PCB_VIA(b); k.SetPosition(t.GetPosition()); k.SetDrill(t.GetDrill())
    else: k=pcbnew.PCB_TRACK(b); k.SetStart(t.GetStart()); k.SetEnd(t.GetEnd()); k.SetLayer(t.GetLayer())
    k.SetWidth(t.GetWidth()); k.SetNet(b.FindNet(n)); b.Add(k)
full={(f.GetReference(),p.GetNumber()) for f in a.GetFootprints() for p in f.Pads() if p.GetZoneConnection()==pcbnew.ZONE_CONNECTION_FULL}
for f in b.GetFootprints():
    for p in f.Pads():
        if (f.GetReference(),p.GetNumber()) in full: p.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2]); b=pcbnew.LoadBoard(sys.argv[2]); pcbnew.WriteDRCReport(b,"drc.txt",pcbnew.EDA_UNITS_MILLIMETRES,True)
