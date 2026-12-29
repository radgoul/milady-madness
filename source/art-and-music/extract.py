import numpy as np,re,sys
from PIL import Image
D='./'
prg=np.frombuffer(open(D+'build/original/USA.nes','rb').read()[16:],np.uint8)
L={m[2]:int(m[1],16) for m in re.finditer(r'al 00(\w{4}) \.(\S+)',open(D+'work/mm/orig.lbl').read())}
b2=prg[0x10000:0x18000]; at=lambda a:int(b2[a-0x8000])
def row(a):
    out=[0]*32;x=31
    def put(t):
        nonlocal x
        if x>=0: out[x]=t&255
        x-=1
    while x>=0:
        t=at(a);a+=1
        if t!=0xFF: put(t);continue
        o=at(a);a+=1;n=(o&15);op=o>>4
        nib=n if n else 256
        if op==0:
            v=0x16
            for i in range(16 if n==0 else n): put(v);v^=1
        elif op==5:
            v=at(a);a+=1
            for i in range(n):put(v+i)
        elif op==6:
            v=at(a);a+=1
            for i in range(n):put(v)
        elif op==4:
            for i in range(n):put(0xA+i%3)
        elif op in OPS:
            v,e=OPS[op]
            for i in range(n):put(v);v^=e
        else: raise Exception(hex(o))
    return out
K={m[1]:m[2] for m in re.finditer(r'(ROW_\w+)\s*=\s*(\S+)',open(D+'mod/include/constants.inc').read()+''.join(open(p,errors='ignore').read() for p in __import__('glob').glob(D+'mod/include/*.inc')))}

num=lambda s:int(s[1:2],16) if s[0]=='$' else int(s)
OPS={}
for k,v in dict(ROW_OP_BLANK=(0,0),ROW_OP_FILL_20=(0x20,0),ROW_OP_FILL_97=(0x97,0),ROW_OP_FILL_D7=(0xD7,0),ROW_OP_ALT_AA=(0xAA,1),ROW_OP_ALT_F2=(0xF2,1),ROW_OP_ALT_49=(0x49,1),ROW_OP_ALT_DD=(0xDD,3),ROW_OP_ALT_BLANK_D7=(0,0xD7),ROW_OP_FILL_50=(0x50,0)).items(): OPS[num(K[k])]=v
n=L['practice_nt_rows_hi']-L['practice_nt_rows_lo'];print('rows',n)
nt=np.array([row(at(L['practice_nt_rows_lo']+i)+256*at(L['practice_nt_rows_hi']+i)) for i in range(n)],np.uint8)[:,::-1]
atr=np.zeros((n,32),np.uint8)
for r in range(n):
    p=L['practice_attr_rows']+2*(r>>2); q=at(p)+256*at(p+1)
    for c in range(32): atr[r,c]=(at(q+c//4)>>((4 if r&2 else 0)+(2 if c&2 else 0)))&3
ch=np.fromfile(D+'work/look/d1080.bin',np.uint8)[:0x1000].reshape(256,2,8,1)
bits=np.unpackbits(ch,axis=3);T=bits[:,0]+2*bits[:,1]
img=T[nt].transpose(0,2,1,3).reshape(n*8,256)
np.savez(D+'work/mm/course.npz',nt=nt,atr=atr,img=img,T=T)
P=[[(0,0,0),(100,100,100),(173,173,173),(110,0,0)],[(0,0,0),(100,100,100),(173,173,173),(190,190,0)],[(0,0,0),(100,100,100),(110,0,0),(190,190,0)],[(255,0,255)]*4]
P=np.array(P,np.uint8);A=atr.repeat(8,0).repeat(8,1)
Image.fromarray(P[A,img]).resize((768,n*24),0).save(D+'work/mm/orig.png')
print('tiles',len(np.unique(nt)),'with parity',len({(int(t),c&1) for r in nt for c,t in enumerate(r)}))
