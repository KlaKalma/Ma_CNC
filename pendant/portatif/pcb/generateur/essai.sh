# essai.sh <dossier> <duree hh:mm:ss>
cd /home/claude/pcb; rm -f pendant.ses drc.txt routed.kicad_pcb; sed -i "s/job_timeout=\${4:-[0-9:]*}/job_timeout=\${4:-$2}/" route.sh
./route.sh 60 1700 > /dev/null 2>&1; [ -f pendant.ses ] || { echo "pas de ses"; exit; }
python3 finish.py pendant.kicad_pcb pendant.ses routed.kicad_pcb > fin.log 2>&1
grep -oE '^\[\w+\]' drc.txt | sort | uniq -c | tr '\n' ' '; echo; grep -A3 "^\[\(unconnected_items\|clearance\|hole\|shorting\|copper\)" drc.txt | grep "@" | cut -c1-120 | head -14; mkdir -p $1; cp routed.kicad_pcb pendant.ses $1/
