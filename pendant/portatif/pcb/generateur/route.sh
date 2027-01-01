#!/bin/bash
set -e
python3 - <<'P'
import pcbnew
b=pcbnew.LoadBoard("pendant.kicad_pcb")
def keep(x0,y0,x1,y1,ls):
    z=pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowCopperPour(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    l=pcbnew.LSET(); [l.AddLayer(q) for q in ls]; z.SetLayerSet(l); o=z.Outline(); o.NewOutline()
    for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1)): o.Append(pcbnew.FromMM(40+x),pcbnew.FromMM(40+y))
    b.Add(z)
FB=(pcbnew.F_Cu,pcbnew.B_Cu)
keep(3,0,165,1.35,FB); keep(3,88.75,165,90,FB); keep(0,3,1.3,87,FB); keep(166.7,3,168,87,FB)   # rien au bord
keep(21.4,86.1,39.7,89.5,(pcbnew.B_Cu,))   # couloir reserve a la boucle d'arret
print("dsn",pcbnew.ExportSpecctraDSN(b,"pendant.dsn"))
P
rm -f pendant.ses
timeout ${2:-500} java -Djava.awt.headless=true -jar /home/claude/ext/fr/freerouting-2.1.0.jar --gui.enabled=false -da -de pendant.dsn -do pendant.ses -mp ${1:-60} --router.max_passes=${1:-60} --router.optimizer.max_passes=${3:-3} --router.job_timeout=${4:-00:08:30} --usage_and_diagnostic_data.disable_analytics=true > fr.log 2>&1 || true
tail -5 fr.log; ls -la pendant.ses
