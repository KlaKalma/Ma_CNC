"""Finit a la main (A*) les liaisons que l'autorouteur a laissees. usage : patch.py entree sortie"""
import pcbnew,sys,re,heapq,math,numpy as np
from PIL import Image,ImageDraw
MM=pcbnew.FromMM; mm=pcbnew.ToMM; S=10; OX,OY=40.0,40.0; W,H=1681,901
b=pcbnew.LoadBoard(sys.argv[1])
LW={"AU_A":(1.2,1.0,.8),"AU_B":(1.2,1.0,.8),"+5V_MCU":(.6,.3),"+3V3":(.6,.4,.3),"+3V3_LCD":(.6,.4),"+5V":(1.2,.8,.6),"+24V":(1.2,.8,.6),"MOT_U":(1.2,1.0),"MOT_V":(1.2,1.0),"MOT_W":(1.2,1.0)}
def obst(net,infl,viaholes=False):
    out=[]
    for lay in(pcbnew.F_Cu,pcbnew.B_Cu):
        im=Image.new("1",(W,H),0); d=ImageDraw.Draw(im); px=lambda p:((mm(p.x)-OX)*S,(mm(p.y)-OY)*S)
        for p in b.GetPads():
            if p.GetNetname()==net and p.GetNetname(): continue
            if not p.IsOnLayer(lay): continue
            x,y=px(p.GetPosition()); sz=p.GetBoundingBox(); rx=mm(sz.GetWidth())/2*S+infl*S; ry=mm(sz.GetHeight())/2*S+infl*S
            (d.ellipse if p.GetShape()==pcbnew.PAD_SHAPE_CIRCLE else d.rounded_rectangle)(*(((x-rx,y-ry,x+rx,y+ry),) if p.GetShape()==pcbnew.PAD_SHAPE_CIRCLE else ((x-rx,y-ry,x+rx,y+ry),infl*S)),fill=1)
        for t in b.GetTracks():
            if t.GetNetname()==net: continue
            w=mm(t.GetWidth())/2*S+infl*S
            if t.GetClass()=="PCB_VIA": x,y=px(t.GetPosition()); d.ellipse((x-w,y-w,x+w,y+w),fill=1)
            elif t.GetLayer()==lay:
                a,c=px(t.GetStart()),px(t.GetEnd()); d.line((a,c),fill=1,width=int(math.ceil(2*w)))
                for x,y in(a,c): d.ellipse((x-w,y-w,x+w,y+w),fill=1)
        m=np.array(im); e=int((0.5+infl-.3)*S)+1; m[:e]=1; m[-e:]=1; m[:,:e]=1; m[:,-e:]=1; out.append(m)
    return out
def pts(net):
    """points du cuivre du net, regroupes par morceaux relies"""
    q=lambda p:(int(round((mm(p.x)-OX)*S)),int(round((mm(p.y)-OY)*S)))
    it=[]
    for p in b.GetPads():
        if p.GetNetname()==net: it.append((p,[(*q(p.GetPosition()),l) for l in(0,1)],p.GetPosition(),mm(min(p.GetSize().x,p.GetSize().y))/2))
    for t in b.GetTracks():
        if t.GetNetname()!=net: continue
        if t.GetClass()=="PCB_VIA": it.append((t,[(*q(t.GetPosition()),l) for l in(0,1)],t.GetPosition(),.4)); continue
        l=0 if t.GetLayer()==pcbnew.F_Cu else 1; a,c=t.GetStart(),t.GetEnd(); n=max(1,int(mm(t.GetLength())*2))
        it.append((t,[(*q(pcbnew.VECTOR2I(int(a.x+(c.x-a.x)*k/n),int(a.y+(c.y-a.y)*k/n))),l) for k in range(n+1)],None,mm(t.GetWidth())/2))
    par=list(range(len(it)))
    def fd(k):
        while par[k]!=k: k=par[k]
        return k
    ls=lambda x:[pcbnew.F_Cu,pcbnew.B_Cu] if x.GetClass()in("PAD","PCB_VIA") else [x.GetLayer()]
    for u in range(len(it)):
        for v in range(u):
            for l in ls(it[u][0]):
                if l in ls(it[v][0]) and it[u][0].GetEffectiveShape(l).Collide(it[v][0].GetEffectiveShape(l),0): par[fd(u)]=fd(v); break
    G={}
    for k in range(len(it)): G.setdefault(fd(k),set()).update(it[k][1])
    return list(G.values())
def cherche(net,w,cl,A,Bs):
    o=obst(net,w/2+cl); ov=obst(net,.4+.3)
    gx=[g[0] for g in Bs]; gy=[g[1] for g in Bs]; x0,x1,y0,y1=min(gx),max(gx),min(gy),max(gy)
    h=lambda x,y: math.hypot(max(x0-x,0,x-x1),max(y0-y,0,y-y1))
    own=[p for p in b.GetPads() if p.GetNetname()==net and p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH]+[t for t in b.GetTracks() if t.GetClass()=="PCB_VIA" and t.GetNetname()==net]
    C={(int(round((mm(p.GetPosition().x)-OX)*S)),int(round((mm(p.GetPosition().y)-OY)*S))) for p in own}; near=np.zeros((H,W),bool); yy,xx=np.ogrid[:H,:W]
    for c in C: near|=((xx-c[0])**2+(yy-c[1])**2)<(1.35*S)**2
    D={n:0 for n in A}; T=[(h(n[0],n[1]),n) for n in A]; heapq.heapify(T); prev={}; seen=set()
    while T:
        f,n=heapq.heappop(T)
        if n in seen: continue
        seen.add(n); x,y,l=n
        if n in Bs: return D[n],n,prev
        if len(seen)>1500000: return None
        p=prev.get(n)
        for dx,dy,c in((1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.42),(-1,1,1.42),(1,-1,1.42),(-1,-1,1.42)):
            X,Y=x+dx,y+dy
            if not(0<=X<W and 0<=Y<H) or o[l][Y,X]: continue
            turn=.6 if p and p[2]==l and (x-p[0],y-p[1])!=(dx,dy) else 0
            m=(X,Y,l); nd=D[n]+c+turn
            if nd<D.get(m,1e9): D[m]=nd; prev[m]=n; heapq.heappush(T,(nd+h(X,Y),m))
        m=(x,y,1-l)
        if (x,y) in C and D[n]+1<D.get(m,1e9): D[m]=D[n]+1; prev[m]=n; heapq.heappush(T,(D[m]+h(x,y),m))
        if not near[y,x] and not ov[0][y,x] and not ov[1][y,x] and D[n]+25<D.get(m,1e9): D[m]=D[n]+25; prev[m]=n; heapq.heappush(T,(D[m]+h(x,y),m))
    return None
def route(net):
    while True:
        G=sorted(pts(net),key=len)
        if len(G)<2: return
        A=G[0]; Bs=set().union(*G[1:]); d0=min(math.hypot(a[0]-c[0],a[1]-c[1]) for a in list(A)[:400] for c in list(Bs)[:4000]); best=None
        for w in LW.get(net,(.3,)):
            r=cherche(net,w,.3 if w>.35 else .28,A,Bs)
            if r and (not best or r[0]<best[1][0]*.5): best=(w,r)
            if best and best[1][0]<2*d0+100: break
        if not best: print("pas de chemin",net); return
        w,(dist,end,prev)=best; P=[end]
        while P[-1] in prev: P.append(prev[P[-1]])
        P=P[::-1]; ni=b.FindNet(net); L=[pcbnew.F_Cu,pcbnew.B_Cu]; i=0
        v=lambda n:pcbnew.VECTOR2I(MM(OX+n[0]/S),MM(OY+n[1]/S))
        while i<len(P)-1:
            j=i+1
            if P[j][2]!=P[i][2]:
                if any(math.hypot(mm(p.GetPosition().x)-OX-P[i][0]/S,mm(p.GetPosition().y)-OY-P[i][1]/S)<.1 for p in b.GetPads() if p.GetNetname()==net): i=j; continue
                k=pcbnew.PCB_VIA(b); k.SetPosition(v(P[i])); k.SetWidth(MM(.8)); k.SetDrill(MM(.4)); k.SetNet(ni); b.Add(k); i=j; continue
            dr=(P[j][0]-P[i][0],P[j][1]-P[i][1])
            while j+1<len(P) and P[j+1][2]==P[i][2] and (P[j+1][0]-P[j][0],P[j+1][1]-P[j][1])==dr: j+=1
            t=pcbnew.PCB_TRACK(b); t.SetStart(v(P[i])); t.SetEnd(v(P[j])); t.SetLayer(L[P[i][2]]); t.SetWidth(MM(w)); t.SetNet(ni); b.Add(t); i=j
        print("trace",net,"largeur",w,"longueur",round(dist/S,1))
t=open("drc.txt").read(); N=[]
for blk in re.findall(r'\[unconnected_items\].*?(?=\n\[|\Z)',t,re.S):
    n=re.search(r'\[([^\]]+)\] (?:on|of)',blk)
    if n and n[1]!="GND" and n[1] not in N: N.append(n[1])
print("a relier",N)
for n in N: route(n)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2]); b=pcbnew.LoadBoard(sys.argv[2]); pcbnew.WriteDRCReport(b,"drc.txt",pcbnew.EDA_UNITS_MILLIMETRES,True)
