import pcbnew,re,sys
MM=pcbnew.FromMM; b=pcbnew.LoadBoard('e1/routed.kicad_pcb')
u=b.FindFootprintByReference('U1'); p3,p4=u.FindPadByNumber('3').GetPosition(),u.FindPadByNumber('4').GetPosition()
for t in list(b.GetTracks()):
    if t.GetClass()=='PCB_VIA' and abs(pcbnew.ToMM(t.GetPosition().x)-157.7227)<.01 and abs(pcbnew.ToMM(t.GetPosition().y)-54.8812)<.01: b.Delete(t); print('via retire')
lay=pcbnew.F_Cu if sys.argv[1]=='F' else pcbnew.B_Cu
s=pcbnew.PCB_TRACK(b); s.SetStart(p3); s.SetEnd(p4); s.SetLayer(lay); s.SetWidth(MM(.6)); s.SetNet(b.FindNet('+5V_MCU')); b.Add(s)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save('routed.kicad_pcb')
b=pcbnew.LoadBoard('routed.kicad_pcb'); pcbnew.WriteDRCReport(b,'drc.txt',pcbnew.EDA_UNITS_MILLIMETRES,True)
