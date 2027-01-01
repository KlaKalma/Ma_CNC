"""Moteur de dessin : feuilles hierarchiques KiCad 7, fils, etiquettes, jonctions."""
import uuid,math,sys,re
sys.path.insert(0,"/home/claude/pcb"); from sx import *; from design import C
U=lambda s: str(uuid.uuid5(uuid.NAMESPACE_URL,"pendant-cnc/"+s)); ROOT=U("root"); REV="1.6"; DATE="2026-12-30"
esc=lambda s: s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
r2=lambda v:('%.2f'%v).rstrip('0').rstrip('.') if '.' in '%.2f'%v else '%.2f'%v
def eff(s=1.27,j="",h=False,b=False,c=None): return f'(effects (font (size {s} {s}){" bold" if b else ""}{" (color %s)"%c if c else ""}){" (justify "+j+")" if j else ""}{" hide" if h else ""})'
SYM={}   # nom -> definition (dans pendant.kicad_sym)
def use(libn,name,new=None):
    n=new or name
    if n not in SYM:
        s=get(libn,name); s=[('"'+n+'"' if i==1 else ([k[0],'"'+k[1].strip('"').replace(name,n,1)+'"']+k[2:] if isinstance(k,list) and k[0]=='symbol' else k)) for i,k in enumerate(s)]; SYM[n]=s
    return n
def power(net,base="+5V"):
    n=net
    if n not in SYM:
        t=dump(get("power",base)).replace('"'+base+'_','"'+n+'_').replace('"'+base+'"','"'+n+'"'); SYM[n]=parse(t)[0]
    return n
TY={"i":"input","o":"output","b":"bidirectional","p":"passive","P":"power_in","W":"power_out","n":"no_connect","c":"open_collector"}
def box(name,w,left,right,top=(),bot=(),texts=()):
    """symbole rectangulaire ; left/right = [(num,nom,type) ou None]"""
    m=max(len(left),len(right)); h=(m+1)*2.54; y0=round((m-1)/2)*2.54; P=[]
    f=lambda n,x,y,a,t: f'(pin {TY[t]} line (at {r2(x)} {r2(y)} {a}) (length 5.08) (name "{esc(n[1])}" {eff()}) (number "{n[0]}" {eff()}))'
    for i,n in enumerate(left):
        if n: P.append(f(n,-w-5.08,y0-2.54*i,0,n[2]))
    for i,n in enumerate(right):
        if n: P.append(f(n,w+5.08,y0-2.54*i,180,n[2]))
    yt=y0+2.54+ (2.54 if top else 0); yb=y0-2.54*m-(2.54 if bot else 0)
    for i,n in enumerate(top): P.append(f(n,2.54*(2*i-len(top)+1),yt+5.08,270,n[2]))
    for i,n in enumerate(bot): P.append(f(n,2.54*(2*i-len(bot)+1),yb-5.08,90,n[2]))
    T=" ".join(f'(text "{esc(t)}" (at {r2(x)} {r2(y)} 0) {eff(s,j,b=True)})' for t,x,y,s,j in texts)
    SYM[name]=parse(f'(symbol "{name}" (pin_names (offset 1.016)) (in_bom yes) (on_board yes) (property "Reference" "U" (at {-w} {r2(yt+1.27)} 0) {eff(1.27,"left")}) (property "Value" "{name}" (at {-w} {r2(yb-1.6)} 0) {eff(1.27,"left")}) (property "Footprint" "" (at 0 0 0) {eff(h=True)}) (property "Datasheet" "" (at 0 0 0) {eff(h=True)}) (symbol "{name}_0_1" (rectangle (start {-w} {r2(yt)}) (end {w} {r2(yb)}) (stroke (width 0.254) (type default)) (fill (type background))) {T}) (symbol "{name}_1_1" {" ".join(P)}))')[0]
    return name
class Sheet:
    all=[]
    def __init__(s,name,file,title,paper="A3"):
        s.name,s.file,s.title,s.paper=name,file,title,paper; s.o=[]; s.w=[]; s.P={}; s.used=set(); s.np=0; s.uid=U("sheet/"+file); s.no=len(Sheet.all)+2; Sheet.all.append(s); s.lab=[]
        s.path=f"/{ROOT}/{s.uid}" if name else f"/{ROOT}"
    def _sym(s,ref,lib,x,y,rot,mir,val,fp,desc,mpn,rp,vp,hv=False,hr=False,fs=1.27):
        n=s.no*100+len(s.o); uid=U(ref) if not ref.startswith("#") else U(s.file+ref+str(n)); ps=pins(SYM[lib])
        F=lambda k,v,p,h,j="": f'(property "{k}" "{esc(v)}" (at {r2(p[0])} {r2(p[1])} {p[2] if len(p)>2 else 0}) {eff(fs,p[3] if len(p)>3 else j,h)})'
        s.o.append(f'(symbol (lib_id "pendant:{lib}") (at {r2(x)} {r2(y)} {rot}){" (mirror "+mir+")" if mir else ""} (unit 1) (in_bom {"no" if ref[0] in "#H" or ref.startswith("TP") else "yes"}) (on_board {"no" if ref[0]=="#" else "yes"}) (dnp no) (uuid {uid}) {F("Reference",ref,rp,hr)} {F("Value",val,vp,hv)} {F("Footprint",fp,(x,y),True)} {F("Datasheet","~",(x,y),True)} {F("Description",desc,(x,y),True) if desc else ""} {F("MPN",mpn,(x,y),True) if mpn else ""} '+" ".join(f'(pin "{k}" (uuid {U(uid+k)}))' for k in ps)+f' (instances (project "pendant" (path "{s.path}" (reference "{ref}") (unit 1)))))')
        t=math.radians(rot); c,q=round(math.cos(t)),round(math.sin(t)); R={}
        for k,(px,py,a,nm) in ps.items():
            dx,dy=-round(math.cos(math.radians(a))),-round(math.sin(math.radians(a)))
            if mir=="y": px,dx=-px,-dx
            if mir=="x": py,dy=-py,-dy
            R[k]=(round(x+px*c-py*q,2),round(y-(px*q+py*c),2),dx*c-dy*q,-(dx*q+dy*c))
        return R
    def part(s,ref,lib,x,y,rot=0,mir=None,rp=None,vp=None,val=None,hv=False):
        d=C[ref]; rp=rp or (x+2.54,y-1.27,0,"left"); vp=vp or (x+2.54,y+1.27,0,"left"); s.used.add(ref)
        fix=lambda p:(p[0],p[1],(90 if rot in(90,270) else 0),p[3] if len(p)>3 else "")
        s.P[ref]=s._sym(ref,lib,x,y,rot,mir,val or d["val"],"pendant:"+d["fp"][1],d["desc"],d["mpn"],fix(rp),fix(vp),hv)
    def pwr(s,net,x,y,rot=0):
        s.np+=1; g=net=="GND"; lib=power(net,"GND" if g else "+5V"); s._sym(f"#PWR{s.no}{s.np:02d}",lib,x,y,rot,None,net,"","","",(x,y),(x,y+(3.6 if g else -3.6)),hv=g,hr=True,fs=1.1)
    def flag(s,x,y,rot=0): s.np+=1; use("power","PWR_FLAG"); s._sym(f"#FLG{s.no}{s.np:02d}","PWR_FLAG",x,y,rot,None,"PWR_FLAG","","","",(x,y),(x,y-3.6),hr=True,fs=0.9)
    def wire(s,*p):
        p=[(round(a,2),round(b,2)) for a,b in p]
        for a,b in zip(p,p[1:]):
            if a!=b: assert a[0]==b[0] or a[1]==b[1],(s.name,a,b); s.w.append((a,b))
    def label(s,net,x,y,dx,dy,k="l",sh="bidirectional"):
        a={(1,0):0,(-1,0):180,(0,-1):90,(0,1):270}[(dx,dy)]; j="left" if a in(0,90) else "right"; s.lab.append((net,k))
        if k=="l": s.o.append(f'(label "{net}" (at {r2(x)} {r2(y)} {a}) {eff(1.27,j+" bottom")} (uuid {U(s.file+net+str((x,y)))}))')
        else: s.o.append(f'(global_label "{net}" (shape {sh}) (at {r2(x)} {r2(y)} {a}) {eff(1.27,j)} (uuid {U(s.file+net+str((x,y)))}) (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {r2(x)} {r2(y)} 0) {eff(h=True)}))')
    def stub(s,ref,pin,L=5.08,net=None,k="l",sh="bidirectional"):
        x,y,dx,dy=s.P[ref][str(pin)]; net=net or C[ref]["nets"][str(pin)]; e=(round(x+dx*L,2),round(y+dy*L,2)); s.wire((x,y),e)
        if k=="p": s.pwr(net,*e)
        else: s.label(net,*e,dx,dy,k,sh)
        return e
    def at(s,ref,pin): return s.P[ref][str(pin)][:2]
    def nc(s,ref,pin): x,y=s.at(ref,pin); s.o.append(f'(no_connect (at {r2(x)} {r2(y)}) (uuid {U(s.file+ref+str(pin)+"nc")}))')
    def text(s,t,x,y,z=1.6,b=False,c=None,j="left"): s.o.append(f'(text "{esc(t)}" (at {r2(x)} {r2(y)} 0) {eff(z,j+" bottom",b=b,c=c)} (uuid {U(s.file+t+str((x,y)))}))')
    def zone(s,t,x0,y0,x1,y1): s.o.append(f'(rectangle (start {x0} {y0}) (end {x1} {y1}) (stroke (width 0.2) (type dash) (color 120 120 120 1)) (fill (type none)) (uuid {U(s.file+t)}))'); s.text(t,x0+2.54,y0+5.08,2.2,True)
    def line(s,*p,w=0.4,c="90 90 90 1"): s.o.append(f'(polyline (pts {" ".join(f"(xy {r2(a)} {r2(b)})" for a,b in p)}) (stroke (width {w}) (type solid) (color {c})) (fill (type none)) (uuid {U(s.file+str(p))}))')
    def write(s,extra=""):
        # fils coupes aux jonctions, jonctions calculees
        import collections
        pts=collections.Counter()
        for a,b in s.w: pts[a]+=1; pts[b]+=1
        for R in s.P.values():
            for v in R.values(): pts[v[:2]]+=1
        J=set()
        def inside(p,a,b): return (a[0]==b[0]==p[0] and min(a[1],b[1])<p[1]<max(a[1],b[1])) or (a[1]==b[1]==p[1] and min(a[0],b[0])<p[0]<max(a[0],b[0]))
        W=[]
        for a,b in s.w:
            on=sorted([p for p in pts if inside(p,a,b)],key=lambda p:(abs(p[0]-a[0])+abs(p[1]-a[1]))); J|=set(on); ch=[a]+on+[b]; W+=list(zip(ch,ch[1:]))
        J|={p for p,n in pts.items() if n>=3}
        out=[f'(wire (pts (xy {r2(a[0])} {r2(a[1])}) (xy {r2(b[0])} {r2(b[1])})) (stroke (width 0) (type default)) (uuid {U(s.file+str((a,b)))}))' for a,b in W]+[f'(junction (at {r2(x)} {r2(y)}) (diameter 0) (color 0 0 0 0) (uuid {U(s.file+"j"+str((x,y)))}))' for x,y in J]
        return f'(kicad_sch (version 20230121) (generator eeschema)\n(uuid {s.uid if s.name else ROOT})\n(paper "{s.paper}")\n(title_block (title "{esc(s.title)}") (date "{DATE}") (rev "{REV}") (company "Pendant CNC"))\n(lib_symbols\n'+"\n".join(dump([k if i!=1 else '"pendant:'+k.strip('"')+'"' for i,k in enumerate(v)]) for v in SYM.values())+"\n)\n"+"\n".join(out+s.o)+"\n"+extra+")\n"
