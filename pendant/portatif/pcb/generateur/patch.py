"""Finit a la main (A*) les liaisons que l'autorouteur a laissees. usage : patch.py entree sortie"""
import pcbnew,sys,re,heapq,math,numpy as np
from PIL import Image,ImageDraw
MM=pcbnew.FromMM; mm=pcbnew.ToMM; S=10; OX,OY=40.0,40.0; W,H=1401,901
b=pcbnew.LoadBoard(sys.argv[1])
LW={"AU_A":(1.2,1.0,.8),"AU_B":(1.2,1.0,.8),"+5V_MCU":(.6,.4),"+3V3":(.6,.4,.3),"+3V3_LCD":(.6,.4),"+5V":(1.2,.8,.6),"+24V":(1.2,.8,.6),"MOT_U":(1.2,1.0),"MOT_V":(1.2,1.0),"MOT_W":(1.2,1.0)}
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
def route(net,A,la,B,lb):
    for w in LW.get(net,(.3,)):
        o=obst(net,w/2+.3); ov=obst(net,.4+.3); q=lambda P:(int(round((P[0]-OX)*S)),int(round((P[1]-OY)*S))); a,g=q(A),q(B)
        own=[p for p in b.GetPads() if p.GetNetname()==net and p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH]+[t for t in b.GetTracks() if t.GetClass()=="PCB_VIA" and t.GetNetname()==net]
        C={q((mm(p.GetPosition().x),mm(p.GetPosition().y))) for p in own}; near=np.zeros((H,W),bool); yy,xx=np.ogrid[:H,:W]
        for c in C: near|=((xx-c[0])**2+(yy-c[1])**2)<(1.35*S)**2
        T=[]; D={}; 
        for l in la: D[(a[0],a[1],l)]=0; T.append((0,(a[0],a[1],l)))
        prev={}; heapq.heapify(T); end=None; seen=set()
        while T:
            f,n=heapq.heappop(T)
            if n in seen: continue
            seen.add(n); x,y,l=n
            if (x,y)==g and l in lb: end=n; break
            if len(seen)>900000: break
            for dx,dy,c in((1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.42),(-1,1,1.42),(1,-1,1.42),(-1,-1,1.42)):
                X,Y=x+dx,y+dy
                if not(0<=X<W and 0<=Y<H) or o[l][Y,X]: continue
                p=prev.get(n); turn=.6 if p and p[2]==l and (x-p[0],y-p[1])!=(dx,dy) else 0
                m=(X,Y,l); nd=D[n]+c+turn
                if nd<D.get(m,1e9): D[m]=nd; prev[m]=n; heapq.heappush(T,(nd+math.hypot(X-g[0],Y-g[1]),m))
            m=(x,y,1-l)
            if (x,y) in C and D[n]+1<D.get(m,1e9): D[m]=D[n]+1; prev[m]=n; heapq.heappush(T,(D[m]+math.hypot(x-g[0],y-g[1]),m))
            if not near[y,x] and not ov[0][y,x] and not ov[1][y,x] and D[n]+25<D.get(m,1e9): D[m]=D[n]+25; prev[m]=n; heapq.heappush(T,(D[m]+math.hypot(x-g[0],y-g[1]),m))
        if end: break
    if not end: print("pas de chemin",net,A,B); return False
    P=[end]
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
    print("trace",net,"largeur",w,"longueur",round(D[end]/S,1)); return True
t=open("drc.txt").read()
for blk in re.findall(r'\[unconnected_items\].*?(?=\n\[|\Z)',t,re.S):
    it=re.findall(r'@\(([\d.]+) mm, ([\d.]+) mm\): (.*)',blk); n=re.search(r'\[([^\]]+)\]',it[0][2])
    if len(it)<2 or not n or n[1]=="GND": print("ignore",it); continue
    ly=lambda s:[0,1] if "pad" in s or "Via" in s else [0] if "F.Cu" in s else [1]
    route(n[1],(float(it[0][0]),float(it[0][1])),ly(it[0][2]),(float(it[1][0]),float(it[1][1])),ly(it[1][2]))
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2]); b=pcbnew.LoadBoard(sys.argv[2]); pcbnew.WriteDRCReport(b,"drc.txt",pcbnew.EDA_UNITS_MILLIMETRES,True)
