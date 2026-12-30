import subprocess,cairosvg,io,pcbnew,numpy as np
from PIL import Image,ImageDraw
SRC="out/pendant_cnc_pcb/pendant.kicad_pcb"; W=2400; s=W/140.0; H=int(90*s)
b=pcbnew.LoadBoard(SRC)
def lay(n):
    subprocess.run(["kicad-cli","pcb","export","svg","--layers",n+",Edge.Cuts","--black-and-white","--exclude-drawing-sheet","--page-size-mode","2","-o","/tmp/l.svg",SRC],stdout=subprocess.DEVNULL,check=True)
    im=Image.open(io.BytesIO(cairosvg.svg2png(url="/tmp/l.svg",output_width=int(round(140.1*s)),background_color="white"))).convert("L"); o=int(round(.05*s)); im=im.crop((o,o,o+W,o+H)); return 1-np.asarray(im,float)/255
def make(side,out):
    cu,ms,sk=lay(side+".Cu"),lay(side+".Mask"),lay(side+".SilkS"); im=np.zeros((H,W,3)); im[:]=(14,74,58)
    def mix(m,c,a=1): 
        k=np.clip(m,0,1)[...,None]*a; im[:]=im*(1-k)+np.array(c)*k
    mix(cu,(24,112,84)); mix(sk*(1-np.clip(ms,0,1)),(240,240,232)); mix(ms,(214,176,92))
    I=Image.fromarray(im.astype("uint8")); d=ImageDraw.Draw(I)
    hs=[(p.GetPosition(),p.GetDrillSize().x) for p in b.GetPads()]+[(t.GetPosition(),t.GetDrill()) for t in b.GetTracks() if t.GetClass()=="PCB_VIA"]
    for p,dr in hs:
        x,y,r=(pcbnew.ToMM(p.x)-40)*s,(pcbnew.ToMM(p.y)-40)*s,pcbnew.ToMM(dr)/2*s; d.ellipse((x-r,y-r,x+r,y+r),fill=(28,30,32))
    m=Image.new("L",(W,H),0); ImageDraw.Draw(m).rounded_rectangle((0,0,W-1,H-1),3*s,fill=255); bg=Image.new("RGB",(W+80,H+80),(245,244,240)); bg.paste(I,(40,40),m)
    if side=="B": bg=bg.transpose(Image.FLIP_LEFT_RIGHT)
    bg.save(out)
make("F","out/pcb_dessus.png"); make("B","out/pcb_dessous.png")
