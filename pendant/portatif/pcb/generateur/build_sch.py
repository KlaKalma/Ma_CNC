import uuid
from design import *
U=lambda s: str(uuid.uuid5(uuid.NAMESPACE_URL,"pendant-cnc/"+s))
ROOT=U("root"); G=2.54
esc=lambda s: s.replace('"','\\"')
eff=lambda s=1.27,j="",h=False: f'(effects (font (size {s} {s})){(" (justify "+j+")") if j else ""}{" hide" if h else ""})'
def pins_of(ref):
    d=C[ref]; ks=set(map(int,d["nets"]))|set(d["names"]); return sorted(ks)
PASS=("R","C","D","F")
def kind(ref):
    if ref.startswith("TP"): return "TP"
    if ref.startswith("RN"): return "BOX"
    if ref[0] in PASS: return {"R":"R","C":"CP" if C[ref]["fp"][1].startswith("CP") else "C","D":"D","F":"F"}[ref[0]]
    return "CONN" if ref[0]=="J" else "BOX"
def pin(n,name,x,y,ang,l=2.54): return f'(pin passive line (at {x:.2f} {y:.2f} {ang}) (length {l}) (name "{esc(name)}" {eff(1.1)}) (number "{n}" {eff(1.0)}))'
def sym(ref):
    """renvoie (texte symbole, {pin:(x,y,cote)}, demi hauteur, demi largeur) ; y vers le haut"""
    d=C[ref]; k=kind(ref); body="";P={}
    st='(stroke (width 0.2) (type default)) (fill (type none))'; bg='(stroke (width 0.25) (type default)) (fill (type background))'
    if k in("R","C","CP","D","F"):
        P={1:(-7.62,0,"L"),2:(7.62,0,"R")}
        if k=="R": body+=f'(rectangle (start -2.54 0.9) (end 2.54 -0.9) {st})'; a=2.54
        if k=="F": body+=f'(rectangle (start -2.54 0.9) (end 2.54 -0.9) {st})(polyline (pts (xy -2.54 0) (xy 2.54 0)) {st})'; a=2.54
        if k in("C","CP"): body+=f'(polyline (pts (xy -0.5 1.7) (xy -0.5 -1.7)) (stroke (width 0.4) (type default)) (fill (type none)))(polyline (pts (xy 0.5 1.7) (xy 0.5 -1.7)) (stroke (width 0.4) (type default)) (fill (type none)))'; a=0.5
        if k=="CP": body+=f'(polyline (pts (xy -2 1.4) (xy -1.2 1.4)) {st})(polyline (pts (xy -1.6 1.8) (xy -1.6 1)) {st})'
        if k=="D": body+=f'(polyline (pts (xy -1.27 1.27) (xy -1.27 -1.27)) (stroke (width 0.3) (type default)) (fill (type none)))(polyline (pts (xy 1.27 1.27) (xy 1.27 -1.27) (xy -1.27 0) (xy 1.27 1.27)) {st})'; a=1.27
        L=7.62-a
        pp=pin(1,"~",-7.62,0,0,L)+pin(2,"~",7.62,0,180,L); hh=1.9; hw=7.62
    elif k=="TP":
        P={1:(-5.08,0,"L")}; body=f'(circle (center 0 0) (radius 1) {st})'; pp=pin(1,"~",-5.08,0,0,4.08); hh=1; hw=5.08
    else:
        ps=pins_of(ref); 
        if ref=="U1": L,R=list(range(1,25)),list(range(48,24,-1))
        elif k=="CONN" or ref.startswith("JP") or ref in("PS1","U7") or ref.startswith("RN"): L,R=ps,[]
        else: n=len(ps)//2; L,R=ps[:n],ps[n:][::-1]
        m=max(len(L),len(R)); w=10.16 if R else 7.62
        top=(m-1)*G/2; top=round(top/G)*G if m%2 else round((top-G/2)/G)*G+G
        pp=""
        for side,lst in(("L",L),("R",R)):
            for i,n in enumerate(lst):
                y=top-i*G; x=-(w+G) if side=="L" else w+G; P[n]=(x,y,side); pp+=pin(n,d["names"].get(n,str(n)),x,y,0 if side=="L" else 180)
        y1=top+G; y0=top-(m-1)*G-G; body=f'(rectangle (start {-w} {y1}) (end {w} {y0}) {bg})'; hh=max(y1,-y0); hw=w+G
    name=ref if k!="TP" else "TP"
    hidn=" hide" if k in("R","C","CP","D","F","TP") else ""
    t=f'(symbol "{{LIB}}{name}" (pin_numbers{hidn}) (pin_names (offset 0.8){hidn}) (in_bom yes) (on_board yes) (property "Reference" "{ref.rstrip("0123456789")}" (at 0 {hh+1.6:.2f} 0) {eff()}) (property "Value" "{esc(d["val"])}" (at 0 {-hh-1.6:.2f} 0) {eff()}) (property "Footprint" "" (at 0 0 0) {eff(h=True)}) (property "Datasheet" "" (at 0 0 0) {eff(h=True)}) (symbol "{name}_0_1" {body}) (symbol "{name}_1_1" {pp}))'
    if hidn=="": t=t.replace("(pin_numbers) ","")
    return name,t,P,hh,hw
BL=[("ALIMENTATION : 24 V vers 5 V et 3,3 V",["J1","FU1","D1","D2","C1","C14","PS1","D3","JP1","U7","C5","C4"],190),
("ECRANS (bus SPI1 partage)",["J5","J25","J4","J26","R2","R3","R4","R5","C10","C11"],190),
("MOLETTE ET POTENTIOMETRE",["J6","JP2","J8","R6","R7","R8","R9","R10","C13","C16"],190),
("CARTE STM32G474",["U1","J17"],150),
("MOTEUR ET CODEUR",["U2","J2","J3","C2","C6","R11","C15","R12","C12"],190),
("ANNEAU LED ET VOYANTS 24 V",["U5","U6","J7","J15","J27","R1","R16","R17","R18","R19","C3","C9","C18"],190),
("BOUTONS ET SELECTEURS",["U3","U4","U8","U9","RN1","RN2","RN3","RN4","J9","J10","J12","J13","J14","J21","J22","J23","J16","J29","J24","J28","J11","J18","J19","C7","C8","C17","C19"]+[f"C{i}" for i in range(20,51)],250),
("ARRET D'URGENCE : boucle directe J1 - J20, lecture par pont diviseur",["J20","R13","R14","R15"],190),
("POINTS DE TEST",[r for r in C if r.startswith("TP")],190)]
assert sorted(sum((b[1] for b in BL),[]))==sorted(C)
out=[];libs={}
def place(ref,cx,cy):
    d=C[ref]; name,t,P,hh,hw=S[ref]; q=lambda v: round(v/1.27)*1.27; cx,cy=q(cx),q(cy)
    libs[name]=t
    out.append(f'(symbol (lib_id "pendant:{name}") (at {cx:.2f} {cy:.2f} 0) (unit 1) (in_bom {"no" if name=="TP" else "yes"}) (on_board yes) (dnp no) (uuid {U(ref)}) (property "Reference" "{ref}" (at {cx:.2f} {cy-hh-1.6:.2f} 0) {eff()}) (property "Value" "{esc(d["val"])}" (at {cx:.2f} {cy+hh+1.7:.2f} 0) {eff(h=(name=="TP"))}) (property "Footprint" "pendant:{d["fp"][1]}" (at {cx} {cy} 0) {eff(h=True)}) (property "Datasheet" "" (at {cx} {cy} 0) {eff(h=True)}) (property "Description" "{esc(d["desc"])}" (at {cx} {cy} 0) {eff(h=True)}) (property "MPN" "{esc(d["mpn"])}" (at {cx} {cy} 0) {eff(h=True)}) '+" ".join(f'(pin "{n}" (uuid {U(ref+"p"+str(n))}))' for n in P)+f' (instances (project "pendant" (path "/{ROOT}" (reference "{ref}") (unit 1)))))')
    for n,(x,y,s) in P.items():
        X,Y=cx+x,cy-y; net=d["nets"].get(str(n))
        if net: out.append(f'(global_label "{net}" (shape passive) (at {X:.2f} {Y:.2f} {180 if s=="L" else 0}) {eff(1.1,"right" if s=="L" else "left")} (uuid {U(ref+"l"+str(n))}))')
        else: out.append(f'(no_connect (at {X:.2f} {Y:.2f}) (uuid {U(ref+"n"+str(n))}))')
S={r:sym(r) for r in C}
def block(title,refs,W,x0,y0):
    x=x0+4;y=y0+13;rowh=0
    for r in refs:
        name,t,P,hh,hw=S[r]; left=any(s=="L" for *_,s in P.values()); right=any(s=="R" for *_,s in P.values())
        lab=max(len(v) for v in C[r]["nets"].values())*1.05+4
        w=2*hw+(lab if left else 1)+(lab if right else 1)+3; h=2*hh+8.5
        if x+w>x0+W: x=x0+4; y+=rowh; rowh=0
        place(r,x+(lab if left else 1)+hw,y+h/2); x+=w; rowh=max(rowh,h)
    H=y+rowh-y0+3
    out.append(f'(rectangle (start {x0} {y0}) (end {x0+W} {y0+H:.2f}) (stroke (width 0.3) (type dash)) (fill (type none)) (uuid {U("b"+title)}))')
    out.append(f'(text "{title}" (at {x0+3} {y0+6} 0) {eff(2.4,"left bottom")} (uuid {U("t"+title)}))')
    return H
def col(ids,x,y):
    for i in ids: y+=block(*BL[i],x,y)+6
    print("bas colonne",round(y))
BL[8]=(BL[8][0],BL[8][1],170); BL[3]=(BL[3][0],BL[3][1],170); BL[6]=(BL[6][0],BL[6][1],366)
col([0,7,1,2],15,15); col([3,8],211,15); col([4,5],387,15); col([6],211,194)
lib='(kicad_symbol_lib (version 20220914) (generator pendant)\n'+"\n".join(t.replace("{LIB}","") for t in libs.values())+"\n)\n"
open("pendant.kicad_sym","w").write(lib)
open("pendant.kicad_sch","w").write(f'(kicad_sch (version 20230121) (generator eeschema)\n(uuid {ROOT})\n(paper "A2")\n(title_block (title "Pendant CNC - carte principale") (date "2026-12-30") (rev "1.4") (company "Ma_CNC"))\n(lib_symbols\n'+"\n".join(t.replace("{LIB}","pendant:") for t in libs.values())+"\n)\n"+"\n".join(out)+'\n(sheet_instances (path "/" (page "1")))\n)\n')
