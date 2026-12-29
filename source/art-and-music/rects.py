"""Repaints every moving floor part: pastes each frame into the original course picture and paints that piece."""
import sys,re,numpy as np
from paint2 import *
MODR='./marbles/src/bank3/wave_patches.s'
def patches():
    s=open(MODR,encoding='utf-8').read();src=re.findall(r'wave_patch_(\d\d)',s[s.index('wave_patch_sources:'):s.index('.assert (* - wave_patch_sources)')]);P={}
    for m in re.finditer(r'\nwave_patch_(\d\d):\n(.*?)(?=patch_end)',s,re.S):
        P[m[1]]=[(int(a[1:],16),[int(x.strip()[1:],16) for x in b.split(',')]) for a,b in re.findall(r'patch_run (\$\w+), (.*)',m[2])]
    P.setdefault('00',[]);return [P[k] for k in src]
OWNER=lambda i:1 if i<6 else 2 if i<52 else 3 if i<55 else 5
def job(i,cache):
    c=OWNER(i)
    if c not in cache:cache[c]=composite(c)
    nt,atr,ph,p,img=cache[c];r,x,t,_=rect(i);h,w=t.shape
    if c==2:
        for off,bs in patches()[i-6]:
            for k,b in enumerate(bs):
                o=off+k;a,b2=divmod(o,w+2)
                if b2>=2 and a<h:t[a,b2-2]=b
    R=len(nt);a=max(0,r-7);b=min(R,r+h+7);n2=nt.copy();n2[r:r+h,x:x+w]=t[:R-r]
    q=p.copy();q[r:r+h]=2 if c==2 else q[r];T=np.array([tiles(z[0]) for z in ph]);im=np.concatenate([T[q[y]][n2[y]].transpose(1,0,2).reshape(8,256) for y in range(a,b)])
    C=nescol(c,n2[a:b],atr[a:b],ph,q[a:b],im);x0=max(0,x-6)*8;x1=min(32,x+w+6)*8
    O=paint(c,C[:,x0:x1],a*8,x0,False)
    base=np.load(f'r/p{c}.npz')['O'][a*8:b*8,x0:x1]
    f=O[(r-a)*8:(r-a+h)*8,x*8-x0:(x+w)*8-x0].copy();bs=base[(r-a)*8:(r-a+h)*8,x*8-x0:(x+w)*8-x0]
    same=(nt[r:r+h,x:x+w]==t).repeat(8,0).repeat(8,1);f[same]=bs[same];return f.astype(np.uint8)
if __name__=='__main__':
    k,n=int(sys.argv[1]),int(sys.argv[2]);cache={};out={}
    for i in range(k,101,n):out[str(i)]=job(i,cache)
    np.savez(f'r/rect{k}.npz',**out);print('part',k,len(out))
