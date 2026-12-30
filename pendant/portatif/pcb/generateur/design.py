"""Source unique du PCB : composants, valeurs, nets, placement (mm, origine coin haut gauche)."""
XH="Connector_JST"; 
def xh(n): return (XH,f"JST_XH_B{n}B-XH-A_1x{n:02d}_P2.50mm_Vertical")
RES=("Resistor_THT","R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
CAP=("pendant","C_Ceramique_P2.54")
DIO=("Diode_THT","D_DO-41_SOD81_P10.16mm_Horizontal")
TPAD=("TestPoint","TestPoint_THTPad_D2.5mm_Drill1.2mm")
TGND=("pendant","Test_Masse_D4.2_T2.2")
C={}   # ref -> dict
def add(ref,val,fp,x,y,rot,nets,desc="",names=None,label=None,mpn=""):
    assert ref not in C, ref
    C[ref]=dict(val=val,fp=fp,x=x,y=y,rot=rot,nets={str(k):v for k,v in nets.items()},desc=desc,names=names or {},label=label,mpn=mpn)
W,H=140.0,90.0

# --- WeAct STM32G474, numerotation identique a la netlist EasyEDA du 01/11/2026
bas=["GND","GND","5V","5V","B12","B13","B14","B15","C6","A8","A9","A10","A11","A12","A15","C10","C11","B3","B4","B5","B6","B7","B9","GND"]
haut=["GND","3V3","VB","C13","NR","A0","A1","A2","A3","A4","A5","A6","A7","C4","B0","B1","B2","V+","B10","B11","3V3","3V3","GND","GND"]
WN={i+1:n for i,n in enumerate(bas+haut)}
MAP={"GND":"GND","5V":"+5V_MCU","3V3":"+3V3",
 "A8":"UH","B13":"UL","A9":"VH","B14":"VL","A10":"WH","B15":"WL","B12":"DIAG","B11":"SENSE_ADC",
 "B3":"ENC_CLK","B4":"ENC_DO","B10":"ENC_CSN",
 "A5":"SPI_SCK","A7":"SPI_MOSI","A4":"LCD1_CS","B0":"LCD_DC","B1":"LCD_RST","A6":"LCD_BL","C4":"LCD2_CS","B2":"LAMP5",
 "B6":"JOG_A","B7":"JOG_B","A2":"POT_ADC",
 "C6":"SR_CLK","B5":"SR_LOAD","C13":"SR_DATA","C10":"LIEN_TX","C11":"LIEN_RX",
 "A0":"LED_3V3","A1":"LAMP1","A3":"LAMP2","A15":"LAMP3","B9":"LAMP4"}
add("U1","WeAct STM32G474CEU6",("pendant","WeAct_STM32G474_Long"),0,22,0,{p:MAP[n] for p,n in WN.items() if n in MAP and p not in (45,46)},"Carte WeAct STM32G474 longue, sur 2 barrettes femelles 1x24",WN,mpn="WeAct STM32G474CEU6 Long V1.0")
# --- TMC6300
TN={1:"VIO",2:"UL",3:"UH",4:"VL",5:"VH",6:"WL",7:"WH",8:"VCP",9:"GND",10:"DIAG",11:"SEN",12:"W",13:"V",14:"U",15:"GND",16:"VIN"}
add("U2","TMC6300 (module SparkFun)",("pendant","TMC6300_SparkFun"),23.5,43,0,{1:"+3V3",2:"UL",3:"UH",4:"VL",5:"VH",6:"WL",7:"WH",9:"GND",10:"DIAG",11:"SENSE",12:"MOT_W",13:"MOT_V",14:"MOT_U",15:"GND",16:"+5V"},"Driver moteur 3 phases, 2 a 11 V MAX, sur barrettes femelles 1x8",TN,mpn="ROB-21867 ou compatible")
# --- Registres 74HC165
SN={1:"/PL",2:"CP",3:"D4",4:"D5",5:"D6",6:"D7",7:"/Q7",8:"GND",9:"Q7",10:"DS",11:"D0",12:"D1",13:"D2",14:"D3",15:"/CE",16:"VCC"}
def sr(ref,x,y,ds,q,ins):
    d={1:"SR_LOAD",2:"SR_CLK",8:"GND",9:q,10:ds,15:"GND",16:"+3V3"}
    for i,p in enumerate([11,12,13,14,3,4,5,6]): d[p]=ins[i]
    add(ref,"74HC165N",("Package_DIP","DIP-16_W7.62mm_Socket"),x,y,90,d,"Lecture de 8 entrees",SN,mpn="SN74HC165N")
XG=[52.6,80.6,108.6]   # bord gauche des trois groupes registre + rappels + condensateurs
GR=[["SEL_X","SEL_Z","IO_I","IO_O","BP1","BP2","BP3","BP4"],["F1","F2","F3","F4","E1","E2","E3","E4"],["E5","E6","E7","E8","E9","E10","E11","E12"]]
sr("U3",XG[0],57.5,"CHAINE1","SR_DATA",GR[0])
sr("U4",XG[1],57.5,"CHAINE2","CHAINE1",GR[1])
sr("U8",XG[2],57.5,"GND","CHAINE2",GR[2])
# --- 74AHCT125
add("U5","74AHCT125N",("Package_DIP","DIP-14_W7.62mm_Socket"),86,29.6,90,{1:"GND",2:"LED_3V3",3:"LED_5V",4:"+5V",5:"GND",7:"GND",9:"GND",10:"+5V",12:"GND",13:"+5V",14:"+5V"},"Donnee des LED : 3,3 V vers 5 V",
    {1:"/OE1",2:"A1",3:"Y1",4:"/OE2",5:"A2",6:"Y2",7:"GND",8:"Y3",9:"A3",10:"/OE3",11:"Y4",12:"A4",13:"/OE4",14:"VCC"},mpn="SN74AHCT125N")
# --- ULN2003
add("U6","ULN2003AN",("Package_DIP","DIP-16_W7.62mm_Socket"),107,34.5,90,{1:"LAMP1",2:"LAMP2",3:"LAMP3",4:"LAMP4",5:"LAMP5",8:"GND",9:"+24V",12:"VOY5",13:"VOY4",14:"VOY3",15:"VOY2",16:"VOY1"},"Commande des voyants 24 V",
    {1:"IN1",2:"IN2",3:"IN3",4:"IN4",5:"IN5",6:"IN6",7:"IN7",8:"GND",9:"COM",10:"OUT7",11:"OUT6",12:"OUT5",13:"OUT4",14:"OUT3",15:"OUT2",16:"OUT1"},mpn="ULN2003AN")
# --- Alimentation
add("PS1","R-78B5.0-2.0",("Converter_DCDC","Converter_DCDC_RECOM_R-78B-2.0_THT"),41.5,71.0,0,{1:"+24V",2:"GND",3:"+5V"},"Convertisseur 24 V vers 5 V, 2 A",{1:"VIN",2:"GND",3:"VOUT"},mpn="RECOM R-78B5.0-2.0")
add("U7","LD1117V33",("Package_TO_SOT_THT","TO-220-3_Vertical"),67.5,34.5,0,{1:"GND",2:"+3V3_LCD",3:"+5V_MCU"},"3,3 V dedie aux deux ecrans",{1:"GND",2:"VOUT",3:"VIN"},mpn="LD1117V33 (TO-220)")
add("FU1","PTC 0,75 A 60 V",("Fuse","Fuse_Bourns_MF-RHT100"),4.5,70,0,{1:"+24V_IN",2:"+24V_F"},"Fusible rearmable",mpn="RXEF075 ou MF-R075")
add("D1","1N5819",DIO,15.2,64.5,180,{2:"+24V_F",1:"+24V"},"Protection contre l'inversion du 24 V",{1:"K",2:"A"},mpn="1N5819")
add("D2","P6KE30A",("Diode_THT","D_DO-15_P10.16mm_Horizontal"),17.5,60.5,0,{1:"+24V",2:"GND"},"Ecretage des surtensions du 24 V",{1:"K",2:"A"},mpn="P6KE30A")
add("D3","1N5819",DIO,41.5,34.4,0,{2:"+5V",1:"+5V_MCU"},"Separe le 5 V moteur du 5 V de la carte",{1:"K",2:"A"},mpn="1N5819")
add("C1","100uF 50V",("Capacitor_THT","CP_Radial_D8.0mm_P3.50mm"),33.5,62,0,{1:"+24V",2:"GND"},"Reservoir 24 V",mpn="100 uF 50 V radial, diam. 8, pas 3,5")
add("C2","470uF 50V",("Capacitor_THT","CP_Radial_D10.0mm_P5.00mm"),4,47,0,{1:"+5V",2:"GND"},"Reservoir 5 V du moteur",mpn="470 uF 50 V radial, diam. 10, pas 5")
add("C3","470uF 50V",("Capacitor_THT","CP_Radial_D10.0mm_P5.00mm"),75.5,17.6,0,{1:"+5V",2:"GND"},"Reservoir 5 V de l'anneau LED",mpn="470 uF 50 V radial, diam. 10, pas 5")
add("C4","10uF 50V",("Capacitor_THT","CP_Radial_D5.0mm_P2.00mm"),70.0,39.9,0,{1:"+3V3_LCD",2:"GND"},"Sortie du 3,3 V ecrans",mpn="10 uF 50 V radial, diam. 5, pas 2")
def c(ref,x,y,rot,a,desc,val="100nF"): add(ref,val,CAP,x,y,rot,{1:a,2:"GND"},desc,mpn=val+" 50 V ceramique, pas 2,54 mm")
c("C5",76.8,34.5,0,"+5V_MCU","Entree du 3,3 V ecrans")
c("C6",10.4,55.2,0,"+5V","Decouplage TMC6300")
c("C7",XG[0],46.0,0,"+3V3","Decouplage U3")
c("C8",XG[1],46.0,0,"+3V3","Decouplage U4")
c("C17",XG[2],46.0,0,"+3V3","Decouplage U8")
c("C9",85.7,18.1,0,"+5V","Decouplage U5")
c("C10",9.3,8.95,270,"+5V_MCU","Decouplage grand ecran")
c("C11",35.3,8.95,270,"+3V3_LCD","Decouplage ecran rond")
c("C12",113.6,8.95,270,"+3V3","Decouplage codeur moteur")
c("C13",84.8,8.95,270,"JOG_VCC","Decouplage molette","47nF")
c("C14",35.2,73.8,90,"+24V","Decouplage entree PS1")
# --- Resistances
def r(ref,val,x,y,rot,a,b,desc): add(ref,val,RES,x,y,rot,{1:a,2:b},desc,mpn=val+" 1/4 W")
r("R1","330R",82,33.2,0,"LED_5V","LED_DIN","Serie donnee LED")
r("R2","47R",14,19.6,0,"LCD2_SCK","SPI_SCK","Serie SCK grand ecran")
r("R3","47R",14,22.7,0,"LCD2_MOSI","SPI_MOSI","Serie MOSI grand ecran")
r("R4","47R",50,19.6,180,"LCD1_SCK","SPI_SCK","Serie SCK ecran rond")
r("R5","47R",50,22.7,180,"LCD1_MOSI","SPI_MOSI","Serie MOSI ecran rond")
r("R6","1k",91,14.5,0,"JOG_A_IN","JOG_A","Serie molette A")
r("R7","1k",91,17.7,0,"JOG_B_IN","JOG_B","Serie molette B")
r("R8","4k7",91,37.5,0,"JOG_A_IN","+3V3","Rappel molette A")
r("R9","4k7",91,40.7,0,"JOG_B_IN","+3V3","Rappel molette B")
r("R10","1k",51.4,25.8,180,"POT_W","POT_ADC","Filtre potentiometre")
r("R11","100R",13.2,25.8,0,"SENSE","SENSE_ADC","Filtre courant moteur")
r("R12","10k",117,19.2,0,"ENC_CSN","+3V3","CSN du codeur au repos a 1")
add("C15","1nF",CAP,11.66,16.7,0,{1:"SENSE_ADC",2:"GND"},"Filtre courant moteur",mpn="1nF 50 V ceramique, pas 2,54 mm")
c("C16",42.14,16.7,0,"POT_ADC","Filtre potentiometre","47nF")
# --- Rappels boutons
for k,g in enumerate(GR):
    add(f"RN{k+1}","8x10k",("Resistor_THT","R_Array_SIP9"),XG[k]-1.0-(1.0 if k==2 else -0.15 if k==0 else 0),73.4,0,{1:"+3V3",**{q+2:n for q,n in enumerate(g)}},"Rappels au 3,3 V, SIP-9 commun",mpn="Bourns 4609X-101-103LF")
# --- Connecteurs du haut (broche 1 a gauche)
def top(ref,n,xl,nets,names,label,desc): add(ref,f"XH-{n}",xh(n),xl+2.45,3.6,0,nets,desc,names,label,mpn=f"JST B{n}B-XH-A")
top("J5",8,10,{1:"+5V_MCU",2:"GND",3:"LCD2_CS",4:"LCD_RST",5:"LCD_DC",6:"LCD2_MOSI",7:"LCD2_SCK",8:"LCD_BL"},{1:"5V",2:"GND",3:"CS",4:"RST",5:"DC",6:"MOSI",7:"SCK",8:"BL"},"GRAND ECRAN","Grand ecran 4 pouces ST7796S : memes broches 1 a 8 que le module")
top("J4",8,36.3,{1:"+3V3_LCD",2:"GND",3:"LCD1_MOSI",4:"LCD1_SCK",5:"LCD1_CS",6:"LCD_DC",7:"LCD_RST",8:"LCD_BL"},{1:"VCC",2:"GND",3:"MOSI",4:"SCK",5:"CS",6:"DC",7:"RST",8:"BL"},"ECRAN ROND","Ecran GC9A01, meme ordre que la netlist d'origine")
top("J8",3,60.4,{1:"+3V3",2:"POT_W",3:"GND"},{1:"3V3",2:"CURS",3:"GND"},"POT","Potentiometre LA42DWQ-22")
top("J7",3,72,{1:"+5V",2:"LED_DIN",3:"GND"},{1:"5V",2:"DIN",3:"GND"},"LED","Anneau 24 LED WS2812B")
top("J6",4,85.5,{1:"JOG_VCC",2:"JOG_A_IN",3:"JOG_B_IN",4:"GND"},{1:"VCC",2:"A",3:"B",4:"0V"},"MOLETTE","Molette 60 mm, 4 bornes")
top("J3",5,115,{1:"+3V3",2:"ENC_CSN",3:"ENC_CLK",4:"ENC_DO",5:"GND"},{1:"VCC",2:"CSN",3:"CLK",4:"DO",5:"GND"},"CODEUR","MT6701 en SSI, meme ordre que la netlist d'origine")
add("JP2","5V / 3V3",("Connector_PinHeader_2.54mm","PinHeader_1x03_P2.54mm_Vertical"),104.0,15.0,90,{1:"+5V",2:"JOG_VCC",3:"+3V3"},"Tension de la molette : 1-2 = 5 V, 2-3 = 3,3 V",{1:"5V",2:"VCC",3:"3V3"},"V MOLETTE",mpn="Barrette 1x3 + cavalier")
# --- Bord droit
add("J15","XH-6",xh(6),134.8,14,270,{1:"+24V",2:"VOY1",3:"VOY2",4:"VOY3",5:"VOY4",6:"VOY5"},"Voyants 24 V des quatre poussoirs (V1 a V4) et de l'arret d'urgence (V5)",{1:"24V",2:"V1",3:"V2",4:"V3",5:"V4",6:"V5"},"VOYANTS 24V",mpn="JST B6B-XH-A")
# --- Bas : puissance
add("J1","24V",("TerminalBlock_Phoenix","TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"),12.2,84.6,0,{1:"+24V_IN",2:"GND"},"Arrivee 24 V",{1:"+24V",2:"0V"},"24V",mpn="Bornier 2 x 5,08 mm")
add("J2","MOTEUR",("TerminalBlock_Phoenix","TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal"),24.5,84.6,0,{1:"MOT_U",2:"MOT_V",3:"MOT_W"},"Phases du moteur 2804",{1:"U",2:"V",3:"W"},"MOTEUR",mpn="Bornier 3 x 5,08 mm")
# --- Bas : boutons (broche 1 a droite, rotation 180)
def bot(ref,n,xl,nets,names,label,desc): add(ref,f"XH-{n}",xh(n),xl+2.45+2.5*(n-1),86.4,180,nets,desc,names,label,mpn=f"JST B{n}B-XH-A")
bot("J9",3,42.4,{1:"SEL_X",2:"GND",3:"SEL_Z"},{1:"X",2:"COM",3:"Z"},"AXE X/Y/Z","Selecteur d'axe (Y = aucun contact)")
bot("J10",3,53.6,{1:"IO_I",2:"GND",3:"IO_O"},{1:"I",2:"COM",3:"O"},"I / O","Double bouton I/O (vert I, rouge O)")
bot("J12",2,64.8,{1:"BP1",2:"GND"},{1:"NO",2:"COM"},"BP1","Poussoir 1")
bot("J13",2,73.5,{1:"BP2",2:"GND"},{1:"NO",2:"COM"},"BP2","Poussoir 2")
bot("J14",2,82.2,{1:"BP3",2:"GND"},{1:"NO",2:"COM"},"BP3","Poussoir 3")
bot("J21",2,90.9,{1:"BP4",2:"GND"},{1:"NO",2:"COM"},"BP4","Poussoir 4")
bot("J16",5,99.6,{1:"GND",2:"F1",3:"F2",4:"F3",5:"F4"},{1:"COM",2:"F1",3:"F2",4:"F3",5:"F4"},"TOUCHES","Touches multifonctions F1 a F4, un commun")
bot("J11",5,115.9,{1:"GND",2:"E1",3:"E2",4:"E3",5:"E4"},{1:"COM",2:"E1",3:"E2",4:"E3",5:"E4"},"LIBRE","Entrees libres E1 a E4, un commun")
def droite(ref,y,g): add(ref,"XH-5",xh(5),134.8,y,270,{1:"GND",**{q+2:n for q,n in enumerate(g)}},f"Entrees libres {g[0]} a {g[-1]}, un commun",{1:"COM",**{q+2:n for q,n in enumerate(g)}},"LIBRE",mpn="JST B5B-XH-A")
droite("J18",36.5,GR[2][:4]); droite("J19",56.0,GR[2][4:])
# condensateurs anti-parasites des entrees
nc=20
for k,g in enumerate(GR):
    for q,n in enumerate(g):
        c(f"C{nc}",XG[k]-1.9+q*2.95,61.6,270,n,"Anti-parasite "+n,"47nF" if k==0 else "22nF"); nc+=1
# --- Cavalier USB, extension
add("JP1","TEST USB",("Connector_PinHeader_2.54mm","PinHeader_1x02_P2.54mm_Vertical"),57.5,33.5,90,{1:"+5V_MCU",2:"+5V"},"Ferme : tout le 5 V vient de l'USB, pour essais sans 24 V",{1:"MCU",2:"5V"},"TEST USB",mpn="Barrette 1x2 + cavalier")
top("J17",5,98.9,{1:"+5V",2:"+3V3",3:"GND",4:"LIEN_TX",5:"LIEN_RX"},{1:"5V",2:"3V3",3:"GND",4:"TX",5:"RX"},"2e STM32","Liaison serie UART4 vers une 2e STM32 future (TX = PC10, RX = PC11)")
# --- Points de test
tp=[("+3V3_LCD",106.5,40.4),("+3V3",111.5,40.4),("+5V_MCU",116.5,40.4),("+5V",121.5,40.4),("+24V",126.6,40.4),
 ("MOT_U",18.6,56.2),("MOT_V",23,56.2),("MOT_W",27.4,56.2),("SENSE",36.5,48.8),("DIAG",41,48.8),
 ("UH",36.5,40.5),("UL",41,40.5),("ENC_CLK",45.7,44.2),("ENC_DO",45.7,49.4),("ENC_CSN",121.8,15.3),
 ("SPI_SCK",65.5,14.6),("SPI_MOSI",70,14.6),("JOG_A",61.8,46.5),("JOG_B",66.5,46.5),("LED_DIN",82,25.2),("POT_ADC",65.5,19.8),
 ("SR_CLK",71.2,46.5),("SR_LOAD",75.9,46.5),("SR_DATA",89.5,46.5)]
for i,(n,x,y) in enumerate(tp): add(f"TP{i+1}",n,TPAD,x,y,0,{1:n},"Point de test "+n)
for i,(x,y) in enumerate([(5,57),(46.8,56.2),(113.6,20.6),(134.6,75.6)]): add(f"TP{30+i}","GND",TGND,x,y,0,{1:"GND"},"Point de test masse")
HOLES=[(5,5),(135,5),(5,85),(135,85)]
