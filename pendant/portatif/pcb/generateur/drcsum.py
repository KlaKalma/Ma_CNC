import re,sys
t=open('drc.txt').read(); seen=set()
for b in re.split(r'\n(?=\[)',t):
    k=re.match(r'\[(\w+)\]',b)
    if not k or k[1] in('lib_footprint_issues',): continue
    it=re.findall(r'@\(([\d.]+) mm, ([\d.]+) mm\): (.*)',b)
    if k[1]=='courtyards_overlap' and any('U1' in n for _,_,n in it): continue
    s=k[1]+' | '+' | '.join(f"({float(x)-40:.1f},{float(y)-40:.1f}) {n}" for x,y,n in it)
    key=k[1]+(it[0][2] if it else '')
    if key in seen: continue
    seen.add(key); print(s)
