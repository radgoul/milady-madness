"""Writes the mod's data files from the painted course and the smiley."""
import numpy as np,re
D='./';M=D+'mod/src/mm/'
import os;os.makedirs(M,exist_ok=True)
c=np.load('cut.npz');I=c['I'];attr=c['attr'];R=I.shape[0]//8
t=I.reshape(R,8,32,8).transpose(0,2,1,3).reshape(-1,8,8)
ids={bytes(64):0,bytes([1]*64):1};tiles=[np.zeros((8,8),int),np.ones((8,8),int)];nt=[]
for x in t:
    k=x.astype(np.uint8).tobytes()
    if k not in ids:ids[k]=len(tiles);tiles.append(x)
    nt.append(ids[k])
nt=np.array(nt,np.uint8).reshape(R,32);print(len(tiles),'tiles');assert len(tiles)<=256
enc=lambda x:np.packbits((x&1).astype(np.uint8),axis=1).tobytes()+np.packbits((x>>1&1).astype(np.uint8),axis=1).tobytes()
b=b''.join(enc(x) for x in tiles);open(M+'race1_tiles.bin','wb').write(b.ljust(4096,b'\0'))
open(M+'race1_map.bin','wb').write(nt[:,::-1].tobytes())
out=bytearray()
for r in range(20):
    for col in range(8):
        v=0
        for by in(0,1):
            for bx in(0,1):v|=int(attr[r*2+by,col*2+bx])<<(by*4+bx*2)
        out.append(v)
open(M+'race1_colours.bin','wb').write(out)
