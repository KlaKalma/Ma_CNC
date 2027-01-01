"""Schema <-> design.py (et <-> carte si un fichier est donne) : chaque broche, chaque net."""
import re,json,sys,collections
from design import C
loc=json.load(open("noms_nets.json")); t=open("sch.net").read(); S={}
for blk in re.split(r'\(net \(code',t)[1:]:
    n=re.search(r'\(name "([^"]*)"\)',blk)[1]
    for r,p in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)',blk): S[(r,p)]=n
D={(r,p):loc.get(n,n) for r,d in C.items() for p,n in d["nets"].items()}
if len(sys.argv)>1:
    import pcbnew; b=pcbnew.LoadBoard(sys.argv[1]); D={(f.GetReference(),p.GetNumber()):p.GetNetname() for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()}
bad=[(k,S.get(k),v) for k,v in sorted(D.items()) if S.get(k)!=v]+[(k,v,None) for k,v in sorted(S.items()) if k not in D and not v.startswith("unconnected")]
print("broches",len(D),"ecarts",len(bad)); 
for b_ in bad[:40]: print("  ",*b_)
comp=set(re.findall(r'\(comp \(ref "([^"]+)"\)',t)); print("composants schema",len(comp),"| manquants",sorted(set(C)-comp)[:5],"| en trop",sorted(comp-set(C)))
