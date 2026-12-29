"""The two guests on the title screen, 24 x 40 dots: head 3x3 tiles, blink 3 tiles, bodies (step, step, pose) 3x2 tiles.
1 black, 2 light, 3 the colour. Writes mod/src/mm/walkers.bin (60 tiles)."""
import numpy as np
from enemies import raw
K,W,C=1,2,3
def new(h):return np.zeros((h,24),np.uint8)
def ell(o,cy,cx,ry,rx,v,rows=None):
    y,x=np.mgrid[:o.shape[0],:24];m=((y-cy)/ry)**2+((x-cx)/rx)**2<=1
    if rows:m&=(y>=rows[0])&(y<rows[1])
    o[m]=v
def edge(o):
    a=np.pad(o>0,1);n=(o==0)&(a[:-2,1:-1]|a[2:,1:-1]|a[1:-1,:-2]|a[1:-1,2:]);o[n]=K;return o
def put(o,y,x,rows,v=None):
    for j,r in enumerate(rows):
        for i,c in enumerate(r):
            if c!='.':o[y+j,x+i]=int(c)
def eyes(o,y,shut,look=0):
    for x in(5,13):
        if shut:put(o,y+2,x,['1....1','.1111.'])
        else:put(o,y,x,['.1111.','113111','113111','.1111.'] if False else ['111111','.1211.','.1131.','.1111.'])
def fang(shut=0):
    o=new(24);ell(o,12,11.5,10.5,10,C)                         # hair
    o[14:23,2:6]=C;o[14:23,18:22]=C
    ell(o,14,11.5,8,7.6,W)                                     # face
    o[11,4:20]=C;o[12,4:7]=C;o[12,17:20]=C;o[12,10:12]=C        # fringe
    ell(o,9.5,11.5,8.6,10,K,(0,10));o[10,1:23]=K                # cap and brim
    put(o,3,6,['222.22..222','2...2.2..2.','22..22...2.','2...2.2..2.','2...22..222'])
    for x in(1.8,21.2):ell(o,12.5,x,3.6,3.1,K);ell(o,12.5,x,2.6,2.2,C);o[11,int(x)]=W   # pompoms
    eyes(o,13,shut);o[19,11:13]=K;o[17,6]=C;o[17,17]=C;o[21,9:15]=np.where(o[21,9:15]>0,W,0)
    return edge(o)
def onno(shut=0):
    o=new(24);ell(o,12,11.5,10,9.6,K);
    for x,y in((4,2),(8,1),(13,1),(18,2),(20,5),(3,5)):o[y:y+3,x:x+2]=K    # messy hair
    ell(o,14.5,11.5,7.8,7.4,W)
    for x,h in((5,13),(8,12),(11,14),(14,12),(17,13)):o[8:h,x-1:x+2]=K
    ell(o,11,11.5,10.8,11.2,C,(0,5));ell(o,11.6,11.5,9.4,9.6,K,(0,5));
    o[5:9,1]=C;o[5:9,22]=C;ell(o,12.5,1.8,4,1.9,C);ell(o,12.5,21.2,4,1.9,C)  # headphones
    o[7:10,8:15]=K;eyes(o,14,shut);o[20,10:14]=K;o[19,9]=K;o[19,14]=K
    return edge(o)
def body(who,f):
    o=new(16);t=W if who else W
    o[0:8,7:17]=t
    if who==0:
        put(o,0,9,['3.33.3','33..33','.3..3.']);o[7:10,6:18]=K                # bow, skirt
    else:
        o[2,7:17]=C;o[5,7:17]=C;o[8:11,7:17]=K
    legs={0:((8,9,0),(13,9,2)),1:((9,9,2),(14,9,0)),2:((8,9,0),(13,9,0))}[f]
    for x,y,up in legs:
        for j in range(y,14-up):o[j,x:x+3]=(C if who==0 and j%2 else W) if who==0 else K
        o[14-up:16-up,x-1:x+4]=K
        if who:o[14-up,x:x+2]=W
    a={0:((4,1),(17,3)),1:((4,3),(17,1))}
    if f<2:
        for x,y in a[f]:o[1:y+5,x:x+3]=t;o[y+4:y+6,x:x+3]=t
    elif who==0:                                                             # peace sign, hand on the hip
        o[1:3,17:20]=t;o[0:3,19:22]=t;o[0,19]=t;o[1:3,4:7]=t;o[3:5,3:5]=t;o[5:7,4:7]=t
    else:                                                                    # holds up a smiley marble
        o[1:4,4:7]=t;o[4:6,4:6]=t;o[2:4,17:20]=t
        ell(o,3.5,20,3.4,3.2,C)
    o=edge(o)
    if f==2 and who:o[2:4,19]=K;o[2:4,21]=K;o[5,19:22]=K
    return o
def cut(p):return [p[y:y+8,x:x+8] for y in range(0,p.shape[0],8) for x in range(0,24,8)]
HEAD=(fang,onno);T=[]
for w in(0,1):
    T+=cut(HEAD[w](0))+cut(HEAD[w](1)[8:16])                                  # 0-8 head, 9-11 blink
    b=HEAD[w](1)[16:24]
    for f in(0,1,2):T+=cut(body(w,f))
T=np.array(T);print(T.shape)
open('./mod/src/mm/walkers.bin','wb').write(raw(T))
if __name__=='__main__':
    from PIL import Image
    from paint2 import NESP
    P=[((0x0F,0x36,0x25),(0x0F,0x30,0x25)),((0x0F,0x36,0x2A),(0x0F,0x30,0x28))];im=np.full((44,26*8,3),(120,190,210),np.uint8)
    for w in(0,1):
        for f in range(4):
            x=26*(4*w+f)+1
            for g,p,y in((HEAD[w](f==3),P[w][0],2),(body(w,min(f,2)),P[w][1],25)):
                m=g>0;im[y:y+g.shape[0],x:x+24][m]=NESP[np.array((0x0F,)+p)][g][m]
    i=Image.fromarray(im);i.resize((i.width*7,i.height*7),0).save('v.png')
