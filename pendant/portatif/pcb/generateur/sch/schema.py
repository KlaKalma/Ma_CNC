from moteur import *
G=2.54
for l,n in (("Device","R"),("Device","C"),("Device","C_Polarized"),("Device","D_Schottky"),("Device","D_Zener"),("Device","Polyfuse"),("Device","R_Network08"),("74xx","74HC165"),("Regulator_Linear","LM1117T-3.3"),("Regulator_Switching","R-78B5.0-2.0"),("Jumper","Jumper_2_Open"),("Jumper","Jumper_3_Open"),("Connector","TestPoint"),("Mechanical","MountingHole")): use(l,n)
for k in range(2,7): use("Connector_Generic",f"Conn_01x0{k}")
for k in (2,3,4): use("Connector",f"Screw_Terminal_01x0{k}")
use("74xx","74LS367","74HCT367")
# --- symboles des modules
wn=C["U1"]["names"]; num={}
for k,n in wn.items(): num.setdefault(n,[]).append(k)
one=lambda n,fn="",t="b": (num[n][0],n+("/"+fn.replace(" ","_") if fn else ""),t)
L=[(3,"5V","P"),(4,"5V","p"),None,None,one("A8","TIM1_CH1"),one("B13","TIM1_CH1N"),one("A9","TIM1_CH2"),one("B14","TIM1_CH2N"),one("A10","TIM1_CH3"),one("B15","TIM1_CH3N"),one("B12","DIAG"),one("B11","ADC1_IN14"),None,None,one("B3","SPI3_SCK"),one("B4","SPI3_MISO"),one("B10","CSN"),None,None,one("A5","SPI1_SCK"),one("A7","SPI1_MOSI"),one("A4","CS rond"),one("C4","CS grand"),one("B0","DC"),one("B1","RST"),one("A6","TIM3_CH1")]
R=[(26,"3V3","W"),None,None,None,one("B5","USART2_CK"),one("A15","USART2_RX"),one("A2","USART2_TX"),one("C6","LOAD"),None,None,one("A1","COL1"),one("B2","COL2"),one("B9","COL3"),one("C13","COL4"),None,None,one("B6","TIM4_CH1"),one("B7","TIM4_CH2"),one("A3","ADC1_IN4"),one("A0","TIM2_CH1"),None,None,one("C10","UART4_TX"),one("C11","UART4_RX"),None,(45,"3V3","p"),(46,"3V3","p")]
gnd=[(k,"GND","p") for k in num["GND"]]
rest=[k for k in wn if k not in {n[0] for n in L+R+gnd if n}]
box("WeAct_STM32G474",22.86,L,R+[(k,wn[k],"p") for k in rest],bot=gnd,texts=[(t,x,y,1.4,"") for t,x,y in ()])
TN=C["U2"]["names"]; t=lambda n,ty: (n,TN[n],ty)
box("TMC6300_module",12.7,[t(1,"P"),None,t(3,"i"),t(2,"i"),t(5,"i"),t(4,"i"),t(7,"i"),t(6,"i"),None,t(10,"o")],[t(16,"P"),None,t(14,"o"),t(13,"o"),t(12,"o"),None,t(11,"p"),None,t(8,"p")],bot=[t(9,"p"),t(15,"p")])
S6=C["U6"]["names"]; q=lambda n,ty:(n,S6[n].replace("/CLR","~{CLR}").replace("/G","~{G}"),ty)
box("TPIC6C595",10.16,[q(2,"i"),q(15,"i"),q(10,"i"),None,q(7,"i"),q(8,"i")],[q(3,"c"),q(4,"c"),q(5,"c"),q(6,"c"),q(11,"c"),q(12,"c"),q(13,"c"),q(14,"c"),None,q(9,"o")],top=[q(1,"P")],bot=[q(16,"P")])
g=lambda v: round(v/1.27)*1.27
def cap(s,ref,x,y,top=None,lib="C"):
    """condensateur vertical, borne 1 en haut, GND en bas"""
    s.part(ref,lib,x,y,rp=(x+1.6,y-1.0,0,"left"),vp=(x+1.6,y+1.4,0,"left")); s.stub(ref,2,1.27,k="p")
def res(s,ref,x,y,h=True,flip=False):
    if h: s.part(ref,"R",x,y,270 if flip else 90,rp=(x,y-2.3),vp=(x,y+2.6))
    else: j_="right" if flip else "left"; s.part(ref,"R",x,y,180 if flip else 0,rp=(x+1.6,y-1.0,0,j_),vp=(x+1.6,y+1.4,0,j_))
def conn(s,ref,x,y,lib="Conn",side="d",names=True):
    """connecteur ; side d = broches a droite"""
    n=len(C[ref]["nets"]); s.part(ref,f"{'Conn' if lib=='Conn' else 'Screw_Terminal'}_01x0{n}",x,y,mir="y" if side=="d" else None,rp=(x,y-G*((n+1)//2)-1.0),vp=(x,y+300),val=C[ref]["val"],hv=True)
    s.text(C[ref]["label"] or "",x-1.3,y-G*((n+1)//2)-3.0,1.4,True)
    for k,nm in C[ref]["names"].items():
        px,py=s.at(ref,k); s.text(nm,x-3.0 if side=="d" else x+3.0,py+0.6,1.1,c="0 100 100 1",j="right" if side=="d" else "left")
def tp(s,ref,x,y,k="g"):
    s.part(ref,"TestPoint",x,y,rp=(x,y-5.0),vp=(x,y-300),hv=True); net=C[ref]["nets"]["1"]
    if net in("GND","+5V","+24V","+3V3","+5V_MCU","+3V3_LCD"):
        if net=="GND": s.wire((x,y),(x,g(y+2.54))); s.pwr(net,x,g(y+2.54))
        else: s.wire((x,y),(x,g(y+2.54)),(g(x+5.08),g(y+2.54))); s.pwr(net,g(x+5.08),g(y+2.54))
    else: s.wire((x,y),(x,g(y+2.54)),(g(x+2.54),g(y+2.54))); s.label(net,g(x+2.54),g(y+2.54),1,0,k,"passive" if k=="g" else "")
tpr={C[r]["nets"]["1"]:r for r in C if r.startswith("TP")}
# ============ racine
root=Sheet(None,"pendant.kicad_sch","Pendant CNC : plan d'ensemble")
# ============ 1 alimentation
A=Sheet("Alimentation et arret","alimentation.kicad_sch","Alimentation 24 V, 5 V, 3,3 V et boucle d'arret d'urgence")
A.zone("ENTREE 24 V ET CONVERTISSEUR 5 V",12.7,20.32,406.4,104.14); y=g(55.88)
conn(A,"J1",g(38.1),y+G,"Screw"); A.wire(A.at("J1",1),(g(66.04),y)); 
A.part("FU1","Polyfuse",g(69.85),y,90,rp=(69.85,y-3.2),vp=(69.85,y+3.6)); A.label("+24V_IN",g(48.26),y,1,0)
A.wire(A.at("FU1",2),(g(91.44),y)); A.label("+24V_F",g(76.2),y,1,0); A.part("D1","D_Schottky",g(95.25),y,180,rp=(95.25,y-3.2),vp=(95.25,y+3.6))
x24=[118.11,137.16,156.21]; A.wire(A.at("D1",1),(g(190.5),y)); 
A.part("D2","D_Zener",g(118.11),y+g(12.7),270,rp=(120,y+11.7,0,"left"),vp=(120,y+14.2,0,"left")); A.wire(A.at("D2",1),(g(118.11),y)); A.stub("D2",2,1.27,k="p")
cap(A,"C1",g(137.16),y+g(12.7),lib="C_Polarized"); A.wire(A.at("C1",1),(g(137.16),y)); cap(A,"C14",g(157.48),y+g(12.7)); A.wire(A.at("C14",1),(g(157.48),y))
A.pwr("+24V",g(172.72),y-G); A.wire((g(172.72),y-G),(g(172.72),y)); A.flag(g(182.88),y-G); A.wire((g(182.88),y-G),(g(182.88),y))
A.part("PS1","R-78B5.0-2.0",g(198.12),y,rp=(198.12,y-6.6),vp=(198.12,y-4.4)); A.wire((g(190.5),y),A.at("PS1",1)); A.stub("PS1",2,2.54,k="p"); A.wire(A.at("PS1",3),(g(220.98),y)); A.pwr("+5V",g(220.98),y)
for p in(3,4): A.stub("J1",p,7.62)
A.wire(A.at("J1",2),(g(60.96),A.at("J1",2)[1]),(g(60.96),y+g(17.78))); A.pwr("GND",g(60.96),y+g(17.78)); A.flag(g(68.58),y+g(15.24)); A.wire((g(68.58),y+g(15.24)),(g(68.58),y+g(16.51)),(g(60.96),y+g(16.51)))
A.text("FU1 : fusible rearmable 0,75 A.  D1 : protege contre une inversion du 24 V.\nD2 : ecrete les surtensions (30 V).  PS1 : 24 V vers 5 V, 2 A.\nLa molette, le moteur, les LED et les voyants dependent de ce 24 V, pas de l'USB.",241.3,60.96,1.7)
for i,n in enumerate(("+24V","+5V","+5V_MCU","+3V3","+3V3_LCD")): tp(A,tpr[n],g(248.92+25.4*i),g(83.82))
gt=[r for r in C if r.startswith("TP") and C[r]["nets"]["1"]=="GND"]
for i,r_ in enumerate(gt): tp(A,r_,g(248.92+15.24*i),g(96.52))
A.zone("5 V DE LA CARTE STM32 ET 3,3 V DES ECRANS",12.7,109.22,406.4,175.26); y=g(146.05)
A.pwr("+5V",g(38.1),y-G); A.wire((g(38.1),y-G),(g(38.1),y),(g(66.04),y)); A.part("D3","D_Schottky",g(69.85),y,180,rp=(69.85,y-3.2),vp=(69.85,y+3.6))
A.part("JP1","Jumper_2_Open",g(69.85),y-g(12.7),180,rp=(69.85,y-17.2),vp=(69.85,y-9.6)); yj=y-g(12.7)
A.wire(A.at("JP1",2),(g(53.34),yj),(g(53.34),y)); A.wire(A.at("JP1",1),(g(86.36),yj),(g(86.36),y)); A.wire(A.at("D3",1),(g(147.32),y))
A.pwr("+5V_MCU",g(96.52),y-G); A.wire((g(96.52),y-G),(g(96.52),y)); A.flag(g(109.22),y-G); A.wire((g(109.22),y-G),(g(109.22),y)); cap(A,"C5",g(124.46),y+g(10.16)); A.wire(A.at("C5",1),(g(124.46),y))
A.part("U7","LM1117T-3.3",g(154.94),y,rp=(154.94,y-6.6),vp=(154.94,y-4.4)); A.stub("U7",1,2.54,k="p"); A.wire(A.at("U7",2),(g(190.5),y),(g(190.5),y-G)); A.pwr("+3V3_LCD",g(190.5),y-G); cap(A,"C4",g(177.8),y+g(10.16),lib="C_Polarized"); A.wire(A.at("C4",1),(g(177.8),y))
A.text("D3 laisse le 24 V alimenter la STM32, mais empeche l'USB d'alimenter le moteur, les LED et les voyants.\nJP1 : a fermer seulement pour un essai sans 24 V (tout passe alors par l'USB).\nLe 3,3 V de la STM32 et des 74HC165 vient du regulateur de la WeAct. U7 ne sert qu'aux ecrans.",213.36,146.05,1.7)
A.zone("ARRET D'URGENCE : BOUCLE DIRECTE, SANS STM32 NI USB",12.7,180.34,406.4,248.92); y=g(212.09)
A.label("AU_A",g(40.64),y,-1,0); A.wire((g(40.64),y),(g(109.22),y)); conn(A,"J20",g(114.3),y,"Screw","g"); A.wire(A.at("J20",1),(g(109.22),y)); yb=A.at("J20",2)[1]
A.wire(A.at("J20",2),(g(40.64),yb)); A.label("AU_B",g(40.64),yb,-1,0); res(A,"R13",g(86.36),y+g(12.7)); A.wire((g(71.12),yb),(g(71.12),y+g(12.7)),A.at("R13",1))
yr=y+g(12.7); A.wire(A.at("R13",2),(g(149.86),yr)); A.label("AU_LU",g(149.86),yr,1,0,"g","output"); res(A,"R14",g(132.08),yr+g(7.62),False,True); A.wire(A.at("R14",2),(g(132.08),yr)); res(A,"R15",g(132.08),yr+g(17.78),False); A.wire(A.at("R14",1),A.at("R15",1)); A.label("AU_M",g(132.08),yr+g(12.7),-1,0); A.stub("R15",2,1.27,k="p")
A.text("J1 (cable de l'armoire) : AU A et AU B.   J20 : contact NF du bouton d'arret.\nDeux pistes de 1,2 mm relient J20 a J1. Aucun composant en serie, aucun contact ajoute.\nR13, R14 et R15 divisent la tension (24 V donne 2,8 V) pour que la STM32 puisse AFFICHER l'etat.\nElle ne peut ni ouvrir ni fermer la boucle.",187.96,215.9,1.7)
# ============ 2 STM32
M=Sheet("STM32G474","stm32.kicad_sch","Carte WeAct STM32G474 : brochage")
cx,cy=g(200.66),g(137.16); M.part("U1","WeAct_STM32G474",cx,cy,rp=(cx-22.86,cy-46.4,0,"left"),vp=(cx-22.86,cy-43.9,0,"left"))
nets=C["U1"]["nets"]; outs={"UH","UL","VH","VL","WH","WL","ENC_CLK","ENC_CSN","SPI_SCK","SPI_MOSI","LCD1_CS","LCD2_CS","LCD_DC","LCD_RST","LCD_BL","SR_CLK","SR_DOUT","SR_LOAD","CL_C1","CL_C2","CL_C3","CL_C4","LED_3V3","LIEN_TX"}
for k in M.P["U1"]:
    n=nets.get(k)
    if not n: M.nc("U1",k)
    elif n=="GND": M.stub("U1",k,2.54,k="p")
    elif n=="+5V_MCU" and k=="4": p3,p4=M.at("U1",3),M.at("U1",4); M.wire(p4,(p4[0]-7.62,p4[1]),(p4[0]-7.62,p3[1]))
    elif n in("+5V_MCU","+3V3"): M.stub("U1",k,7.62,k="p")
    elif n.endswith("_M"): M.stub("U1",k,7.62,k="l")
    else: M.stub("U1",k,7.62,k="g",sh="output" if n in outs else "input")
for t_,k,sd in (("MOTEUR : TIM1, 25 kHz","A8",0),("CODEUR : SPI3, seul sur ce bus","B3",0),("ECRANS : SPI1 + DMA","A5",0),("BOUTONS ET VOYANTS : USART2 synchrone + DMA","B5",1),("PAVE : COLONNES","A1",1),("MOLETTE, POT, LED : TIM4, ADC1, TIM2 + DMA","B6",1),("LIAISON VERS UNE 2e STM32 : UART4","C10",1)):
    x,y=M.at("U1",num[k][0]); M.text(t_,x-62 if sd==0 else x+27,y-3.3,1.5,True,"0 70 140 1")
M.zone("RESISTANCES SERIE DES DEUX HORLOGES",287.02,30.48,406.4,83.82)
for i,(r_,glo) in enumerate((("R24","ENC_CLK"),("R25","SR_CLK"))):
    yy=g(50.8+17.78*i); res(M,r_,g(345.44),yy); M.wire(M.at(r_,2),(g(365.76),yy)); M.label(C[r_]["nets"]["2"],g(365.76),yy,1,0); M.wire(M.at(r_,1),(g(325.12),yy)); M.label(glo,g(325.12),yy,-1,0,"g","output")
M.zone("RAPPELS A 0 PENDANT LE DEMARRAGE",12.7,190.5,137.16,241.3)
for i,(r_,glo) in enumerate((("R21","LED_3V3"),("R22","SR_DOUT"),("R23","SR_CLK"))):
    xx=g(48.26+33.02*i); res(M,r_,xx,g(220.98),False); M.stub(r_,2,2.54,k="p"); a_=M.at(r_,1); M.wire(a_,(xx,g(210.82))); M.label(glo,xx,g(210.82),-1,0,"g","input")
conn(M,"J17",g(368.3),cy+g(15.24),side="g")
for p in C["J17"]["nets"]: M.stub("J17",p,{"1":7.62,"2":17.78,"3":27.94}.get(p,7.62),k="p" if C["J17"]["nets"][p] in("+5V","+3V3","GND") else "g",sh="bidirectional")
M.text("Regle suivie : la boucle du moteur tourne dans l'interruption TIM1 a 50 kHz (une toutes les 20 us), en priorite 0.\nTout le reste passe par des peripheriques materiels avec DMA, ou par le programme principal, que cette interruption peut couper a tout moment.\nLe codeur MT6701 est seul sur SPI3 : aucun autre composant ne peut occuper son bus.",15.24,254.0,1.9)
# ============ 3 moteur
B=Sheet("Moteur et codeur","moteur.kicad_sch","Moteur haptique 2804 (TMC6300) et codeur MT6701")
B.zone("DRIVER DU MOTEUR",12.7,20.32,406.4,160.02); cx,cy=g(170.18),g(86.36); B.part("U2","TMC6300_module",cx,cy,rp=(cx-12.7,cy-16.4,0,"left"),vp=(cx-12.7,cy-14.2,0,"left"))
for p in(2,3,4,5,6,7): B.stub("U2",p,10.16,k="g",sh="input")
B.stub("U2",10,10.16,k="g",sh="output"); B.stub("U2",1,10.16,k="p"); B.nc("U2",8); B.stub("U2",9,2.54,k="p"); B.stub("U2",15,2.54,k="p")
yv=B.at("U2",16)[1]; B.wire(B.at("U2",16),(g(248.92),yv),(g(248.92),yv-G)); B.pwr("+5V",g(248.92),yv-G); cap(B,"C6",g(208.28),yv-g(8.89)); 
B.P["C6"]; B.wire(B.at("C6",1),(g(208.28),yv-g(15.24)),(g(200.66),yv-g(15.24)),(g(200.66),yv)); cap(B,"C2",g(236.22),yv-g(8.89),lib="C_Polarized"); B.wire(B.at("C2",1),(g(236.22),yv-g(15.24)),(g(228.6),yv-g(15.24)),(g(228.6),yv))
conn(B,"J2",g(287.02),B.at("U2",13)[1],"Screw","g")
for a,p in((14,1),(13,2),(12,3)): B.wire(B.at("U2",a),B.at("J2",p)); B.label(C["U2"]["nets"][str(a)],g(256.54),B.at("U2",a)[1],1,0)
ys=B.at("U2",11)[1]; res(B,"R11",g(226.06),ys); B.wire(B.at("U2",11),B.at("R11",1)); B.label("SENSE",g(195.58),ys,1,0); B.wire(B.at("R11",2),(g(256.54),ys)); B.label("SENSE_ADC",g(256.54),ys,1,0,"g","output"); cap(B,"C15",g(243.84),ys+g(8.89)); B.wire(B.at("C15",1),(g(243.84),ys))
B.text("Le TMC6300 recoit les six signaux de TIM1 (moteur en 5 V, 11 V maximum).\nDIAG passe a 1 en cas de defaut : la STM32 coupe alors le pont.\nSENSE mesure le courant (shunt de 0,12 ohm du module). Facultatif.",25.4,144.78,1.7)
for i,n in enumerate(("UH","UL","DIAG")): tp(B,tpr[n],g(312.42+25.4*i),g(60.96))
for i,n in enumerate(("MOT_U","MOT_V","MOT_W","SENSE")): tp(B,tpr[n],g(312.42+20.32*i),g(134.62),"l")
B.zone("CODEUR MAGNETIQUE MT6701 (SSI)",12.7,165.1,406.4,248.92); y=g(205.74); conn(B,"J3",g(43.18),y)
B.wire(B.at("J3",1),(g(127.0),B.at("J3",1)[1]),(g(127.0),B.at("J3",1)[1]-G)); B.pwr("+3V3",g(127.0),B.at("J3",1)[1]-G)
for p in(2,3,4): B.wire(B.at("J3",p),(g(137.16),B.at("J3",p)[1])); B.label(C["J3"]["nets"][str(p)],g(137.16),B.at("J3",p)[1],1,0,"g","output" if p==4 else "input")
B.stub("J3",5,7.62,k="p"); y1=B.at("J3",1)[1]
B.part("R12","R",g(104.14),y1-g(10.16),180,rp=(105.8,y1-11.2,0,"right"),vp=(105.8,y1-8.8,0,"right")); B.stub("R12",2,1.27,k="p"); B.wire(B.at("R12",1),(g(104.14),B.at("J3",2)[1]))
cap(B,"C12",g(180.34),y); B.stub("C12",1,1.27,k="p")
for i,n in enumerate(("ENC_CLK","ENC_DO","ENC_CSN")): tp(B,tpr[n],g(218.44+27.94*i),g(200.66))
B.text("La STM32 lit l'angle (14 bits + controle CRC) a chaque interruption du moteur, soit 50 000 fois par seconde.\nUne lecture dure environ 2,3 us a 10,6 MHz. SPI3 ne sert qu'a cela.\nC12 : a cote du connecteur. R12 garde CSN au repos pendant le demarrage.",208.28,236.22,1.7)
# ============ 4 ecrans
E_=Sheet("Ecrans","ecrans.kicad_sch","Grand ecran ST7796S et ecran rond GC9A01")
def ecran(j1,j2,x,y,cap_,rs,titre,note,rail):
    E_.zone(titre,12.7,y-g(30.48),406.4,y+g(71.12)); conn(E_,j1,x,y); conn(E_,j2,x,y+g(38.1)); xr=x+g(63.5); xl=x+g(101.6)
    for jj in(j1,j2):
        for p,n in C[jj]["nets"].items():
            px,py=E_.at(jj,p)
            if n==rail: E_.wire((px,py),(x+g(30.48),py),(x+g(30.48),py-g(5.08))); E_.pwr(n,x+g(30.48),py-g(5.08))
            elif n=="GND": E_.wire((px,py),(x+g(20.32),py),(x+g(20.32),py+g(17.78))); E_.pwr("GND",x+g(20.32),py+g(17.78))
            elif n in rs:
                r_=rs[n]; xr+=g(12.7); res(E_,r_,xr-g(12.7),py); assert C[r_]["nets"]["1"]==n
                E_.wire((px,py),E_.at(r_,1)); E_.wire(E_.at(r_,2),(xl,py)); E_.label(n,x+g(27.94),py,1,0); E_.label(C[r_]["nets"]["2"],xl,py,1,0,"g","input")
            else: E_.wire((px,py),(xl,py)); E_.label(n,xl,py,1,0,"g","input")
    cap(E_,cap_,x+g(139.7),y+g(5.08)); E_.stub(cap_,1,1.27,k="p")
    if rail=="+3V3_LCD": cap(E_,"C52",x+g(154.94),y+g(5.08),lib="C_Polarized"); E_.stub("C52",1,1.27,k="p")
    E_.text(note,x+g(175.26),y+g(20.32),1.7)
ecran("J5","J25",g(40.64),g(60.96),"C10",{"LCD2_MOSI":"R3","LCD2_SCK":"R2"},"GRAND ECRAN : 4 pouces, 480 x 320, ST7796S","J5 = broches 1 a 5 du module, J25 = broches 6 a 8, dans le meme ordre.\nLaisser les broches 9 a 14 du module en l'air.\nLe module a son propre regulateur : il recoit du 5 V.\nBL : luminosite reglee par TIM3 (PWM).","+5V_MCU")
ecran("J4","J26",g(40.64),g(177.8),"C11",{"LCD1_MOSI":"R5","LCD1_SCK":"R4"},"ECRAN ROND : 1,28 pouce, 240 x 240, GC9A01","Les 7 fils passent dans le moteur. Cabler par nom :\nSDA sur MOSI, SCL sur SCK. Pas de broche BL.\nLes deux ecrans partagent SPI1, DC et RST.\nChacun a son CS : un seul est actif a la fois.\nR2 a R5 (47 ohms) amortissent les fronts dans les cables.\nC4 et C52 stabilisent le regulateur U7.","+3V3_LCD")
for i,n in enumerate(("SPI_SCK","SPI_MOSI")): tp(E_,tpr[n],g(330.2+33.02*i),g(45.72))
# ============ 5 et 6 entrees
from design import GR
cr={C[r_]["nets"]["1"]:r_ for r_ in C if r_[0]=="C" and r_[1:].isdigit() and int(r_[1:])>=20}
def registre(S,u,rn,k,y,dcap):
    xi=g(332.74); S.part(u,"74HC165",xi,y,rp=(xi-10.16,y-21.6,0,"left"),vp=(xi+2.5,y+21.6,0,"left")); pin=[11,12,13,14,3,4,5,6]; x0=g(157.48)
    S.part(rn,"R_Network08",g(180.34),y-g(26.67),0,rp=(193.04,y-28.2,0,"left"),vp=(193.04,y-25.6,0,"left")); S.stub(rn,1,1.27,k="p")
    for q_,n in enumerate(GR[k]):
        px,py=S.at(u,pin[q_])
        if n=="+3V3": xk=px-g(25.4); S.wire((px,py),(xk,py),(xk,py+g(3.81))); S.pwr("+3V3",xk,py+g(3.81),180); S.nc(rn,q_+2); continue
        xa=x0-(g(10.16) if n=="AU_LU" else 0); S.wire((xa,py),(px,py)); gl=n in("AU_LU","F5","F6"); S.label(n,xa,py,-1,0,"g" if gl else "l","input" if gl else "")
        if str(q_+2) in C[rn]["nets"]: S.wire(S.at(rn,q_+2),(S.at(rn,q_+2)[0],py))
        else: S.nc(rn,q_+2)
        cx=g(210.82+12.7*q_); cap(S,cr[n],cx,y+g(20.32)); S.wire(S.at(cr[n],1),(cx,py))
    S.stub(u,1,7.62,k="g",sh="input"); S.stub(u,2,7.62,k="g",sh="input"); S.stub(u,15,5.08,k="p"); S.stub(u,8,1.27,k="p"); S.stub(u,16,1.27,k="p"); S.nc(u,7)
    ds=C[u]["nets"]["10"]; S.stub(u,10,5.08,k="p" if ds=="GND" else "g",sh="input"); S.stub(u,9,5.08,k="g",sh="output"); cap(S,dcap,g(383.54),y+g(5.08)); S.stub(dcap,1,1.27,k="p")
def groupe(S,refs,x,y):
    for r_ in refs:
        n=len(C[r_]["nets"]); y+=G*((n+1)//2-1); conn(S,r_,x,g(y))
        for p,nn in C[r_]["nets"].items():
            if nn=="GND":
                px,py=S.at(r_,p); yb=S.at(r_,n)[1]+(G if str(n)!=p else 0); S.wire((px,py),(px+g(3.81),py),(px+g(3.81),yb)); S.pwr("GND",px+g(3.81),yb); continue
            gl=nn.startswith("CL_C") or nn in("F5","F6"); S.stub(r_,p,g(15.24) if nn!="GND" else g(12.7),k="p" if nn=="GND" else "g" if gl else "l",sh="input" if nn.startswith("CL_C") else "output")
        y+=G*(n-(n+1)//2+1)+G*4.5
I1=Sheet("Boutons 1","boutons1.kicad_sch","Boutons, selecteur et touches F1 a F4 : registres U3 et U4")
I1.text("Chaque ligne : contact vers GND, rappel de 10 k au 3,3 V, condensateur contre les parasites. Contact ferme = 0.\nLes 74HC165 photographient leurs entrees quand SR_LOAD passe a 0, puis les envoient une par une sur SR_DATA, au rythme de SR_CLK.",15.24,20.32,1.7)
registre(I1,"U3","RN1",0,g(88.9),"C7"); registre(I1,"U4","RN2",1,g(208.28),"C8")
groupe(I1,["J9","J10","J12","J13","J14","J21"],g(33.02),g(40.64)); groupe(I1,["J22","J23","J16","J29"],g(83.82),g(40.64))
for i,n in enumerate(("SR_CLK","SR_LOAD","SR_DATA")): tp(I1,tpr[n],g(78.74),g(157.48+20.32*i))
I2=Sheet("Boutons 2","boutons2.kicad_sch","Pave numerique, touches F5 et F6, entrees libres : registres U8 et U9")
I2.text("Pave 4 x 4 : la STM32 tire une colonne a 0 (sortie a drain ouvert), puis lit les quatre lignes avec les autres boutons.\nU9 est entierement libre, pour des boutons en plus.",15.24,20.32,1.7)
registre(I2,"U8","RN3",2,g(88.9),"C17"); registre(I2,"U9","RN4",3,g(208.28),"C19")
groupe(I2,["J28","J24","J11"],g(33.02),g(40.64)); groupe(I2,["J18","J19"],g(33.02),g(167.64))
# ============ 7 voyants
V=Sheet("Voyants et LED","voyants.kicad_sch","Voyants 24 V et anneau de 24 LED WS2812B")
V.zone("PASSAGE DE 3,3 V A 5 V",12.7,20.32,406.4,134.62); ux,uy=g(152.4),g(76.2); V.part("U5","74HCT367",ux,uy,rp=(ux-7.62,uy-14.6,0,"left"),vp=(ux+2.5,uy+14.6,0,"left"))
for p,r_,dy,xm in((2,"R16",-20.32,124.46),(4,"R17",-7.62,119.38),(6,"R18",5.08,114.3),(10,"R19",17.78,119.38)):
    px,py=V.at("U5",p); yr=uy+g(dy); xm=g(xm); res(V,r_,g(76.2),yr); V.wire((g(58.42),yr),V.at(r_,1)); V.label(C[r_]["nets"]["1"],g(58.42),yr,-1,0,"g","input")
    V.wire(V.at(r_,2),(xm,yr),(xm,py),(px,py)); V.label(C[r_]["nets"]["2"],g(86.36),yr,1,0)
for p1,p2,dx in((12,14,2.54),(1,15,5.08)):
    a,b=V.at("U5",p1),V.at("U5",p2); V.wire(a,(a[0]-dx,a[1]),(a[0]-dx,b[1]),(a[0]-dx,b[1]+1.27)); V.wire(b,(b[0]-dx,b[1])); V.pwr("GND",a[0]-dx,b[1]+1.27)
V.nc("U5",11); V.nc("U5",13); V.stub("U5",16,1.27,k="p"); V.stub("U5",8,1.27,k="p"); cap(V,"C9",g(195.58),g(109.22)); V.stub("C9",1,1.27,k="p")
for p in(5,7,9): V.stub("U5",p,10.16)
px,py=V.at("U5",3); res(V,"R1",g(220.98),py); V.wire((px,py),V.at("R1",1)); V.label("LED_5V",g(175.26),py,1,0); conn(V,"J7",g(294.64),py,side="g"); V.wire(V.at("R1",2),V.at("J7",2)); V.label("LED_DIN",g(238.76),py,1,0)
a,b=V.at("J7",1),V.at("J7",3); V.wire(a,(g(271.78),a[1]),(g(271.78),a[1]-g(7.62))); V.pwr("+5V",g(271.78),a[1]-g(7.62)); V.wire(b,(g(271.78),b[1]),(g(271.78),b[1]+g(7.62))); V.pwr("GND",g(271.78),b[1]+g(7.62))
cap(V,"C3",g(256.54),g(109.22),lib="C_Polarized"); V.stub("C3",1,1.27,k="p"); tp(V,tpr["LED_DIN"],g(330.2),g(58.42),"l")
V.text("U5 remonte a 5 V les signaux de la STM32, que l'anneau LED et le TPIC6C595 exigent.\nR16 a R19 limitent le courant dans U5 quand seule l'USB est branchee.\nC3 : reserve pour les appels de courant des LED.",287.02,119.38,1.7)
V.zone("COMMANDE DES VOYANTS 24 V",12.7,139.7,406.4,248.92); ux,uy=g(127.0),g(190.5); V.part("U6","TPIC6C595",ux,uy,rp=(ux-10.16,uy-17.6,0,"left"),vp=(ux+3,uy+21.0,0,"left"))
for p in(2,15,10): V.stub("U6",p,10.16)
px,py=V.at("U6",7); xk=g(px-33.02); V.wire((px,py),(xk,py)); V.label("LV_CLR",g(px-20.32),py,1,0)
res(V,"R20",xk,py-g(8.89),False); V.wire(V.at("R20",2),(xk,py)); V.stub("R20",1,1.27,k="p"); cap(V,"C51",xk,py+g(8.89),lib="C_Polarized"); V.wire(V.at("C51",1),(xk,py))
V.stub("U6",8,2.54,k="p"); V.stub("U6",1,1.27,k="p"); V.stub("U6",16,1.27,k="p"); V.nc("U6",9)
for p in(3,4,5,6,11,12,13,14): V.stub("U6",p,10.16)
cap(V,"C18",g(60.96),g(213.36)); V.stub("C18",1,1.27,k="p")
for jj,yy in(("J15",g(177.8)),("J27",g(220.98))):
    conn(V,jj,g(243.84),yy,side="g")
    for p,n in C[jj]["nets"].items():
        px,py=V.at(jj,p)
        if n=="+24V": xx=px-g(10.16 if p=="1" else 20.32); V.wire((px,py),(xx,py)); V.pwr(n,xx,py)
        else: V.stub(jj,p,10.16)
V.text("Un voyant = 24V + une sortie V. Le TPIC6C595 relie la sortie a GND pour l'allumer.\nMaximum 33 V et 100 mA par sortie. V7 est libre.\nSeuls les connecteurs a 6 broches portent du 24 V.\nLes 8 bits arrivent par le meme bus que la lecture des boutons ;\nle front montant de SR_LOAD les applique d'un coup.\nR20 et C51 effacent U6 pendant environ 0,1 s a la mise sous tension.",274.32,205.74,1.7)
# ============ 8 molette, pot
Z=Sheet("Molette et potentiometre","molette.kicad_sch","Molette 100 crans et potentiometre d'avance")
Z.zone("MOLETTE 60 mm, 100 IMPULSIONS",12.7,20.32,406.4,142.24); y=g(91.44); conn(Z,"J6",g(38.1),y)
a1,a2,a3,a4=[Z.at("J6",k) for k in(1,2,3,4)]; yt=a1[1]-g(27.94); x6=g(60.96)
Z.wire(a1,(x6,a1[1]),(x6,yt),(g(86.36),yt)); Z.label("JOG_VCC",x6,a1[1]-g(5.08),0,-1)
Z.part("JP2","Jumper_3_Open",g(86.36),yt-g(7.62),0,rp=(74.0,yt-13.5,0,"left"),vp=(91.0,yt-13.5,0,"left")); Z.wire((g(86.36),yt),Z.at("JP2",2)); Z.stub("JP2",1,5.08,k="p"); Z.stub("JP2",3,5.08,k="p")
cap(Z,"C13",g(73.66),yt+g(7.62)); Z.wire(Z.at("C13",1),(g(73.66),yt))
Z.wire(a4,(x6,a4[1]),(x6,a4[1]+g(7.62))); Z.pwr("GND",x6,a4[1]+g(7.62)); ya=a2[1]; yB=a3[1]+g(20.32)
Z.wire(a2,(g(175.26),ya)); res(Z,"R6",g(179.07),ya); Z.wire((g(175.26),ya),Z.at("R6",1)); Z.wire(Z.at("R6",2),(g(215.9),ya)); Z.label("JOG_A",g(215.9),ya,1,0,"g","output"); Z.label("JOG_A_IN",g(93.98),ya,1,0)
Z.wire(a3,(g(88.9),a3[1]),(g(88.9),yB),(g(175.26),yB)); res(Z,"R7",g(179.07),yB); Z.wire((g(175.26),yB),Z.at("R7",1)); Z.wire(Z.at("R7",2),(g(215.9),yB)); Z.label("JOG_B",g(215.9),yB,1,0,"g","output"); Z.label("JOG_B_IN",g(93.98),yB,1,0)
for r_,x_,yy in(("R8",137.16,ya),("R9",154.94,yB)): res(Z,r_,g(x_),yy-g(10.16),False,True); Z.wire(Z.at(r_,1),(g(x_),yy)); Z.stub(r_,2,1.27,k="p")
Z.text("Les deux voies vont sur TIM4, qui compte les crans tout seul : aucun cran perdu, meme si le programme est occupe.\nB6 et B7 supportent 5 V. JP2 choisit la tension de la molette (5 V pour la tienne).",238.76,106.68,1.7)
for i,n in enumerate(("JOG_A","JOG_B")): tp(Z,tpr[n],g(289.56+27.94*i),g(60.96))
Z.zone("POTENTIOMETRE LA42DWQ-22",12.7,147.32,406.4,228.6); y=g(187.96); conn(Z,"J8",g(38.1),y); a1,a2,a3=[Z.at("J8",k) for k in(1,2,3)]
Z.wire(a1,(x6,a1[1]),(x6,a1[1]-g(7.62))); Z.pwr("+3V3",x6,a1[1]-g(7.62)); Z.wire(a3,(x6,a3[1]),(x6,a3[1]+g(7.62))); Z.pwr("GND",x6,a3[1]+g(7.62))
yp=a2[1]; res(Z,"R10",g(109.22),yp); Z.wire(a2,Z.at("R10",1)); Z.label("POT_W",g(71.12),yp,1,0); Z.wire(Z.at("R10",2),(g(165.1),yp)); Z.label("POT_ADC",g(165.1),yp,1,0,"g","output"); cap(Z,"C16",g(137.16),yp+g(12.7)); Z.wire(Z.at("C16",1),(g(137.16),yp)); tp(Z,tpr["POT_ADC"],g(289.56),g(180.34))
Z.text("R10 et C16 filtrent le curseur (3,4 kHz) avant l'ADC, qui le lit par DMA.",208.28,208.28,1.7)
# ============ racine
B_=[(A,20.32,195.58,60,34,"24 V de l'armoire\nboucle d'arret"),(M,165.1,104.14,78.74,58.42,"boucle moteur 50 kHz\nen priorite 0"),(B,20.32,58.42,66.04,34,"SPI3 : codeur seul\nTIM1 : six PWM"),(E_,20.32,119.38,66.04,34,"SPI1 + DMA\ndeux ecrans"),(I1,322.58,50.8,71.12,30,"74HC165 : U3, U4"),(I2,322.58,96.52,71.12,30,"74HC165 : U8, U9"),(V,322.58,142.24,71.12,34,"TPIC6C595, 24 LED"),(Z,165.1,195.58,78.74,34,"TIM4 et ADC1")]
for S,x,y,w,h,t_ in B_:
    n=Sheet.all.index(S)+1
    root.o.append(f'(sheet (at {x} {y}) (size {w} {h}) (fields_autoplaced) (stroke (width 0.3) (type solid)) (fill (color 235 243 250 1.0000)) (uuid {S.uid}) (property "Sheetname" "{S.name}" (at {x} {y-0.8} 0) {eff(2.0,"left bottom",b=True)}) (property "Sheetfile" "{S.file}" (at {x} {y+h+0.6} 0) {eff(1.1,"left top")}) (instances (project "pendant" (path "/{ROOT}" (page "{n}")))))'); root.text(t_,x+4,y+h/2+4,2.0)
def fl(p,t_,x,y,c="0 90 160 1"):
    root.line(*p,w=0.7,c=c)
    if t_: root.text(t_,x,y,1.6,c=c)
fl([(86.36,73.66),(210.82,73.66),(210.82,104.14)],"6 PWM, DIAG, courant  |  CLK, DO, CSN",92,72.4); fl([(86.36,134.62),(165.1,134.62)],"SCK, MOSI, DC, RST, 2 CS, BL",92,133.4)
fl([(243.84,127.0),(307.34,127.0),(307.34,60.96),(322.58,60.96)],"USART2 + DMA : CLK, DATA, LOAD",247,125.8); fl([(307.34,111.76),(322.58,111.76)],"",0,0); fl([(307.34,127.0),(307.34,157.48),(322.58,157.48)],"",0,0)
fl([(204.47,162.56),(204.47,195.58)],"A, B, curseur",207,181); fl([(80.32,213.36),(123.19,213.36),(123.19,152.4),(165.1,152.4)],"5 V, 3,3 V, etat de l'arret",84,212.2,"170 60 20 1")
root.text("Chaque cadre est une feuille : double-clic pour l'ouvrir. Les etiquettes en forme de drapeau relient les feuilles entre elles.\nBleu : signaux. Orange : alimentation. Ce dessin est un plan de lecture ; les vraies liaisons sont dans les feuilles.",20.32,35.56,2.0)
for i in range(4): root.P[f"H{i+1}"]=root._sym(f"H{i+1}","MountingHole",g(330.2+17.78*i),g(200.66),0,None,"M3","pendant:MountingHole_3.2mm_M3","Trou de fixation M3","",(330.2+17.78*i,196.5),(330.2+17.78*i,205.5))
root.text("Quatre trous M3",327,192,1.6)
# ============ ecriture
import json
O="/home/claude/pcb/"; miss=set(C)-set().union(*[s.used for s in Sheet.all]); assert not miss,miss
for s in Sheet.all: open(O+s.file,"w").write(s.write('(sheet_instances (path "/" (page "1")))\n' if s is root else ""))
open(O+"pendant.kicad_sym","w").write('(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)\n'+"\n".join(dump(v) for v in SYM.values())+"\n)\n")
glob={n for t_ in Sheet.all for n,k in t_.lab if k=="g"}; loc={}
for s in Sheet.all:
    for n,k in s.lab:
        if k=="l" and n not in glob: loc[n]=("/" if s is root else f"/{s.name}/")+n
json.dump(loc,open(O+"noms_nets.json","w"),indent=0); print("feuilles",len(Sheet.all),"nets locaux",len(loc))
