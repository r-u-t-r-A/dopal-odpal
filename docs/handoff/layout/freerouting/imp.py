import pcbnew,sys
p='/tmp/claude-1000/s/355935164456/scratchpad/layout/fr/';k=sys.argv[1]
b=pcbnew.LoadBoard(p+'r.kicad_pcb');print(pcbnew.ImportSpecctraSES(b,p+f'r{k}.ses'));pcbnew.ZONE_FILLER(b).Fill(b.Zones());b.Save(p+f'o{k}.kicad_pcb')
