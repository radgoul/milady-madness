"""Repaints races 2 to 6. Every pixel gets a meaning (sky, floor square, wall side, extra), then a new colour."""
import sys,numpy as np
from comp import *
SKY,BLK,WHT,WD,WL,ACC,AC2=range(7)
F,FLT,L_,D_,A_,B_,K_=1,2,3,4,5,6,0   # floor, light floor, wall light, wall dark, extra, extra 2, black
# original colour -> meaning, per race
MEAN={1:{0x00:F,0x10:FLT,0x21:L_,0x01:D_,0x25:A_,0x1C:F,0x2C:FLT},
      2:{0x17:F,0x27:FLT,0x00:L_,0x25:A_,0x19:B_,0x2A:A_},
      3:{0x00:F,0x16:L_,0x06:D_,0x26:FLT,0x28:L_,0x18:D_},
      4:{0x00:F,0x28:L_,0x18:D_,0x04:A_,0x16:A_,0x25:A_,0x27:A_},
      5:{0x00:F,0x16:L_,0x06:D_,0x28:FLT,0x26:FLT,0x21:A_}}
COL={1:(0x35,0x0F,0x30,0x13,0x23,0x25,0x15),2:(0x31,0x0F,0x30,0x09,0x19,0x25,0x14),3:(0x37,0x0F,0x30,0x17,0x27,0x16,0x26),
     4:(0x0C,0x0F,0x30,0x1C,0x2C,0x25,0x25),5:(0x0F,0x03,0x30,0x15,0x25,0x2C,0x2C)}
P3={1:(BLK,ACC,AC2),2:(BLK,ACC,AC2),3:(BLK,ACC,WL),4:(WD,ACC,WL),5:(BLK,WHT,ACC)}
def shift(m,dy,dx):
    o=np.zeros_like(m);H,W=m.shape;o[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=m[max(0,-dy):H+min(0,-dy),max(0,-dx):W+min(0,-dx)];return o
def nb(m):return [shift(m,1,0),shift(m,-1,0),shift(m,0,1),shift(m,0,-1)]
def opened(m,h,w):
    e=m.copy()
    for dy in range(h):
        for dx in range(w):e&=shift(m,-dy,-dx)
    o=np.zeros_like(m)
    for dy in range(h):
        for dx in range(w):o|=shift(e,dy,dx)
    return o
def closed(m,h,w):
    p=np.pad(m,16);return ~opened(~p,h,w)[16:-16,16:-16] if 0 else (~opened(~p,h,w))[16:-16,16:-16]
def comps(mask,key):
    H,W=mask.shape;seen=(~mask).tolist();K=key.tolist()
    for y in range(H):
        sy=seen[y]
        for x in range(W):
            if sy[x]:continue
            k=K[y][x];q=[(y,x)];sy[x]=True;i=0
            while i<len(q):
                a,b=q[i];i+=1
                for c,d in((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                    if 0<=c<H and 0<=d<W and not seen[c][d] and K[c][d]==k:seen[c][d]=True;q.append((c,d))
            yield k,np.array(q)
def grid(H,W,y0,x0):
    yy,xx=np.mgrid[y0:y0+H,x0:x0+W]
    def white(ph):
        dx=(xx+.5+8)%16-8;dy=(yy+.5-4*ph+4)%8-4;return abs(dx)/8+abs(dy)/4<1
    def cell(ph):  # number of the diamond a pixel lies in
        w=white(ph);u=np.floor((xx+.5+8)/16)*2;v=np.floor((yy+.5-4*ph+4)/8)*2
        u2=np.floor((xx+.5)/16)*2+1;v2=np.floor((yy+.5-4*ph)/8)*2+1
        return np.where(w,u*4096+v,u2*4096+v2).astype(int)
    return white,cell,xx,yy
def yy0(H,W,a):return np.arange(a,a+H)[:,None].repeat(W,1)
def xx0(H,W,a):return np.arange(a,a+W)[None].repeat(H,0)
def paint(c,C,y0=0,x0=0,top=True):
    """C: original colours (NES numbers, 0x0F black). Returns the new roles."""
    H,W=C.shape;M=np.zeros((H,W),int)
    for a,b in MEAN[c].items():M[C==a]=b
    white,cell,xx,yy=grid(H,W,y0,x0);O=np.full((H,W),-1)
    # special floors: patterned squares become ordinary flat ground
    SP=np.zeros((H,W),bool);ICE=np.zeros((H,W),bool)
    if c==5:
        ICE=closed(C==0x21,5,5)&~opened(M==L_,4,4)
        SP=closed(C==0x28,3,3)|(closed(C==0x26,7,13)&(C!=0x06))
        g=C==0;gc=opened(g,3,5);gt=g&~closed(gc,3,5)
        SP&=~closed(gc,3,7)
        scan=closed(gt,6,7)&~closed(gc,3,5);scan=opened(scan,5,9);SP|=scan
    SP|=ICE
    # shading made of dots -> plain
    cnt=lambda m:sum(a.astype(int) for a in nb(m))
    Z=np.zeros((H,W),bool)
    def undot(a,b,need=3):   # a-dots inside b become b
        m=(M==a)&(cnt(M==b)>=need);M[m]=b;return m
    if c==2:undot(L_,F);undot(F,FLT)
    if c in(3,5):Z=undot(D_,F)
    if c==3:Z=closed(Z,7,9)
    undot(D_,L_)
    if c==4:
        f=M==F;YY=yy0(H,W,y0);XX=xx0(H,W,x0);M[f&~opened(f,2,1)&(YY>820)&(YY<905)&((XX<85)|(XX>200))]=0
    blk=M==0
    for m in(L_,D_):
        n=sum(a.astype(int) for a in nb(M==m));dg=shift(blk,1,1).astype(int)+shift(blk,1,-1)+shift(blk,-1,1)+shift(blk,-1,-1)
        M[blk&(n>=3)&(dg>=3)]=m
    li=M==L_;da=M==D_;n=sum(a.astype(int) for a in nb(li));M[da&(n>=4)]=L_
    if c in(1,3,4,5):
        fl=M==F;n=sum(a.astype(int) for a in nb(fl));dg=shift(blk,1,1).astype(int)+shift(blk,1,-1)+shift(blk,-1,1)+shift(blk,-1,-1);M[(M==0)&(n==4)&(dg>=3)]=F
    if c==5:
        for it in range(2):
            t=closed(SP,1,1)
            for i in range(2):t=t|np.any(nb(t),0)
            for k,P in comps(((M==L_)|(M==D_)|(M==FLT))&~SP,np.zeros((H,W),int)):
                if len(P)<=40 and np.ptp(P[:,0])<=6 and t[P[:,0],P[:,1]].mean()>.5:SP[P[:,0],P[:,1]]=True
            SP=closed(SP,3,3)
    M[SP]=0
    # big black areas: sky at the top, pits and dark sides elsewhere
    core=opened((M==0)&~SP,3,3)
    if c==2:
        thin=(M==L_)&~opened(M==L_,2,3);core2=opened((M==0)|thin,3,3)
    for k,P in comps(core,np.zeros((H,W),int)):
        ys,xs=P[:,0],P[:,1]
        if top and ys.min()==0 and c!=4:O[ys,xs]=SKY
        elif c==5 and len(P)>400:O[ys,xs]=SKY
        elif c==2:O[ys,xs]=WD
        elif c==4:O[ys,xs]=BLK
        else:O[ys,xs]=WD if len(P)>140 else BLK
    if c==2:
        sk=O==SKY;near=sk.copy()
        for i in range(3):near|=np.any(nb(near),0)
        O[core2&(O<0)&~near]=WD;M[thin&near]=0
    if c==5:
        for k,P in comps(M>0,np.zeros((H,W),int)):
            if len(P)<=6:
                a,b=P[0]
                if O[max(0,a-3):a+4,max(0,b-3):b+4].max()==SKY and (O[max(0,a-3):a+4,max(0,b-3):b+4]==SKY).mean()>.5:O[P[:,0],P[:,1]]=WHT;M[P[:,0],P[:,1]]=0
    # walls, and floor squares painted in wall colours
    isw=(M==L_)|(M==D_);FM=(M==F)|(M==FLT)
    for k,P in comps(isw&(O<0),M):
        ys,xs=P[:,0],P[:,1];h=np.ptp(ys)+1;w=np.ptp(xs)+1
        if c==3 and w>=8 and 5<=h<=13 and w<=18 and len(P)>=24 and 20<w*h and (ys.min()+y0<190 or 1):FM[ys,xs]=True;M[ys,xs]=F if k==D_ else FLT
        else:O[ys,xs]=WL if k==L_ else WD
    O[(M==A_)&(O<0)]=ACC;O[(M==B_)&(O<0)]=AC2
    # floor squares
    C0,C1=cell(0),cell(1);FL=np.full((H,W),-1);small=[];vote=np.zeros(2)
    for k,P in comps(FM&(O<0),M):
        ys,xs=P[:,0],P[:,1];h=np.ptp(ys)+1;w=np.ptp(xs)+1
        if w<=8 and h>=14 and k==F and c!=2:O[ys,xs]=WD;continue
        if len(P)<3:continue
        s=[]
        for cc in(C0,C1):
            v,n=np.unique(cc[ys,xs],return_counts=True);s.append(n.max()/len(P))
        ok=[w<=14 and h<=7 and q>=.93 for q in s]
        if k==F and len(P)>=20 and ok[0]!=ok[1]:FL[ys,xs]=int(ok[1]);continue
        small.append((k,P,ok,w,h))
    for k,P,ok,w,h in small:
        ys,xs=P[:,0],P[:,1];a,b,d,e=max(0,ys.min()-4),ys.max()+5,max(0,xs.min()-6),xs.max()+7
        f=FL[a:b,d:e];n=[(f==0).sum(),(f==1).sum()]
        if k==F and (ok[0] or ok[1]) and max(n)>0 and ok[int(n[1]>n[0])]:FL[ys,xs]=int(n[1]>n[0]);continue
        if len(P)<9:continue
        X0,X1=xs.min()+x0,xs.max()+1+x0;mid=(X0+X1)/2
        if X0==0:mid=0 if w<=7 else X1-w/2
        if X1==256:mid=256 if w<=7 else mid
        if c==4 and w<=7 and h<=4 and 735<=ys.min()+y0<=880:O[ys,xs]=WHT if round(mid/4)%2==0 else BLK;continue
        O[ys,xs]=(WL if k==FLT else WL if c==5 else WL if h>7 and k==F else WD if 0 else WL) if round(mid/8)%2==0 else BLK
        cy=ys.mean()+y0;cx=xs.mean()+x0   # race 2: pipes and the drain keep the wall colour
        pipe=c==1 and ((600<cy<722 and cx>184) or (905<cy<1000 and cx>88) or (1015<cy<1068 and cx>196))
        if (k==F or c in(1,3)) and not pipe and round(mid/8)%2==0:O[ys,xs]=WHT   # slopes: white and black like the flat floor
    # patterned floors: which of the two height steps fits their edge lines best
    for k,P in comps(SP,np.zeros((H,W),int)):
        ys,xs=P[:,0],P[:,1];dark=np.isin(C[ys,xs],(0x0F,0x06) if (C[ys,xs]==0x28).any() else (0x0F,));best=[]
        for ph in(0,1):
            dx=(xs+x0+.5+8)%16-8;dy=(ys+y0+.5-4*ph+4)%8-4;e=abs(abs(dx)/8+abs(dy)/4-1);best.append(e[dark].mean() if dark.any() else 0)
        FL[ys,xs]=int(best[1]<best[0])
    # lines beside a wall belong to the wall, other lines to the brightest square beside them
    wall=(O==WL)|(O==WD)
    wl0=wall&isw
    for a in(1,-1):
        for v in(WL,WD):
            m=shift((O==v)&wl0,0,a)&(M==0)&(O<0)&(FL<0);O[m]=v
    ln=(O<0)&(FL<0);side=np.zeros((H,W),bool)
    for it in range(2):
        N=FL.copy()
        for a in((1,0),(-1,0),(0,1),(0,-1)):
            s=shift(FL+1,*a)-1;m=(FL<0)&ln&(s>=0);N[m]=s[m]
        FL=N
    rank=np.array([0,1,6,3,5,4,3,-1])
    for it in range(6):
        b=np.full((H,W),7);
        for a in((1,0),(-1,0),(0,1),(0,-1)):
            s=shift(np.where(O<0,7,O)-7,*a)+7;s=np.where(s==7,7,s);b=np.where(rank[s]>rank[b],s,b)
        m=(O<0)&(FL<0)&(b!=7);
        if not m.any():break
        O[m]=b[m]
    for ph in(0,1):
        m=FL==ph;w=white(ph);O[m]=np.where(w,WHT,BLK)[m]
        i=m&ICE;O[i]=np.where(w,WHT,ACC)[i]
    O[O<0]=BLK
    if c==3:O[Z&(O==WHT)]=ACC
    # crumbs take the colour around them
    for lim in(5,11):
        for k,P in list(comps(np.ones((H,W),bool),O)):
            if len(P)>lim or k==ACC:continue
            ys,xs=P[:,0],P[:,1]
            if ys.min()==0 or xs.min()==0 or ys.max()==H-1 or xs.max()==W-1:continue
            q=np.concatenate([O[ys+a,xs+b] for a,b in((1,0),(-1,0),(0,1),(0,-1))]);q=q[q!=k]
            if not len(q):continue
            v,n=np.unique(q,return_counts=True);v=v[n.argmax()]
            if v==SKY and c==5:
                if lim==5:O[ys,xs]=SKY;O[(ys[0]+y0)//8*8-y0+3 if (ys[0]+y0)//8*8-y0+3<H else ys[0],xs[0]//8*8+(2 if xs[0]&8 else 5)]=WHT
                continue
            if k in(BLK,WHT) and v in(BLK,WHT) and lim>5:continue
            O[ys,xs]=v
    if c==1 and top:   # two squares the outline hides: copy the black one above
        for y,x in((101,176),(142,96)):
            q=O[y:y+14,x:x+16]==BLK;t=O[y+12:y+26,x:x+16];t[q&(t==WHT)]=BLK
    return O
def nescol(c,nt,atr,ph,p,img):
    out=np.zeros(img.shape,int)
    for r in range(len(nt)):
        pal=ph[p[r]][1];P=np.array([[0x0F]+pal[q*4+1:q*4+4] for q in range(4)]);
        if c==2 and p[r]>0:P[3]=[0x0F,0x19,0x27,0x00]
        if c==1 and p[r]==2:P[3]=[0x0F,0x1C,0x2C,0x21]
        out[r*8:r*8+8]=P[atr[r].repeat(8)[None].repeat(8,0),img[r*8:r*8+8]]
    return out
def show(c,O,name):
    H=len(O);m=Image.fromarray(NESP[np.array(COL[c])[O]]);k=(H+479)//480;o=Image.new('RGB',(k*262,480),'red')
    for i in range(k):o.paste(m.crop((0,i*480,256,min(H,i*480+480))),(i*262,0))
    o.resize((o.width*2,960),0).save(name)
if __name__=='__main__':
    c=int(sys.argv[1]);nt,atr,ph,p,img=composite(c);C=nescol(c,nt,atr,ph,p,img);O=paint(c,C);np.savez(f'r/p{c}.npz',O=O,C=C);show(c,O,f'r/p{c}.png')
    t=O.reshape(len(nt),8,32,8).transpose(0,2,1,3).reshape(-1,64);r=np.arange(len(nt)).repeat(32)
    print(c,'different tiles',len(np.unique(t,axis=0)),[len(np.unique(t[p[r]==k],axis=0)) for k in range(p.max()+1)])
