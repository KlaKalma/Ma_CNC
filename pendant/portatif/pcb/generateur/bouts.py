import pcbnew,re
mm=pcbnew.ToMM; b=pcbnew.LoadBoard("routed.kicad_pcb")
# bouts de piste qui ne menent nulle part : retires seulement si rien ne se deconnecte
def libres(): b.BuildConnectivity(); return b.GetConnectivity().GetUnconnectedCount(False)
pcbnew.WriteDRCReport(b,"drc.txt",pcbnew.EDA_UNITS_MILLIMETRES,True); t=open("drc.txt").read(); base=libres()
for x,y,net in re.findall(r'\[track_dangling\].*?@\(([\d.]+) mm, ([\d.]+) mm\): Track \[([^\]]+)\]',t,re.S):
    for k in list(b.GetTracks()):
        if k.GetClass()=="PCB_TRACK" and k.GetNetname()==net and mm(k.GetLength())<1 and min(abs(mm(q.x)-float(x))+abs(mm(q.y)-float(y)) for q in(k.GetStart(),k.GetEnd()))<.01:
            b.Remove(k)
            if libres()>base: b.Add(k)
            else: print("bout retire",net)
b.Save("f0.kicad_pcb"); import shutil,os; shutil.copy("pendant.kicad_pro","f0.kicad_pro"); os._exit(0)
