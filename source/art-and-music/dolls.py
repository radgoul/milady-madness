"""Two Toybox dolls as background characters. Only official Milady traits show: Bandana + Mouse Tank + dark tuft hair, Trucker Im So + Gold Spray Puffer + orange hair."""
import json,numpy as np
from PIL import Image,ImageDraw
from paint2 import SKY,BLK,WHT,WD,WL,ACC,opened,closed,shift
A=np.array(Image.open('./art/official_traits_dolls.png').convert('RGB')).astype(int)
def make(box,W,ref,extra):
    x0,y0,x1,y1=box;S=A[y0:y1,x0:x1];bg=np.array((134,215,196));solid=np.abs(S-bg).sum(2)>40
    k=(x1-x0)/W;H=round((y1-y0)/k);cols=np.array([r[0] for r in ref]);roles=[r[1] for r in ref]
    lab=((S[:,:,None]-cols)**2).sum(3).argmin(2);out=np.full((H+2,W+2),-1)
    for y in range(H):
        for x in range(W):
            a,b,c,d=int(y*k),int((y+1)*k)+1,int(x*k),int((x+1)*k)+1
            if solid[a:b,c:d].mean()<.5:continue
            v=np.array(roles)[lab[a:b,c:d][solid[a:b,c:d]]];n=np.bincount(v,minlength=7).astype(float);n[BLK]*=1.15;out[y+1,x+1]=n.argmax()
    m=out>=0;e=~m&(shift(m,1,0)|shift(m,-1,0)|shift(m,0,1)|shift(m,0,-1));out[e]=BLK;extra(out);return out
def px(o,v,*P):
    for x,y in P:o[y,x]=v
def a_(o):
    t=o[33:,17:28];t[t==WL]=WHT;o[33:36,22:25]=WL
    f=o[18:30,14:35];f[f==ACC]=WL
    px(o,BLK,(22,28),(23,29),(24,28),(25,29),(26,28))                       # cat mouth
    px(o,BLK,(20,38),(24,38),(20,39),(21,40),(23,40),(24,39),(20,41),(24,41),(21,43),(22,43),(23,43),(22,41),(20,42),(24,42),(25,44),(26,43))   # the mouse on the tank
def b_(o):
    H,W=o.shape;yy,xx=np.mgrid[0:H,0:W];sk=(o==WD)|(o==WL)
    f=(yy>=14)&(yy<=33)&(o>=0)&(o!=BLK);o[f]=WD
    hair=f&((yy<=17+(xx%4==1)+(xx%6==2)*2)|((xx<=9)&(yy<=30)&(xx>=4))|((xx>=34)&(yy<=30)));hair&=~((yy>=20)&(yy<=26)&((xx<=5)|(xx>=37)));o[hair]=WL
    o[(yy>=20)&(yy<=31)&((xx==10)|(xx==33))&f]=BLK
    for cx in(16,28):                                                        # round-ish eight-sided glasses
        d=np.maximum(np.maximum(abs(xx-cx),abs(yy-25)),(abs(xx-cx)+abs(yy-25))*.72);o[(d<=5.1)]=BLK;o[d<=3.9]=WHT;o[24:28,cx:cx+3]=BLK;o[24,cx]=WHT
    o[24,21:24]=BLK;o[33,21]=o[33,25]=BLK;o[34-1,22:25]=BLK;o[32,20]=o[32,26]=BLK
    b=(yy>=36)&(o==WD);o[b&(((yy+(abs(xx-22)//5))%5)<2)&(xx>7)&(xx<37)]=WL;o[(yy>=36)&(yy<=54)&(xx==22)&(o>=0)]=BLK
    for y,w in((35,6),(36,7),(37,7),(38,6)):o[y,22-w:23+w]=WD;o[y,22-w]=o[y,22+w]=BLK
    o[39,17:28]=BLK;o[35:39,22]=BLK;o[36,17:21]=o[36,24:28]=WL
    px(o,WHT,(23,41),(23,42))
skin=(246,208,188)
D1=make((623,118,806,345),40,[((58,150,220),ACC),((190,225,250),WL),((45,60,88),BLK),((28,40,66),BLK),(skin,WL),((240,170,160),WL),((60,160,70),BLK),((30,30,45),BLK),((250,250,250),WHT),((235,215,230),WHT),((250,120,180),WHT),((200,150,140),WL)],a_)
D2=make((1584,744,1770,1000),40,[((245,240,240),WHT),((70,105,180),BLK),((90,140,215),BLK),((240,130,50),WL),((225,150,70),WL),((250,170,90),WL),((92,50,38),WD),((70,40,32),WD),((110,60,50),WD),((95,95,160),WHT),((160,155,155),BLK),((190,140,45),WD),((215,165,70),WD),((140,100,30),WD),((40,40,55),BLK),((225,190,60),WHT)],b_)
np.savez('dolls.npz',a=D1,b=D2)
if __name__=='__main__':
    from paint2 import NESP
    C=(0x3C,0x0F,0x30,0x28,0x38,0x16,0x26);o=Image.new('RGB',(1000,620),tuple(int(v) for v in NESP[0x3C]))
    for i,d in enumerate((D1,D2)):
        im=NESP[np.array(C)[np.where(d<0,0,d)]];m=Image.fromarray(im);o.paste(m.resize((m.width*9,m.height*9),0),(20+i*480,10));print(d.shape)
    o.save('v.png')
