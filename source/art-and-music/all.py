"""Races 2 to 6 of the original as full pictures: map, colours, tile sets per stretch, moving parts."""
import re,numpy as np
from PIL import Image
src=open('extract.py').read();exec(src[:src.index("n=L['practice_nt_rows_hi']")])
b0=prg[0:0x8000]
NAMES=['practice','beginner','intermediate','aerial','silly','ultimate']
TR={1:[(0x3A7,3),(0x41F,0)],2:[(0x307,1),(0x37F,2)],3:[(0x1A7,4)],4:[(0x2B8,5),(0x220,6)],5:[(0x21F,8)]}
def tiles(c4096):
    b=np.unpackbits(np.frombuffer(bytes(c4096),np.uint8).reshape(256,2,8,1),axis=3);return b[:,0]+2*b[:,1]
def run(a,n):
    o=[];y=0
    while len(o)<n:
        v=int(b0[a-0x8000+y]);y+=1
        if v in(0,255):
            k=int(b0[a-0x8000+y]) or 256;y+=1;o+=[v]*k
        else:o.append(v)
    return o[:n]
def group(g,mem,pal):
    base=int(b0[L['pattern_group_bases']-0x8000+g]);n=int(b0[L['pattern_group_steps']-0x8000+g])+1;m=bytearray(mem);slots={}
    for i in range(n-1,-1,-1):
        k=base+i;f=lambda t:int(b0[L['pattern_'+t]-0x8000+k]);d=f('dest_hi')*256+f('dest_lo');s=f('sizes')*4;r=run(f('sources_lo')+256*f('sources_hi'),s)
        if d>=0x3F00:pal=pal[:];pal[d-0x3F00:d-0x3F00+s]=r;continue
        if d<0x1000:
            m[d:d+s]=bytes(r)
            for t in range(d>>4,(d+s)>>4):slots[t]=n-1-i
    return m,pal,slots
def course(c):
    nm=NAMES[c];lo,hi,at_=L[nm+'_nt_rows_lo'],L[nm+'_nt_rows_hi'],L[nm+'_attr_rows'];n=hi-lo
    nt=np.array([row(at(lo+i)+256*at(hi+i)) for i in range(n)],np.uint8)[:,::-1];atr=np.zeros((n,32),np.uint8)
    for r in range(n):
        p=at_+2*(r>>2);q=at(p)+256*at(p+1)
        for x in range(32):atr[r,x]=(at(q+x//4)>>((4 if r&2 else 0)+(2 if x&2 else 0)))&3
    d=open(f'r/c{c}.bin','rb').read();mem=bytearray(d[:4096]);pal=list(d[0x3000:0x3020]);ph=[(mem,pal,{})]
    for T,g in TR[c]:ph.append(group(g,ph[-1][0],ph[-1][1]))
    return nt,atr,ph
def rect(i):
    f=lambda t:int(b0[L['rectangle_'+t]-0x8000+i]);r=f('world_row');s=f('size');h,w=s>>4,s&15;a=f('sources_lo')+256*f('sources_hi')
    return r,f('nt_lo')&31,b0[a-0x8000:a-0x8000+h*w].reshape(h,w).copy(),a
NESP=[(98,98,98),(0,46,152),(12,17,194),(59,0,194),(101,0,152),(125,0,78),(125,0,0),(101,25,0),(59,54,0),(12,79,0),(0,91,0),(0,89,0),(0,73,78),(0,0,0),(0,0,0),(0,0,0),(171,171,171),(0,100,244),(53,60,255),(118,27,255),(174,10,244),(207,12,143),(207,35,28),(174,71,0),(118,111,0),(53,145,0),(0,161,0),(0,158,28),(0,136,143),(0,0,0),(0,0,0),(0,0,0),(255,255,255),(74,181,255),(133,140,255),(200,106,255),(255,88,255),(255,91,226),(255,114,108),(255,152,16),(200,192,0),(133,226,0),(74,243,16),(43,240,108),(43,217,226),(78,78,78),(0,0,0),(0,0,0),(255,255,255),(184,225,255),(206,209,255),(233,195,255),(255,188,255),(255,189,244),(255,198,195),(255,213,154),(233,230,129),(206,244,129),(184,251,154),(168,250,195),(168,240,244),(184,184,184),(0,0,0),(0,0,0)]
NESP=np.array(NESP,np.uint8)
if __name__=='__main__':
    for c in range(1,6):
        nt,atr,ph=course(c);n=len(nt);D_=[]
        T=[tiles(p[0]) for p in ph]
        # which stretch does a row belong to? rows below the screen at the swap use the new set
        for k,(m,pal,sl) in enumerate(ph):
            img=T[k][nt].transpose(0,2,1,3).reshape(n*8,256);A=atr.repeat(8,0).repeat(8,1);P=NESP[np.array([[pal[0]]+pal[q*4+1:q*4+4] for q in range(4)])]
            Image.fromarray(P[A,img]).save(f'r/o{c}{k}.png');D_.append(img)
        print(NAMES[c],'rows',n,'used tiles',len(np.unique(nt)),'parity',len({(int(t),x&1) for r in nt for x,t in enumerate(r)}),'swap slots',[len(p[2]) for p in ph],'attr3 rows',np.unique(np.where(atr==3)[0])[:5],'pal',[bytes(p[1][:16]).hex(' ') for p in ph])
