"""v1.7 : PS1 devient K7805-2000R3 et recoit deux condensateurs de 22 uF contre ses broches (C53 entree, C54 sortie).
Usage : python (celui de KiCad 10) retouche17.py <dossier du projet v1.6> <carte temporaire>."""
import re,sys,glob,uuid
D=sys.argv[1]; U=lambda s: str(uuid.uuid5(uuid.NAMESPACE_URL,"pendant-v1.7/"+s))
FP="Converter_DCDC_SIP3_K7805-2000R3"; CF="C_Ceramique_P5.08"; VIEUX="R-78B5.0-2.0"; NEUF="K7805-2000R3"
MPN="Mornsun K7805-2000R3 (ou RECOM R-78B5.0-2.0)"
CAP={"C53":("22uF 50V","22 uF 50 V ceramique radial, pas 5,08 mm","Entree PS1, contre la broche 1",82.0,"+24V",93),
     "C54":("22uF 25V","22 uF 25 V ou 50 V ceramique radial, pas 5,08 mm","Sortie PS1, contre la broche 3",86.95,"+5V",36)}
FEUILLE="ad3724f5-8a02-56b9-8654-6a7f30875d11"
def lire(f):
    t=open(f,encoding="utf8",newline="").read(); return t.replace("\r\n","\n"),"\r\n" in t
def ecrire(f,t,crlf): open(f,"w",encoding="utf8",newline="").write(t.replace("\n","\r\n") if crlf else t)
def bloc(t,i):
    d=0; s=False
    for k in range(i,len(t)):
        c=t[k]
        if c=='"' and t[k-1]!="\\": s=not s
        if not s: d+=(c=="(")-(c==")")
        if not s and d==0: return t[i:k+1]
def un(t,a,b):
    assert t.count(a)==1,(t.count(a),a[:90]); return t.replace(a,b)
def symbole(t,nom):
    """Renomme le symbole du convertisseur dans une bibliotheque ou dans les lib_symbols d'une feuille."""
    i=t.index(f'(symbol "{nom}{VIEUX}"'); v=bloc(t,i); n=v.replace(VIEUX,NEUF)
    n=n.replace("Converter_DCDC:Converter_DCDC_RECOM_R-78B-2.0_THT","pendant:"+FP).replace("https://www.recom-power.com/pdf/Innoline/R-78Bxx-2.0.pdf","https://www.mornsun.cn/public/uploads/pdf/K78xx-2000R3.pdf")
    n=re.sub(r'(ki_description" ")[^"]*',r'\g<1>Convertisseur 24 V vers 5 V, 2 A, entree 8 a 36 V, SIP3, brochage LM78xx',n); n=re.sub(r'(ki_fp_filters" ")[^"]*',r'\g<1>Converter*DCDC*',n)
    return t.replace(v,n)

# --- bibliotheque et feuilles
f=D+"/pendant.kicad_sym"; t,c=lire(f); ecrire(f,symbole(t,""),c)
for f in glob.glob(D+"/*.kicad_sch"):
    t,c=lire(f); t=un(t,'(rev "1.6")','(rev "1.7")')
    if f'(symbol "pendant:{VIEUX}"' in t: t=symbole(t,"pendant:")
    if f.endswith("alimentation.kicad_sch"):
        i=t.index(f'(symbol (lib_id "pendant:{VIEUX}")'); v=bloc(t,i)
        t=t.replace(v,v.replace("RECOM "+VIEUX,MPN).replace("pendant:Converter_DCDC_RECOM_R-78B-2.0_THT","pendant:"+FP).replace(f'"Value" "{VIEUX}"',f'"Value" "{NEUF}"').replace(f"pendant:{VIEUX}",f"pendant:{NEUF}"))
        blocs=[bloc(t,m.start()) for m in re.finditer(r'\(symbol \(lib_id "',t)]
        c14=next(b for b in blocs if '"Reference" "C14"' in b); gnd=next(b for b in blocs if '"Reference" "#PWR303"' in b)
        assert "#PWR327" not in t and '"C53"' not in t
        plus=""
        for (r,(val,mpn,desc,*_)),x,pw in zip(CAP.items(),("172.72","220.98"),("#PWR327","#PWR328")):
            def copie(b,cle):
                b=b.replace("(at 157.48",f"(at {x}").replace("(at 159.08",f"(at {float(x)+1.6:.2f}"); n=[0]
                def u(m): n[0]+=1; return f"(uuid {U(cle+str(n[0]) if n[0]>1 else cle)})"
                return re.sub(r"\(uuid [0-9a-f-]+\)",u,b)
            k=copie(c14,r).replace('"C14"',f'"{r}"').replace('"100nF"',f'"{val}"').replace("100nF 50 V ceramique, pas 2,54 mm",mpn).replace("Decouplage entree PS1",desc).replace("C_Ceramique_P2.54",CF)
            plus+=k+"\n"+copie(gnd,pw).replace("#PWR303",pw)+"\n"
            for a,b in(("55.88","64.77"),("72.39","73.66")): plus+=f"(wire (pts (xy {x} {a}) (xy {x} {b})) (stroke (width 0) (type default)) (uuid {U(r+a)}))\n"
        plus+=f"(junction (at 220.98 55.88) (diameter 0) (color 0 0 0 0) (uuid {U('jonction')}))\n"
        t=un(t,c14,plus+c14)
    ecrire(f,t,c)

# --- empreintes
def cadre(x0,y0,x1,y1,l,w,cle,ts=True):
    P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    return "".join(f'  (fp_line (start {a[0]} {a[1]}) (end {b[0]} {b[1]})\n    (stroke (width {w}) (type solid)) (layer "{l}") (tstamp {U(cle+l+str(i))}))\n' for i,(a,b) in enumerate(zip(P,P[1:]+P[:1])))
def conv(cle):   # corps Mornsun 11,5 x 9,0 mm, rangee de broches a 2,15 mm du bord ; le RECOM (11,5 x 8,5) tient dedans
    s=cadre(-3.46,-2.4,8.54,7.1,"F.CrtYd",0.05,cle)+cadre(-3.21,-2.15,8.29,6.85,"F.Fab",0.1,cle)
    # coin bas gauche ouvert : le B de J20 est juste dessous
    for i,(a,b) in enumerate((((-3.27,-2.21),(8.35,-2.21)),((8.35,-2.21),(8.35,6.91)),((8.35,6.91),(-1.9,6.91)),((-3.27,6.3),(-3.27,-2.21)),((-3.51,-2.45),(-2.27,-2.45)),((-3.51,-1.06),(-3.51,-2.45)))): s+=f'  (fp_line (start {a[0]} {a[1]}) (end {b[0]} {b[1]})\n    (stroke (width 0.15) (type solid)) (layer "F.SilkS") (tstamp {U(cle+"coin"+str(i))}))\n'
    return s
def capa(cle):
    s="".join(f'  (fp_line (start -0.96 {y}) (end 6.04 {y})\n    (stroke (width 0.15) (type solid)) (layer "F.SilkS") (tstamp {U(cle+"s"+str(y))}))\n' for y in(-2.2,2.2))
    return s+cadre(-1.55,-2.4,6.63,2.4,"F.CrtYd",0.05,cle)+cadre(-0.96,-2.2,6.04,2.2,"F.Fab",0.1,cle)
DC="Condensateur ceramique radial, corps 7 x 4,4 mm au plus, pas 5.08 mm"
DP="Convertisseur 5 V 2 A SIP-3, Mornsun K7805-2000R3, corps 11.5x9.0x17.5 mm, compatible RECOM R-78B5.0-2.0"
MOD=lambda m: f'  (model "${{KICAD6_3DMODEL_DIR}}/{m}"\n    (offset (xyz 0 0 0))\n    (scale (xyz 1 1 1))\n    (rotate (xyz 0 0 0))\n  )\n'
MC=MOD("Capacitor_THT.3dshapes/C_Disc_D7.0mm_W2.5mm_P5.00mm.wrl"); MP=MOD("Converter_DCDC.3dshapes/Converter_DCDC_RECOM_R-78B-2.0_THT.wrl")
def textes(cle,rx,ry,val,vx,vy,cache,rot=""):
    return f'''  (fp_text reference "{cle}" (at {rx} {ry}{rot}) (layer "F.SilkS"){cache}
      (effects (font (size 0.8 0.8) (thickness 0.13)))
    (tstamp {U(cle+"ref")})
  )
  (fp_text value "{val}" (at {vx} {vy}{rot}) (layer "F.Fab") hide
      (effects (font (size 0.8 0.8) (thickness 0.12)))
    (tstamp {U(cle+"val")})
  )
'''
def pastilleC(n,x,cle,rot="",net=""): return f'  (pad "{n}" thru_hole circle (at {x} 0{rot}) (size 1.6 1.6) (drill 0.9) (layers "*.Cu" "*.Mask") (remove_unused_layers) (keep_end_layers){net} (tstamp {U(cle+"p"+str(n))}))\n'
def ecrit_mod(nom,desc,corps):
    open(f"{D}/pendant.pretty/{nom}.kicad_mod","w",encoding="utf8",newline="\r\n").write(f'(footprint "{nom}" (version 20221018) (generator pcbnew)\n  (layer "F.Cu")\n  (descr "{desc}")\n  (attr through_hole)\n{corps})\n')
ecrit_mod(CF,DC,textes("REF**",2.54,-3.2,"22uF 50V",2.54,3.2," hide")+capa("modC")+pastilleC(1,0,"modC")+pastilleC(2,5.08,"modC")+MC)

# --- carte
f=D+"/pendant.kicad_pcb"; t,c=lire(f)
v=next(b for b in(bloc(t,m.start()) for m in re.finditer(r'\(footprint "',t)) if '(fp_text reference "PS1"' in b)
decal=lambda s: "".join("  "+l+"\n" for l in s.rstrip("\n").split("\n"))
lignes=[bloc(v,m.start()) for m in re.finditer(r"\(fp_line ",v)]; n=v
for l in lignes[1:]: n=n.replace("    "+l+"\n","")
n=n.replace("    "+lignes[0]+"\n",decal(conv("PS1"))).replace("pendant:Converter_DCDC_RECOM_R-78B-2.0_THT","pendant:"+FP).replace('"RECOM R-78B5.0-2.0"',f'"{MPN}"').replace(f'value "{VIEUX}"',f'value "{NEUF}"')
n=re.sub(r'\(descr "[^"]*"\)',f'(descr "{DP}")',n); n=re.sub(r'\n    \(tags "[^"]*"\)',"",n)
t=t.replace(v,n)
pads="".join("  "+re.sub(r"\n\s*\(net [^)]*\)","",re.sub(r" \(zone_layer_connections [^)]*\)","",bloc(n,m.start())))+"\n" for m in re.finditer(r'\(pad "',n))
ecrit_mod(FP,DP,textes("REF**",2.54,2.6,NEUF,2.54,7.8,"")+conv("modP")+pads+MP)
neufs=""
for r,(val,mpn,desc,x,net,num) in CAP.items():
    neufs+=f'''  (footprint "pendant:{CF}" (layer "F.Cu")
    (tstamp {U(r+"fp")})
    (at {x} 106.9 90)
    (descr "{DC}")
    (property "MPN" "{mpn}")
    (property "Sheetfile" "alimentation.kicad_sch")
    (property "Sheetname" "Alimentation et arret")
    (property "ki_description" "{desc}")
    (path "/{FEUILLE}/{U(r)}")
    (attr through_hole)
'''+decal(textes(r,2.54,-3.2,val,2.54,3.2," hide"," 90")+capa(r)+pastilleC(1,0,r," 90",f'\n      (net {num} "{net}")')+pastilleC(2,5.08,r," 90",'\n      (net 1 "GND")')+MC)+"  )\n\n"
    for y,l in zip((103.31,104.36,105.41),[r]+val.split()): neufs+=f'  (gr_text "{l}" (at {x} {y}) (layer "F.SilkS") (tstamp {U(r+l)})\n    (effects (font (size 0.8 0.8) (thickness 0.128)))\n  )\n'
i=t.index('  (footprint "'); t=t[:i]+neufs+t[i:]
t=un(t,'(rev "1.6")','(rev "1.7")'); t=un(t,'(gr_text "PENDANT CNC  v1.6"','(gr_text "PENDANT CNC  v1.7"'); t=un(t,'(gr_text "v1.6"','(gr_text "v1.7"'); t=un(t,f'(gr_text "{VIEUX}"',f'(gr_text "{NEUF}"')
# lecture de l'arret (AU_LU, pas la boucle) : contourne C54 ; pistes larges PS1 -> C53 et C54
net=int(re.search(r'\(net (\d+) "AU_LU"\)',t)[1]); seg=lambda a,b,w,l,k: f'  (segment (start {a[0]} {a[1]}) (end {b[0]} {b[1]}) (width {w}) (layer "{l}") (net {k}) (tstamp {U(str((a,b)))}))\n'
diag=[m for m in re.finditer(r'  \(segment \(start ([\d.]+) ([\d.]+)\) \(end ([\d.]+) ([\d.]+)\)[^\n]*\(net %d\)[^\n]*\n'%net,t) if {(round(float(m[1]),1),round(float(m[2]),1)),(round(float(m[3]),1),round(float(m[4]),1))}=={(90.7,101.6),(83.5,108.8)}]
assert len(diag)==1; m=diag[0]; A,B=(float(m[1]),float(m[2])),(float(m[3]),float(m[4])); bas,haut=(A,B) if A[1]>B[1] else (B,A)
pts=[bas,(88.3,bas[1]),(89.1,round(bas[1]-.8,4)),(89.1,round(haut[1]+1.6,4)),haut]
new="".join(seg(a,b,0.3,"B.Cu",net) for a,b in zip(pts,pts[1:]))
new+=seg((81.5,111),(82.0,106.9),1.2,"F.Cu",93)+seg((86.58,111),(86.95,106.9),1.2,"F.Cu",36)
t=t[:m.start()]+new+t[m.end():]
ecrire(f,t,c)

# --- zones
import pcbnew   # remplit les zones, puis recopie les remplissages sans convertir le fichier au format KiCad 10
tmp=sys.argv[2]; b=pcbnew.LoadBoard(f); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(tmp)
def zones(t): return [bloc(t,m.end()-5) for m in re.finditer(r"\n\s*\(zone(?=\s)",t)]
def remplis(z): return [bloc(z,m.start()) for m in re.finditer(r"\(filled_polygon",z)]
n={re.search(r'\(uuid "([^"]+)"',z)[1]:remplis(z) for z in zones(open(tmp,encoding="utf8").read())}
s=open(f,encoding="utf8",newline="").read(); crlf="\r\n" in s; s=s.replace("\r\n","\n")
for z in zones(s):
    k=re.search(r"\(tstamp ([^)]+)\)",z)[1]; v=remplis(z)
    if not v: assert not n[k]; continue
    i=z.index(v[0]); j=z.index(v[-1])+len(v[-1]); q=[]
    for p in n[k]:
        c=re.search(r'\(layer "([^"]+)"\)',p)[1]; xy=re.findall(r"\(xy ([-\d.]+) ([-\d.]+)\)",p); assert "(arc" not in p
        q.append(f'(filled_polygon\n      (layer "{c}")\n'+("      (island)\n" if "(island" in p else "")+"      (pts\n"+"".join(f"        (xy {x} {y})\n" for x,y in xy)+"      )\n    )")
    s=s.replace(z,z[:i]+"\n    ".join(q)+z[j:]); print(k[:8],len(v),"->",len(q))
open(f,"w",encoding="utf8",newline="").write(s.replace("\n","\r\n") if crlf else s)
