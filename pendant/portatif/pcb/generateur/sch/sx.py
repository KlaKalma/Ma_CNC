"""Lecture des symboles standards de KiCad et petites aides de dessin."""
import re,math
LIB="/usr/share/kicad/symbols/"
def parse(t):
    tok=re.findall(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()]+',t); st=[[]]
    for k in tok:
        if k=='(': st.append([])
        elif k==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(k)
    return st[0]
def dump(x): return x if isinstance(x,str) else '('+' '.join(dump(i) for i in x)+')'
_c={}
def lib(name):
    if name not in _c: _c[name]={s[1].strip('"'):s for s in parse(open(LIB+name+".kicad_sym").read())[0] if isinstance(s,list) and s[0]=='symbol'}
    return _c[name]
def get(libn,name):
    """symbole complet, heritage resolu, renomme"""
    s=lib(libn)[name]; e=[k for k in s if isinstance(k,list) and k[0]=='extends']
    if e:
        base=e[0][1].strip('"'); b=get(libn,base); props={p[1]:p for p in s if isinstance(p,list) and p[0]=='property'}
        out=[]
        for k in b:
            if isinstance(k,list) and k[0]=='property' and k[1] in props: k=props[k[1]]
            if isinstance(k,list) and k[0]=='symbol': k=['symbol','"'+k[1].strip('"').replace(base,name,1)+'"']+k[2:]
            out.append(k)
        out[1]='"'+name+'"'; return out
    return s
def pins(s,unit=1):
    r={}
    for u in s:
        if isinstance(u,list) and u[0]=='symbol':
            un=int(u[1].strip('"').split('_')[-2])
            if un not in(0,unit): continue
            for p in u:
                if isinstance(p,list) and p[0]=='pin':
                    d={k[0]:k for k in p if isinstance(k,list)}; r[d['number'][1].strip('"')]=(float(d['at'][1]),float(d['at'][2]),int(d['at'][3]),d['name'][1].strip('"'))
    return r
