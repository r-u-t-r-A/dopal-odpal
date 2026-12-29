from lib import *
import sys
for n in sys.argv[1:]:
    f=load('dopal:'+n); print('==',n); 
    for s,q in f['cy'].items(): print('  cy',s,q)
    for p in f['pads']: print('  ',p['n'],p['t'][:4],p['shape'][:5],p['x'],p['y'],'r',p['r'],p['w'],p['h'],p['lay'],p['drill'][1:] if p['drill'] else '')
