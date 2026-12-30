import pcbnew,stitch,sys
b=pcbnew.LoadBoard(sys.argv[1]); print('vias de masse',stitch.add(b)); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[1])
