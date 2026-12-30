#!/bin/bash
set -e
python3 - <<'P'
import pcbnew
b=pcbnew.LoadBoard("pendant.kicad_pcb")
print("dsn",pcbnew.ExportSpecctraDSN(b,"pendant.dsn"))
P
rm -f pendant.ses
timeout ${2:-500} java -Djava.awt.headless=true -jar /home/claude/ext/fr/freerouting-2.1.0.jar --gui.enabled=false -da -de pendant.dsn -do pendant.ses -mp ${1:-60} --router.max_passes=${1:-60} --router.optimizer.max_passes=${3:-3} --router.job_timeout=${4:-00:09:00} --usage_and_diagnostic_data.disable_analytics=true > fr.log 2>&1 || true
tail -5 fr.log; ls -la pendant.ses
