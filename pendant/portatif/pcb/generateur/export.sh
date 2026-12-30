set -e; cd /home/claude/pcb; O=out/pendant_cnc_pcb
rm -f $O/*.kicad_* $O/*.pdf $O/*.net; rm -rf $O/pendant.pretty $O/3d; mkdir -p $O/gerbers
cp pendant_final.kicad_pcb $O/pendant.kicad_pcb; cp pendant_final.kicad_pro $O/pendant.kicad_pro; cp pendant_final.kicad_dru $O/pendant.kicad_dru
cp *.kicad_sch pendant.kicad_sym fp-lib-table sym-lib-table $O/; cp -r pendant.pretty 3d $O/
rm -f $O/gerbers/*; L=F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts
kicad-cli pcb export gerbers --layers $L -o $O/gerbers/ $O/pendant.kicad_pcb >/dev/null; kicad-cli pcb export drill -o $O/gerbers/ $O/pendant.kicad_pcb >/dev/null
kicad-cli sch export pdf -o $O/pendant_schema.pdf $O/pendant.kicad_sch >/dev/null 2>&1
kicad-cli pcb export pdf --layers F.Silkscreen,F.Mask,Edge.Cuts --black-and-white -o $O/gabarit_echelle_1.pdf $O/pendant.kicad_pcb >/dev/null
python3 docs.py; python3 render.py; rm -f $O/*.kicad_prl; ls -la $O $O/gerbers out
