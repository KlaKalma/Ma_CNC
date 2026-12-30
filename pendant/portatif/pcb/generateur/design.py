"""Source unique du PCB : composants, valeurs, nets, placement (mm, origine coin haut gauche)."""
XH="Connector_JST"; 
def xh(n): return ("pendant",f"XH_2.54_1x{n:02d}")   # XH au pas de 2,54 mm, 6 broches au plus
def bw(n): return 2.54*(n-1)+4.9
RES=("Resistor_THT","R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
CAP=("pendant","C_Ceramique_P2.54")
DIO=("Diode_THT","D_DO-41_SOD81_P10.16mm_Horizontal")
TPAD=("TestPoint","TestPoint_THTPad_D2.5mm_Drill1.2mm")
TGND=("pendant","Test_Masse_D4.2_T2.2")
C={}   # ref -> dict
def add(ref,val,fp,x,y,rot,nets,desc="",names=None,label=None,mpn=""):
    assert ref not in C, ref
    C[ref]=dict(val=val,fp=fp,x=x,y=y,rot=rot,nets={str(k):v for k,v in nets.items()},desc=desc,names=names or {},label=label,mpn=mpn)
W,H=168.0,90.0
DX=22.0   # la WeAct est reculee de 22 mm : la fiche USB-C se loge au-dessus de la carte

# --- WeAct STM32G474, numerotation identique a la netlist EasyEDA du 01/11/2026
bas=["GND","GND","5V","5V","B12","B13","B14","B15","C6","A8","A9","A10","A11","A12","A15","C10","C11","B3","B4","B5","B6","B7","B9","GND"]
haut=["GND","3V3","VB","C13","NR","A0","A1","A2","A3","A4","A5","A6","A7","C4","B0","B1","B2","V+","B10","B11","3V3","3V3","GND","GND"]
WN={i+1:n for i,n in enumerate(bas+haut)}
MAP={"GND":"GND","5V":"+5V_MCU","3V3":"+3V3",
 "A8":"UH","B13":"UL","A9":"VH","B14":"VL","A10":"WH","B15":"WL","B12":"DIAG","B11":"SENSE_ADC",
 "B3":"ENC_CLK_M","B4":"ENC_DO","B10":"ENC_CSN",
 "A5":"SPI_SCK","A7":"SPI_MOSI","A4":"LCD1_CS","B0":"LCD_DC","B1":"LCD_RST","A6":"LCD_BL","C4":"LCD2_CS","B2":"CL_C2",
 "B6":"JOG_A","B7":"JOG_B","A3":"POT_ADC",
 "B5":"SR_CLK_M","C6":"SR_LOAD","A15":"SR_DATA","C10":"LIEN_TX","C11":"LIEN_RX",
 "A0":"LED_3V3","A2":"SR_DOUT","A1":"CL_C1","B9":"CL_C3","C13":"CL_C4"}
add("U1","WeAct STM32G474CEU6",("pendant","WeAct_STM32G474_Long"),DX,22,0,{p:MAP[n] for p,n in WN.items() if n in MAP and p not in (45,46)},"Carte WeAct STM32G474 longue, sur 2 barrettes femelles 1x24",WN,mpn="WeAct STM32G474CEU6 Long V1.0")
# --- TMC6300
TN={1:"VIO",2:"UL",3:"UH",4:"VL",5:"VH",6:"WL",7:"WH",8:"VCP",9:"GND",10:"DIAG",11:"SEN",12:"W",13:"V",14:"U",15:"GND",16:"VIN"}
add("U2","TMC6300 (module SparkFun)",("pendant","TMC6300_SparkFun"),23.5,43,0,{1:"+3V3",2:"UL",3:"UH",4:"VL",5:"VH",6:"WL",7:"WH",9:"GND",10:"DIAG",11:"SENSE",12:"MOT_W",13:"MOT_V",14:"MOT_U",15:"GND",16:"+5V"},"Driver moteur 3 phases, 2 a 11 V MAX, sur barrettes femelles 1x8",TN,mpn="ROB-21867 (brochage SparkFun obligatoire)")
# --- Registres 74HC165
SN={1:"/PL",2:"CP",3:"D4",4:"D5",5:"D6",6:"D7",7:"/Q7",8:"GND",9:"Q7",10:"DS",11:"D0",12:"D1",13:"D2",14:"D3",15:"/CE",16:"VCC"}
def sr(ref,x,y,ds,q,ins):
    d={1:"SR_LOAD",2:"SR_CLK",8:"GND",9:q,10:ds,15:"GND",16:"+3V3"}
    for i,p in enumerate([11,12,13,14,3,4,5,6]): d[p]=ins[i]
    add(ref,"74HC165N",("Package_DIP","DIP-16_W7.62mm_Socket"),x,y,90,d,"Lecture de 8 entrees",SN,mpn="SN74HC165N")
XG=[52.6,79.6,106.6,133.6]   # bord gauche des quatre groupes registre + rappels + condensateurs
GR=[["AU_LU","SEL_X","SEL_Z","IO_I","IO_O","BP1","BP2","+3V3"],["BP3","BP4","BP5","BP6","F1","F2","F3","F4"],["CL_L1","CL_L2","CL_L3","CL_L4","F5","F6","E1","E2"],["E3","E4","E5","E6","E7","E8","E9","E10"]]
sr("U3",XG[0],57.5,"CHAINE1","SR_DATA",GR[0])
sr("U4",XG[1],57.5,"CHAINE2","CHAINE1",GR[1])
sr("U8",XG[2],57.5,"CHAINE3","CHAINE2",GR[2])
sr("U9",XG[3],57.5,"GND","CHAINE3",GR[3])
# --- 74HCT367 : six portes, 16 broches (le 74HCT365 a le meme brochage)
add("U5","74HCT367N",("Package_DIP","DIP-16_W7.62mm_Socket"),86,30.4,90,{1:"GND",2:"H_LED",3:"LED_5V",4:"H_SER",5:"LV_SER",6:"H_CLK",7:"LV_CLK",8:"GND",9:"LV_RCK",10:"H_RCK",12:"GND",14:"GND",15:"GND",16:"+5V"},"3,3 V vers 5 V : anneau LED et registre des voyants",
    {1:"/OE1",2:"A1",3:"Y1",4:"A2",5:"Y2",6:"A3",7:"Y3",8:"GND",9:"Y4",10:"A4",11:"Y5",12:"A5",13:"Y6",14:"A6",15:"/OE2",16:"VCC"},mpn="CD74HCT367E ou CD74HCT365E (DIP-16)")
# --- TPIC6C595 : registre + 8 sorties de puissance pour les voyants, 16 broches
add("U6","TPIC6C595N",("Package_DIP","DIP-16_W7.62mm_Socket"),143.5,14.4,0,{1:"+5V",2:"LV_SER",3:"VOY1",4:"VOY2",5:"VOY3",6:"VOY4",7:"LV_CLR",8:"GND",10:"LV_RCK",11:"VOY5",12:"VOY6",13:"VOY_AU",14:"VOY7",15:"LV_CLK",16:"GND"},"Commande des voyants 24 V (registre serie + 8 sorties 100 mA, 33 V max)",
    {1:"VCC",2:"SER",3:"D0",4:"D1",5:"D2",6:"D3",7:"/CLR",8:"/G",9:"SEROUT",10:"RCK",11:"D4",12:"D5",13:"D6",14:"D7",15:"SRCK",16:"GND"},mpn="TPIC6C595N (DIP-16)")
# --- Alimentation
add("PS1","R-78B5.0-2.0",("Converter_DCDC","Converter_DCDC_RECOM_R-78B-2.0_THT"),41.5,71.0,0,{1:"+24V",2:"GND",3:"+5V"},"Convertisseur 24 V vers 5 V, 2 A",{1:"VIN",2:"GND",3:"VOUT"},mpn="RECOM R-78B5.0-2.0")
add("U7","LD1117V33",("Package_TO_SOT_THT","TO-220-3_Vertical"),67.5,36.4,0,{1:"GND",2:"+3V3_LCD",3:"+5V_MCU"},"3,3 V dedie aux deux ecrans",{1:"GND",2:"VOUT",3:"VIN"},mpn="LD1117V33 (TO-220)")
add("FU1","PTC 0,75 A 60 V",("Fuse","Fuse_Bourns_MF-RHT100"),4.5,70,0,{1:"+24V_IN",2:"+24V_F"},"Fusible rearmable",mpn="RXEF075 ou MF-R075")
add("D1","1N5819",DIO,15.2,64.5,180,{2:"+24V_F",1:"+24V"},"Protection contre l'inversion du 24 V",{1:"K",2:"A"},mpn="1N5819")
add("D2","P6KE30A",("Diode_THT","D_DO-15_P10.16mm_Horizontal"),17.5,60.7,0,{1:"+24V",2:"GND"},"Ecretage des surtensions du 24 V",{1:"K",2:"A"},mpn="P6KE30A")
add("D3","1N5819",DIO,41.5,34.4,0,{2:"+5V",1:"+5V_MCU"},"Separe le 5 V moteur du 5 V de la carte",{1:"K",2:"A"},mpn="1N5819")
add("C1","100uF 50V",("Capacitor_THT","CP_Radial_D8.0mm_P3.50mm"),33.5,62,0,{1:"+24V",2:"GND"},"Reservoir 24 V",mpn="100 uF 50 V radial, diam. 8, pas 3,5")
add("C2","470uF 50V",("Capacitor_THT","CP_Radial_D10.0mm_P5.00mm"),4,54.8,0,{1:"+5V",2:"GND"},"Reservoir 5 V du moteur",mpn="470 uF 50 V radial, diam. 10, pas 5")
add("C3","100uF 50V",("Capacitor_THT","CP_Radial_D8.0mm_P3.50mm"),121.8,31,0,{1:"+5V",2:"GND"},"Reservoir 5 V de l'anneau LED (820 uF au plus en tout sur le 5 V)",mpn="100 uF 50 V radial, diam. 8, pas 3,5")
add("C4","10uF 50V",("Capacitor_THT","CP_Radial_D5.0mm_P2.00mm"),70.0,41.45,0,{1:"+3V3_LCD",2:"GND"},"Sortie du 3,3 V ecrans",mpn="10 uF 50 V radial, diam. 5, pas 2")
def c(ref,x,y,rot,a,desc,val="100nF"): add(ref,val,CAP,x,y,rot,{1:a,2:"GND"},desc,mpn=val+" 50 V ceramique, pas 2,54 mm")
c("C5",76.8,36.4,0,"+5V_MCU","Entree du 3,3 V ecrans")
c("C6",14.61,53.2,0,"+5V","Decouplage TMC6300")
c("C7",XG[0],46.0,0,"+3V3","Decouplage U3")
c("C8",XG[1],46.0,0,"+3V3","Decouplage U4")
c("C17",XG[2],46.0,0,"+3V3","Decouplage U8")
c("C9",85.7,18.1,0,"+5V","Decouplage U5")
c("C10",9.75,8.95,270,"+5V_MCU","Decouplage grand ecran")
c("C11",36.4,8.95,270,"+3V3_LCD","Decouplage ecran rond")
c("C12",141.1,8.95,270,"+3V3","Decouplage codeur moteur")
c("C13",83.7,8.95,270,"JOG_VCC","Decouplage molette","47nF")
c("C14",35.2,73.8,90,"+24V","Decouplage entree PS1")
# --- Resistances
def r(ref,val,x,y,rot,a,b,desc): add(ref,val,RES,x,y,rot,{1:a,2:b},desc,mpn=val+" 1/4 W")
r("R1","330R",82,33.7,0,"LED_5V","LED_DIN","Serie donnee LED")
r("R2","47R",36,19.6,0,"LCD2_SCK","SPI_SCK","Serie SCK grand ecran")
r("R3","47R",36,22.7,0,"LCD2_MOSI","SPI_MOSI","Serie MOSI grand ecran")
r("R4","47R",72,19.6,180,"LCD1_SCK","SPI_SCK","Serie SCK ecran rond")
r("R5","47R",72,22.7,180,"LCD1_MOSI","SPI_MOSI","Serie MOSI ecran rond")
r("R6","1k",91,14.5,0,"JOG_A_IN","JOG_A","Serie molette A")
r("R7","1k",91,17.7,0,"JOG_B_IN","JOG_B","Serie molette B")
r("R8","4k7",91,37.5,0,"JOG_A_IN","+3V3","Rappel molette A")
r("R9","4k7",91,40.7,0,"JOG_B_IN","+3V3","Rappel molette B")
r("R10","1k",73.4,25.8,180,"POT_W","POT_ADC","Filtre potentiometre")
r("R11","100R",35.2,25.8,0,"SENSE","SENSE_ADC","Filtre courant moteur")
r("R12","10k",130.0,26.6,0,"ENC_CSN","+3V3","CSN du codeur au repos a 1")
r("R16","1k",106.6,25.8,0,"LED_3V3","H_LED","Protection entree U5")
r("R17","1k",106.6,28.9,0,"SR_DOUT","H_SER","Protection entree U5")
r("R18","1k",106.6,32.0,0,"SR_CLK","H_CLK","Protection entree U5")
r("R19","1k",106.6,35.1,0,"SR_LOAD","H_RCK","Protection entree U5")
r("R13","10k",18,73.2,0,"AU_B","AU_LU","Lecture de l'arret : pont diviseur, haut")
r("R14","1k",18,70.1,0,"AU_M","AU_LU","Lecture de l'arret : pont diviseur, bas")
r("R15","330R",18,67.1,0,"AU_M","GND","Lecture de l'arret : pont diviseur, bas")
r("R20","10k",129.6,35.6,0,"+5V","LV_CLR","Effacement de U6 a la mise sous tension")
add("C51","10uF 50V",("Capacitor_THT","CP_Radial_D5.0mm_P2.00mm"),137.0,20.6,0,{1:"LV_CLR",2:"GND"},"Effacement de U6 a la mise sous tension",mpn="10 uF 50 V radial, diam. 5, pas 2")
add("C52","10uF 50V",("Capacitor_THT","CP_Radial_D5.0mm_P2.00mm"),83.5,41.0,0,{1:"+3V3_LCD",2:"GND"},"Sortie du 3,3 V ecrans, en renfort de C4",mpn="10 uF 50 V radial, diam. 5, pas 2")
r("R21","10k",48.6,18.0,0,"LED_3V3","GND","Anneau LED eteint pendant le demarrage")
r("R22","10k",48.6,21.1,0,"SR_DOUT","GND","Voyants stables pendant le demarrage")
r("R23","10k",48.6,24.2,0,"SR_CLK","GND","Voyants stables pendant le demarrage")
r("R24","47R",76.0,16.9,270,"ENC_CLK","ENC_CLK_M","Serie horloge du codeur, cote STM32")
r("R25","47R",79.5,16.9,270,"SR_CLK","SR_CLK_M","Serie horloge des registres, cote STM32")
add("C15","1nF",CAP,33.66,16.84,0,{1:"SENSE_ADC",2:"GND"},"Filtre courant moteur",mpn="1nF 50 V ceramique, pas 2,54 mm")
c("C19",XG[3],46.0,0,"+3V3","Decouplage U9")
c("C18",140.2,14.4,180,"+5V","Decouplage U6","47nF")
c("C16",64.14,16.84,0,"POT_ADC","Filtre potentiometre","47nF")
# --- Rappels boutons
for k,g in enumerate(GR):
    add(f"RN{k+1}","8x10k",("Resistor_THT","R_Array_SIP9"),XG[k]-1.0+(0.15 if k==0 else 0),73.4,0,{1:"+3V3",**{q+2:n for q,n in enumerate(g) if n not in("AU_LU","+3V3")}},"Rappels au 3,3 V, SIP-9 commun",mpn="Bourns 4609X-101-103LF")
# --- Connecteurs du haut (broche 1 a gauche)
def top(ref,n,xl,nets,names,label,desc): add(ref,f"XH-{n}",xh(n),xl+2.45,3.6,0,nets,desc,names,label,mpn=f"XH 2,54 mm, {n} broches")
top("J5",5,9.5,{1:"+5V_MCU",2:"GND",3:"LCD2_CS",4:"LCD_RST",5:"LCD_DC"},{1:"5V",2:"GND",3:"CS",4:"RST",5:"DC"},"GRAND ECRAN","Grand ecran ST7796S, broches 1 a 5 du module")
top("J25",3,25.8,{1:"LCD2_MOSI",2:"LCD2_SCK",3:"LCD_BL"},{1:"MOSI",2:"SCK",3:"BL"},"(6-8)","Grand ecran, broches 6 a 8 du module")
top("J4",4,37.0,{1:"+3V3_LCD",2:"GND",3:"LCD1_MOSI",4:"LCD1_SCK"},{1:"VCC",2:"GND",3:"MOSI",4:"SCK"},"ECRAN ROND","Ecran rond GC9A01 : alimentation et bus")
top("J26",3,50.7,{1:"LCD1_CS",2:"LCD_DC",3:"LCD_RST"},{1:"CS",2:"DC",3:"RST"},"(suite)","Ecran rond GC9A01 : CS, DC, RST")
top("J8",3,61.9,{1:"+3V3",2:"POT_W",3:"GND"},{1:"3V3",2:"CURS",3:"GND"},"POT","Potentiometre LA42DWQ-22")
top("J7",3,73.1,{1:"+5V",2:"LED_DIN",3:"GND"},{1:"5V",2:"DIN",3:"GND"},"LED","Anneau 24 LED WS2812B")
top("J6",4,84.3,{1:"JOG_VCC",2:"JOG_A_IN",3:"JOG_B_IN",4:"GND"},{1:"VCC",2:"A",3:"B",4:"0V"},"MOLETTE","Molette 60 mm, 4 bornes")
top("J24",4,98.0,{1:"CL_C1",2:"CL_C2",3:"CL_C3",4:"CL_C4"},{1:"C1",2:"C2",3:"C3",4:"C4"},"PAVE COL.","Pave numerique 4x4 : colonnes")
top("J28",4,111.7,{1:"CL_L1",2:"CL_L2",3:"CL_L3",4:"CL_L4"},{1:"L1",2:"L2",3:"L3",4:"L4"},"PAVE LIG.","Pave numerique 4x4 : lignes")
top("J3",5,141.7,{1:"+3V3",2:"ENC_CSN",3:"ENC_CLK",4:"ENC_DO",5:"GND"},{1:"VCC",2:"CSN",3:"CLK",4:"DO",5:"GND"},"CODEUR","MT6701 en SSI, meme ordre que la netlist d'origine")
add("JP2","5V / 3V3",("Connector_PinHeader_2.54mm","PinHeader_1x03_P2.54mm_Vertical"),108.8,15.0,90,{1:"+5V",2:"JOG_VCC",3:"+3V3"},"Tension de la molette : 1-2 = 5 V, 2-3 = 3,3 V",{1:"5V",2:"VCC",3:"3V3"},"V MOLETTE",mpn="Barrette 1x3 + cavalier")
# --- Bord droit
def dr(ref,n,yt,nets,names,label,desc): add(ref,f"XH-{n}",xh(n),W-5.2,yt+2.45,270,nets,desc,names,label,mpn=f"XH 2,54 mm, {n} broches")
dr("J15",6,9.3,{1:"+24V",2:"VOY1",3:"VOY2",4:"VOY3",5:"VOY_AU",6:"+24V"},{1:"24V",2:"V1",3:"V2",4:"V3",5:"VA",6:"24V"},"VOYANTS 24V","Voyants 24 V : poussoirs 1 a 3 (V1 a V3) et arret d'urgence (VA)")
dr("J27",6,27.7,{1:"+24V",2:"VOY4",3:"VOY5",4:"VOY6",5:"VOY7",6:"+24V"},{1:"24V",2:"V4",3:"V5",4:"V6",5:"V7",6:"24V"},"VOYANTS 24V","Voyants 24 V : poussoirs 4 a 6 (V4 a V6), V7 libre")
# --- Bas : puissance
MK=lambda n:("TerminalBlock_Phoenix",f"TerminalBlock_Phoenix_MKDS-1,5-{n}-5.08_1x{n:02d}_P5.08mm_Horizontal")
add("J1","CABLE ARMOIRE",MK(4),12.2,84.6,0,{1:"+24V_IN",2:"GND",3:"AU_B",4:"AU_A"},"Cable vers l'armoire : 24 V et boucle d'arret d'urgence",{1:"+24V",2:"0V",3:"AU B",4:"AU A"},"CABLE ARMOIRE",mpn="Bornier 4 x 5,08 mm")
add("J20","ARRET D'URGENCE",MK(2),33.6,84.6,0,{1:"AU_A",2:"AU_B"},"Contact NF du bouton d'arret d'urgence, relie directement a J1",{1:"A",2:"B"},"ARRET",mpn="Bornier 2 x 5,08 mm")
add("J2","MOTEUR",MK(3),5.4,36.2,270,{1:"MOT_U",2:"MOT_V",3:"MOT_W"},"Phases du moteur 2804",{1:"U",2:"V",3:"W"},"MOTEUR",mpn="Bornier 3 x 5,08 mm")
# --- Bas : boutons (broche 1 a droite, rotation 180)
def bot(ref,n,xl,nets,names,label,desc): add(ref,f"XH-{n}",xh(n),xl+2.45+2.5*(n-1),86.4,180,nets,desc,names,label,mpn=f"JST B{n}B-XH-A")
def bot(ref,n,xl,nets,names,label,desc): add(ref,f"XH-{n}",xh(n),xl+2.45+2.54*(n-1),86.4,180,nets,desc,names,label,mpn=f"XH 2,54 mm, {n} broches")
bot("J9",3,42.4,{1:"SEL_Z",2:"GND",3:"SEL_X"},{1:"Z",2:"COM",3:"X"},"AXE X/Y/Z","Selecteur d'axe (Y = aucun contact)")
bot("J10",3,53.6,{1:"IO_O",2:"GND",3:"IO_I"},{1:"O",2:"COM",3:"I"},"I / O","Double bouton I/O (vert I, rouge O)")
for k,(j_,x_) in enumerate((("J12",64.8),("J13",73.3),("J14",81.8),("J21",90.3),("J22",98.8),("J23",107.3))):
    bot(j_,2,x_,{1:f"BP{k+1}",2:"GND"},{1:"NO",2:"COM"},f"BP{k+1}",f"Poussoir {k+1}")
bot("J16",4,115.8,{1:"GND",2:"F3",3:"F2",4:"F1"},{1:"COM",2:"F3",3:"F2",4:"F1"},"F1 A F3","Touches sous l'ecran F1 a F3, un commun")
bot("J29",4,129.4,{1:"GND",2:"F6",3:"F5",4:"F4"},{1:"COM",2:"F6",3:"F5",4:"F4"},"F4 A F6","Touches sous l'ecran F4 a F6, un commun")
bot("J11",3,143.0,{1:"GND",2:"E2",3:"E1"},{1:"COM",2:"E2",3:"E1"},"LIBRE","Entrees libres E1 et E2, un commun")
def droite(ref,yt,g): dr(ref,5,yt,{1:"GND",**{q+2:n for q,n in enumerate(g)}},{1:"COM",**{q+2:n for q,n in enumerate(g)}},"LIBRE",f"Entrees libres {g[0]} a {g[-1]}, un commun")
droite("J18",46.1,GR[3][:4]); droite("J19",62.0,GR[3][4:])
# condensateurs anti-parasites des entrees
nc=20
for k,g in enumerate(GR):
    for q,n in enumerate(g):
        if n=="+3V3": continue
        c(f"C{nc}",XG[k]-1.9+q*2.95,61.6,270,n,"Anti-parasite "+n,"47nF" if k==0 else "22nF"); nc+=1
# --- Cavalier USB, extension
add("JP1","TEST USB",("Connector_PinHeader_2.54mm","PinHeader_1x02_P2.54mm_Vertical"),57.5,33.5,90,{1:"+5V_MCU",2:"+5V"},"Ferme : tout le 5 V vient de l'USB, pour essais sans 24 V",{1:"MCU",2:"5V"},"TEST USB",mpn="Barrette 1x2 + cavalier")
top("J17",5,125.4,{1:"+5V",2:"+3V3",3:"GND",4:"LIEN_TX",5:"LIEN_RX"},{1:"5V",2:"3V3",3:"GND",4:"TX",5:"RX"},"2e STM32","Liaison serie UART4 vers une 2e STM32 future (TX = PC10, RX = PC11)")
# --- Points de test
tp=[("+3V3_LCD",131.6,41.2),("+3V3",136.5,41.2),("+5V_MCU",141.4,41.2),("+5V",146.3,41.2),("+24V",151.2,41.2),
 ("MOT_U",20.6,56.6),("MOT_V",25,56.6),("MOT_W",29.4,56.6),("SENSE",36.5,48.8),("DIAG",41,48.8),
 ("UH",36.5,40.5),("UL",41,40.5),("ENC_CLK",45.7,44.2),("ENC_DO",45.7,49.4),("ENC_CSN",132.4,17.0),
 ("SPI_SCK",54.5,40),("SPI_MOSI",59,40),("JOG_A",61.8,46.5),("JOG_B",66.5,46.5),("LED_DIN",97.6,34.2),("POT_ADC",63.5,40),
 ("SR_CLK",71.2,46.5),("SR_LOAD",75.9,46.5),("SR_DATA",89.5,46.5)]
for i,(n,x,y) in enumerate(tp): add(f"TP{i+1}",n,TPAD,x,y,0,{1:n},"Point de test "+n)
for i,(x,y) in enumerate([(13.2,59.4),(46.8,56.2),(124.0,20.2),(156.8,81.0)]): add(f"TP{30+i}","GND",TGND,x,y,0,{1:"GND"},"Point de test masse")
HOLES=[(5,5),(W-5,5),(5,85),(W-5,85)]
