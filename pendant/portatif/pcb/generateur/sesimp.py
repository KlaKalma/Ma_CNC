import re,pcbnew
def tok(s): return re.findall(r'"[^"]*"|\(|\)|[^\s()]+',s)
def parse(ts):
    st=[[]]
    for t in ts:
        if t=='(': st.append([])
        elif t==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(t.strip('"'))
    return st[0][0]
def load(b,fn):
    raw=open(fn).read().replace('(string_quote ")','')
    t=parse(tok(raw)); routes=[x for x in t if isinstance(x,list) and x[0]=='routes'][0]
    res=[x for x in routes if x[0]=='resolution'][0]; k={'um':1000,'mm':1e6,'mil':25400}[res[1]]/float(res[2])
    no=[x for x in routes if x[0]=='network_out'][0]; nt=nv=0
    F=lambda x,y: pcbnew.VECTOR2I(int(round(float(x)*k)),int(round(-float(y)*k)))
    for n in no[1:]:
        if n[0]!='net': continue
        net=b.FindNet(n[1]); assert net,n[1]
        for w in n[2:]:
            if w[0]=='wire':
                p=[q for q in w if isinstance(q,list) and q[0]=='path'][0]; lay=b.GetLayerID(p[1]); wd=int(float(p[2])*k); c=p[3:]
                pts=[F(c[i],c[i+1]) for i in range(0,len(c),2)]
                for a,e in zip(pts,pts[1:]):
                    s=pcbnew.PCB_TRACK(b); s.SetStart(a); s.SetEnd(e); s.SetLayer(lay); s.SetWidth(wd); s.SetNet(net); b.Add(s); nt+=1
            elif w[0]=='via':
                m=re.search(r'_(\d+):(\d+)_um',w[1]); v=pcbnew.PCB_VIA(b); v.SetPosition(F(w[2],w[3])); v.SetWidth(int(m[1])*1000); v.SetDrill(int(m[2])*1000); v.SetNet(net); b.Add(v); nv+=1
    return nt,nv
