"""Writes races 2 to 6 for the game: maps, tiles, swap lists (banks 5 to 7), colours per block (bank 2) and moving parts (bank 0)."""
import numpy as np,json
from paint2 import COL,P3,SKY,BLK,WHT,WD,WL
import build
from rects import rect
M='./mod/src/mm/'
enc=lambda x:np.packbits((x&1).astype(np.uint8),axis=1).tobytes()+np.packbits((x>>1&1).astype(np.uint8),axis=1).tobytes()
info={}
for c in range(1,6):
    b=np.load(f'r/b{c}.npz');T=b['T'].copy();n=c+1
    open(M+f'race{n}_tiles.bin','wb').write(b''.join(enc(t) for t in T))
    open(M+f'race{n}_map.bin','wb').write(b['nt'][:,::-1].tobytes())
    i=b['init'];open(M+f'race{n}_first_lo.bin','wb').write(bytes(int(v)&255 for v in i));open(M+f'race{n}_first_hi.bin','wb').write(bytes(int(v)>>8 for v in i))
    L=[f'mm_race{n}_swaps:','    .word 0, 0, 0, 0']
    for q,s,o,w in b['E']:L.append(f'    .word {q}, {s*16}, mm_race{n}_tiles + {o*16}, mm_race{n}_tiles + {w*16}')
    L.append('    .word $FFFF, 0, 0, 0');open(M+f'race{n}_swaps.s','w',newline='\n').write('\n'.join(L)+'\n')
    a=b['at'];rows=(len(a)+1)//2;out=bytearray()
    for r in range(rows):
        for col in range(8):
            v=0
            for by in(0,1):
                for bx in(0,1):
                    if r*2+by<len(a):v|=int(a[r*2+by,col*2+bx])<<(by*4+bx*2)
            out.append(v)
    open(M+f'race{n}_colours.bin','wb').write(out)
    k=COL[c];pal=[(BLK,WHT,WD),(BLK,WHT,WL),(BLK,WD,WL),P3[c]]
    info[n]=dict(done=int(b['done']),attr=rows,rows=len(b['nt']),pal=[[k[0]]+[k[v] for v in q] for q in pal],size=len(T)*16+len(b['nt'])*32+512+len(b['E'])*8+16)
R=[]
for i in range(101):
    c=build.OWNER(i);t=np.load(f'r/b{c}.npz')[f'rect{i}'];R.append(t.tobytes())
seen={};out=b'';src=[]
for t in R:
    if t not in seen:seen[t]=len(out);out+=t
    src.append(seen[t])
open(M+'moving_parts.bin','wb').write(out);info['parts']=src
json.dump(info,open('info.json','w'));print({k:v['size'] for k,v in info.items() if k!='parts'},'moving parts',len(out))
