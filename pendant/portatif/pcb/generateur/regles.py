"""Verifie sur la carte finale les regles du fichier .kicad_dru (KiCad 7 en ligne de commande ne les lit pas)."""
import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.ToMM; F=pcbnew.FromMM
s=lambda n:n.split("/")[-1]
A={"AU_A","AU_B"}; V={"+24V","+24V_IN","+24V_F"}; M={"MOT_U","MOT_V","MOT_W"}; S={"ENC_CLK","ENC_CLK_M","ENC_DO","ENC_CSN","JOG_A","JOG_B","JOG_A_IN","JOG_B_IN","POT_W","POT_ADC","SENSE_ADC"}
it=[(t,s(t.GetNetname())) for t in b.GetTracks()]+[(p,s(p.GetNetname())) for f in b.GetFootprints() for p in f.Pads()]
def mini(X,Y):
    best=(99,)
    for l in(pcbnew.F_Cu,pcbnew.B_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu):
        a=[(o,n,o.GetEffectiveShape(l)) for o,n in it if n in X and o.IsOnLayer(l)]; c=[(o,n,o.GetEffectiveShape(l)) for o,n in it if n in Y and o.IsOnLayer(l)]
        for z in b.Zones():
            if s(z.GetNetname()) in Y and z.IsOnLayer(l): c.append((z,s(z.GetNetname())+" (plan)",z.GetFilledPolysList(l)))
        for o,n,sa in a:
            for q,m,sc in c:
                lo,hi=0,F(4)
                if not sa.Collide(sc,hi) if not isinstance(sc,pcbnew.SHAPE_POLY_SET) else not sc.Collide(sa,hi): continue
                while hi-lo>F(.01):
                    k=(lo+hi)//2; hit=sc.Collide(sa,k) if isinstance(sc,pcbnew.SHAPE_POLY_SET) else sa.Collide(sc,k)
                    if hit: hi=k
                    else: lo=k
                if mm(hi)<best[0]: best=(round(mm(hi),2),n,m,b.GetLayerName(l),o.GetClass(),q.GetClass())
    return best
print("AU A / AU B (>=1.5) :",mini({"AU_A"},{"AU_B"})); print("arret / 24 V   (>=1.5) :",mini(A,V)); print("moteur / codeur, analogique (>=0.5) :",mini(M,S))
print("piste d'arret (>=1.0) :",min([mm(t.GetWidth()) for t,n in it if n in A and t.GetClass()=="PCB_TRACK"]))
h=[(mm(p.GetPosition().x),mm(p.GetPosition().y),mm(p.GetDrillSize().x),mm(min(p.GetSize().x,p.GetSize().y))) for f in b.GetFootprints() for p in f.Pads() if p.GetDrillSize().x]+[(mm(t.GetPosition().x),mm(t.GetPosition().y),mm(t.GetDrillValue()),mm(t.GetWidth())) for t in b.GetTracks() if t.GetClass()=="PCB_VIA"]
import math
print("anneau (>=0.15) :",round(min((w-d)/2 for x,y,d,w in h if w>d),3)); print("trou a trou (>=0.4) :",round(min(math.hypot(p[0]-q[0],p[1]-q[1])-(p[2]+q[2])/2 for i,p in enumerate(h) for q in h[:i]),3))
L={}
for t,n in it:
    if t.GetClass()=="PCB_TRACK": L[n]=L.get(n,0)+mm(t.GetLength())
print({k:round(L[k]) for k in("ENC_CLK","ENC_DO","ENC_CSN","UH","UL","VH","VL","WH","WL","SPI_SCK","SR_CLK","MOT_U")})

import json; json.dump({"V24":mini(A,V)[0],"AUAB":mini({"AU_A"},{"AU_B"})[0]},open("mesures.json","w"))
