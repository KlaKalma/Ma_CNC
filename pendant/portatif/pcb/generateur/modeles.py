import cadquery as cq
C=lambda *v: cq.Color(*v)
B=lambda x0,x1,y0,y1,z0,z1: cq.Workplane("XY").box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
def module(nom,x0,x1,y0,y1,rows,n,px0,couleur,pieces):
    a=cq.Assembly(); noir=C(.08,.08,.09); or_=C(.85,.7,.3)
    for i,y in enumerate(rows):
        a.add(B(px0-1.27,px0+2.54*(n-1)+1.27,y-1.27,y+1.27,0,8.5),name=f"femelle{i}",color=noir); a.add(B(px0-1.27,px0+2.54*(n-1)+1.27,y-1.27,y+1.27,8.5,11.0),name=f"male{i}",color=noir)
        p=cq.Workplane("XY").pushPoints([(px0+2.54*k,y) for k in range(n)]).rect(.64,.64).extrude(2.6).translate((0,0,11.0)); q=cq.Workplane("XY").pushPoints([(px0+2.54*k,y) for k in range(n)]).rect(.5,.5).extrude(3).translate((0,0,-3))
        a.add(p,name=f"dessus{i}",color=or_); a.add(q,name=f"dessous{i}",color=or_)
    a.add(B(x0,x1,y0,y1,11.0,12.6),name="carte",color=couleur)
    for k,(b,c) in enumerate(pieces): a.add(B(*b),name=f"piece{k}",color=c)
    a.save(nom) if hasattr(a,"save") else a.export(nom)
gris=C(.75,.76,.78); puce=C(.12,.12,.13); blanc=C(.9,.9,.88)
module("weact_stm32g474.step",0,61.42,-9.12,9.12,(7.62,-7.62),24,1.5,C(.06,.07,.09),[((-1,6.4,-4.5,4.5,12.6,15.8),gris),((27,34,-3.5,3.5,12.6,13.5),puce),((40,43.2,-1.3,1.3,12.6,13.4),gris),((12,15,-1.5,1.5,12.6,14.1),puce),((48,51.5,-3,0.5,12.6,14.4),blanc),((53.5,57,-3,0.5,12.6,14.4),blanc)])
module("tmc6300.step",-10.16,10.16,-7.62,7.62,(6.35,-6.35),8,-8.89,C(.75,.1,.1),[((-2,2,-2,2,12.6,13.5),puce),((4.5,7.7,-1.3,1.3,12.6,13.3),puce),((-7.5,-5,-1.2,1.2,12.6,14.2),gris)])
