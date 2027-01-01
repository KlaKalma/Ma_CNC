# suite.sh <carte routee> : nettoyage, liaisons manquantes, textes, masse, controle
cd /home/claude/pcb
python3 -c "
import pcbnew; b=pcbnew.LoadBoard('$1'); pcbnew.WriteDRCReport(b,'drc.txt',pcbnew.EDA_UNITS_MILLIMETRES,True)" 2>/dev/null
python3 build_pcb.py; cp drc.txt d0.txt
python3 nettoie.py $1 p0.kicad_pcb; python3 patch.py p0.kicad_pcb p1.kicad_pcb; python3 resilk.py p1.kicad_pcb p2.kicad_pcb; python3 remplir.py p2.kicad_pcb routed.kicad_pcb
grep -oE '^\[\w+\]' drc.txt | sort | uniq -c; grep -A4 "^\[\(unconn\|clear\|copper\|hole\|short\|silk\|track\)" drc.txt
