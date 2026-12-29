"""Cheese holes for race 4: round holes pressed into the flat walls, always on the tile grid so few new tiles are needed."""
import numpy as np
BLK,WD,WL=1,3,4
def disc(h,w,ry,rx):
    y,x=np.mgrid[0:h,0:w];return ((y+.5-h/2)/ry)**2+((x+.5-w/2)/rx)**2<=1
def hole(h,w,ry,rx,light):
    """a round hole: dark inside with a shadow under its top edge"""
    d=disc(h,w,ry,rx);up=np.zeros_like(d);k=max(2,h//6);up[k:]=d[:-k];o=np.full((h,w),-1)
    if light:o[d]=WD;o[d&~up]=BLK
    else:o[d]=BLK;o[d&~up]=BLK;lo=np.zeros_like(d);lo[:-1]=d[1:];o[d&~lo&up]=WL
    return o
S=[(24,16,11.2,7.4),(16,16,7.3,7.3),(16,8,6.6,3.6),(8,8,3.3,3.3)]
def cheese(O,mask=None):
    H,W=O.shape;O=O.copy();used=np.zeros((H,W),bool);rng=np.random.default_rng(7);n=0
    for v in(WL,WD):
        for (h,w,ry,rx),gap,p in zip(S,(24,16,16,8),(.5,.45,.4,.22)):
            t=hole(h,w,ry,rx,v==WL);cells=[(y,x) for y in range(0,H-h+1,8) for x in range(0,W-w+1,8)];rng.shuffle(cells)
            for y,x in cells:
                a,b,c,d=max(0,y-3),min(H,y+h+3),max(0,x-3),min(W,x+w+3)
                if not (O[a:b,c:d]==v).all():continue
                if used[max(0,y-gap):y+h+gap,max(0,x-gap):x+w+gap].any() or rng.random()>p:continue
                r=O[y:y+h,x:x+w];r[t>=0]=t[t>=0];used[y:y+h,x:x+w]=True;n+=1
    return O,n
if __name__=='__main__':
    import paint2 as P
    O=np.load('r/p3.npz')['O'];Q,n=cheese(O);print(n,'holes')
    cnt=lambda A:len(np.unique(A.reshape(-1,8,32,8).transpose(0,2,1,3).reshape(-1,64),axis=0));print('tiles',cnt(O),cnt(Q))
    P.COL[3]=(0x3C,0x0F,0x30,0x28,0x38,0x16,0x26);P.show(3,Q,'r/cheese.png')
