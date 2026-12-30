"""Boucle d'arret tracee a la main : AU B passe sur la face du dessous, loin des pastilles AU A."""
import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.ToMM; F=pcbnew.FromMM; P=lambda x,y: pcbnew.VECTOR2I(F(40+x),F(40+y))
for t in list(b.GetTracks()):
    n=t.GetNetname()
    if n in("AU_A","AU_B"):
        ys=[mm(t.GetStart().y)-40,mm(t.GetEnd().y)-40]; xs=[mm(t.GetStart().x)-40,mm(t.GetEnd().x)-40]
        print(n,t.GetClass(),b.GetLayerName(t.GetLayer()),[round(v,2) for v in xs+ys],mm(t.GetWidth()))
        if n=="AU_A" or t.GetLayer()==pcbnew.B_Cu: b.Delete(t)
def tr(n,l,*p):
    for a,c in zip(p,p[1:]): k=pcbnew.PCB_TRACK(b); k.SetStart(P(*a)); k.SetEnd(P(*c)); k.SetWidth(F(1.2)); k.SetLayer(l); k.SetNet(b.FindNet(n)); b.Add(k)
tr("AU_A",pcbnew.F_Cu,(27.44,84.6),(33.6,84.6))
tr("AU_B",pcbnew.B_Cu,(22.36,84.6),(22.36,87.3),(23.56,88.5),(37.48,88.5),(38.68,87.3),(38.68,84.6))
b.Save(sys.argv[2])
