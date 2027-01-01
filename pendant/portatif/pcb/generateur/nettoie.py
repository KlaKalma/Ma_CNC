"""Retire les vias de masse que le controle signale trop pres d'une piste."""
import pcbnew,re,sys
b=pcbnew.LoadBoard(sys.argv[1]); t=open("drc.txt").read(); P=set()
for blk in re.findall(r'\[(?:clearance|hole_clearance|copper_edge_clearance)\].*?(?=\n\[|\Z)',t,re.S): P|={(float(x),float(y)) for x,y in re.findall(r'@\(([\d.]+) mm, ([\d.]+) mm\): Via \[GND\]',blk)}
for v in list(b.GetTracks()):
    if v.GetClass()=="PCB_VIA" and v.GetNetname()=="GND" and any(abs(pcbnew.ToMM(v.GetPosition().x)-x)+abs(pcbnew.ToMM(v.GetPosition().y)-y)<.01 for x,y in P): b.Delete(v); print("via retire",P)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2]); b=pcbnew.LoadBoard(sys.argv[2]); pcbnew.WriteDRCReport(b,"drc.txt",pcbnew.EDA_UNITS_MILLIMETRES,True)
