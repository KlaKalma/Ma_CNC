TPL={"+24V":"+24V","+5V":"+5V","+5V_MCU":"5V MCU","+3V3":"3V3","+3V3_LCD":"3V3 LCD","MOT_U":"U","MOT_V":"V","MOT_W":"W","SENSE":"SENSE","DIAG":"DIAG","UH":"UH","UL":"UL",
 "ENC_CLK":"COD CLK","ENC_DO":"COD DO","ENC_CSN":"COD CSN","SPI_SCK":"SCK","SPI_MOSI":"MOSI","JOG_A":"MOL A","JOG_B":"MOL B","LED_DIN":"LED","POT_ADC":"POT","SR_CLK":"SR CK","SR_LOAD":"SR LD","SR_DATA":"SR DA","GND":"GND"}
ABOVE={"MOT_U","MOT_V","MOT_W","JOG_A","JOG_B","SR_CLK","SR_LOAD","SR_DATA","+3V3","ENC_CSN"}
def draw(b,text,C,pcbnew):
    ox,oy=40.0,40.0; mm=pcbnew.ToMM
    for ref,d in C.items():
        f=b.FindFootprintByReference(ref); r=f.Reference(); x,y=d["x"],d["y"]
        ps=[(mm(p.GetPosition().x)-ox,mm(p.GetPosition().y)-oy,p.GetNumber()) for p in f.Pads()]
        cx=(min(p[0] for p in ps)+max(p[0] for p in ps))/2; cy=(min(p[1] for p in ps)+max(p[1] for p in ps))/2
        def setref(px,py,rot=0): r.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(ox+px),pcbnew.FromMM(oy+py))); r.SetTextAngleDegrees(rot-d["rot"]); r.SetKeepUpright(True)
        v=d["val"]
        if ref.startswith("TP"):
            n=d["nets"]["1"]; up = n in ABOVE or ref=="TP32"
            text(TPL[n],x,y+(-1.95 if up else 1.95),0.8)
        elif ref[0]=="R" and ref[1]!="N":
            w3=len(ref)>2; setref(cx-(2.05 if w3 else 1.7),cy); text(v,cx+(1.35 if w3 else 1.1),cy,0.8)
        elif ref.startswith("RN"): setref(cx-2.2,cy+2.3); text(v,cx+2.0,cy+2.3,0.8)
        elif ref in("U3","U4","U5","U6"): setref(cx-4.2,cy); text(v,cx+1.8,cy,0.8)
        elif ref=="U7": setref(cx-4.6,cy+2.05); text("LD1117V33",cx+0.4,cy+2.05,0.8)
        elif ref=="U1": setref(8.8,26.2)
        elif ref=="PS1": setref(cx,73.6); text("R-78B5.0-2.0",cx,75.0,0.8); text("5V 2A",cx,76.4,0.8)
        elif ref=="FU1": setref(cx-4.4,68.3); text("PTC 0,75A",cx+0.6,68.3,0.8)
        elif ref in("D1","D2","D3"):
            if ref=="D2": setref(cx+0.4,cy-0.75); text(v,cx+0.4,cy+0.75,0.8)
            else: setref(cx+(0.4 if ref!="D1" else -0.6),cy); text(v,cx,cy+2.25,0.8)
        elif ref in("C1","C2","C3","C4"):
            rad={"C1":4,"C2":5,"C3":5,"C4":2.5}[ref]
            if ref=="C3": setref(cx-5.4,cy+rad+1.0); text(v,cx+0.0,cy+rad+1.0,0.8)
            elif ref=="C4": setref(cx-2.0,cy+rad+0.95); text("10uF 50V",cx+2.6,cy+rad+0.95,0.8)
            else:
                dx=0.8 if ref=="C4" else 0
                setref(cx-3.1+dx,cy-rad-1.0); text(v,cx+2.3+dx,cy-rad-1.0,0.8)
        elif ref[0]=="C":
            r.SetVisible(False); q=f"{ref} {v}"
            if ref in("C10","C12","C13"): text(q,cx-1.95,cy-(1.0 if ref=="C10" else 0),0.8,90)
            elif ref=="C11": text("C11",cx-1.75,11.0,0.8,90); text(v,cx+2.0,10.2,0.8,90)
            elif ref in("C15","C16"): text(q,cx+5.3,cy,0.8)
            elif ref in("C7","C8"): text(q,cx,cy-1.95,0.8)
            elif ref=="C9": text(q,cx,cy-1.95,0.8)
            elif ref in("C5","C6"): text(q,cx,cy-1.95 if ref=="C6" else cy+1.95,0.8)
            elif int(ref[1:])>=20: text(q,cx,69.0,0.8,90)
            else: text(q,cx-1.95,cy-(1.6 if ref=="C14" else 0),0.8,90)
        # connecteurs
        if ref in("J3","J4","J5","J6","J7","J8"):
            r.SetVisible(False)
            for px,py,n in ps: text(d["names"][int(n)],px,8.95,0.8,90)
            text(f'{ref} {d["label"]}',cx,11.75,0.95)
        elif ref in("J9","J10","J11","J12","J13","J14","J16"):
            r.SetVisible(False)
            for px,py,n in ps: text(d["names"][int(n)],px,81.15,0.8,90)
            lab=d["label"]
            if ref=="J9": text("J9 AXE X/Y/Z",cx,78.75,0.8)
            else: text(ref,cx,76.9,0.8); text(lab,cx,78.35,0.95 if len(lab)<9 else 0.85)
        elif ref in("J1","J2"):
            r.SetVisible(False)
            for px,py,n in ps: text(d["names"][int(n)],px,78.2,0.95)
            text(f'{ref} {d["label"]}',cx,76.4,1.0)
        elif ref=="J15":
            r.SetVisible(False)
            for px,py,n in ps: text(d["names"][int(n)],129.0,py,0.8)
            text("J15 VOYANTS 24V",126.6,58.8,0.95,90)
        elif ref=="J17":
            r.SetVisible(False)
            for px,py,n in ps: text(d["names"][int(n)],px,cy+3.6,0.8,90)
            text("J17 2e STM32",cx,cy-2.7,0.95)
        elif ref=="JP2":
            r.SetVisible(False)
            for px,py,n in ps: text(d["names"][int(n)],px,cy+3.4,0.8,90)
            text("JP2 V MOLETTE",cx,10.0,0.8)
        elif ref=="JP1":
            r.SetVisible(False); text("JP1 TEST USB",cx+0.6,cy+2.6,0.8)
    text("PENDANT CNC",47.6,59.6,1.1); text("v1.1  12/2026",47.6,61.5,0.9)
    B=pcbnew.B_SilkS
    text("PENDANT CNC  v1.1",92,75.6,2.0,0,B); text("STM32G474 + TMC6300 + MT6701",92,78.6,1.2,0,B); text("Entree 24 V DC  -  moteur en 5 V",92,80.9,1.1,0,B)
