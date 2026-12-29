import numpy as np
from collections import deque
from PIL import Image
z=np.load('course.npz');img=z['img'].copy();at0=z['atr'].copy();at0[at0==3]=0
atr=at0.repeat(8,0).repeat(8,1);H,W=img.shape
SKY,BLK,WHT,DRK,LIT=0,1,2,3,4
def er(m,h,w):
    o=np.ones_like(m)
    for dy in range(h):
        for dx in range(w):
            s=np.zeros_like(m);s[:H-dy,:W-dx]=m[dy:,dx:];o&=s
    return o
def di(m,h,w):
    o=np.zeros_like(m)
    for dy in range(h):
        for dx in range(w):o[dy:,dx:]|=m[:H-dy,:W-dx]
    return o
def comps(mask,key):
    seen=~mask
    for y in range(H):
        for x in range(W):
            if seen[y,x]:continue
            k=key[y,x];q=deque([(y,x)]);seen[y,x]=1;P=[]
            while q:
                a,b=q.popleft();P.append((a,b))
                for c,d in((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                    if 0<=c<H and 0<=d<W and not seen[c,d] and key[c,d]==k:seen[c,d]=1;q.append((c,d))
            yield int(k),np.array(P)
O=np.full((H,W),-1)
# walls: yellow = light side, red = dark side. palette 2 has red at 2, yellow at 3
yel=((atr==1)&(img==3))|((atr==2)&(img==3)); red=((atr==0)&(img==3))|((atr==2)&(img==2))
l=np.zeros_like(yel);l[:,1:]|=yel[:,:-1];r=np.zeros_like(yel);r[:,:-1]|=yel[:,1:];u=np.zeros_like(yel);u[1:]|=yel[:-1];d=np.zeros_like(yel);d[:-1]|=yel[1:]
dith=(img==1)&((l.astype(int)+r+u+d)>=2)
flw=(img==1)|((img==2)&(atr!=2))
O[yel|dith]=LIT;O[red]=DRK
core=di(er(img==0,3,3),3,3)
flat=0
for k,P in comps(core,img):
    ys,xs=P[:,0],P[:,1]
    if ys.min()==0: O[ys,xs]=SKY;continue
    mid=(xs.min()+xs.max()+1)/2
    O[ys,xs]=DRK if round(mid/8)%2==0 else BLK
FL=np.full((H,W),-1)  # flat ground: 0/1 = which height step it sits on
fm=flw&(O<0)
for k,P in comps(fm,img):
    ys,xs=P[:,0],P[:,1]
    if len(P)<9:continue
    w=np.ptp(xs)+1;h=np.ptp(ys)+1;mid=(xs.min()+xs.max()+1)/2
    if xs.min()==0:mid=xs.max()+1-(8 if w<=7 else w/2)-0;mid=0 if w<=7 else mid
    if xs.max()==W-1:mid=256 if w<=7 else mid
    white=round(mid/8)%2==0
    isflat=(w,h) in((12,6),(6,6),(12,3)) and len(P)>=24 and (k==1 or ys.min()<260)
    if isflat:
        X0,X1,Y0,Y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
        cx=mid if w==12 else 8*round((X0-.5 if (xs==X0).sum()>(xs==X1-1).sum() else X1+.5)/8)
        cy=(Y0+Y1)//2 if h==6 else (Y0 if Y0%4==0 else Y1)
        FL[ys,xs]=((cy+(4 if round(cx/8)%2 else 0))//4)%2
    O[ys,xs]=((WHT if ys.min()>=190 else LIT) if isflat else LIT if k==2 else DRK) if white else BLK
# lines beside a wall belong to the wall
wl0=yel|dith|red
for y,x in np.argwhere((img==0)&(O<0)):
    if x>0 and wl0[y,x-1]:O[y,x]=O[y,x-1]
    elif x<W-1 and wl0[y,x+1]:O[y,x]=O[y,x+1]
# lines take the colour of the brightest neighbouring square
rank={WHT:5,LIT:4,DRK:3,BLK:1,SKY:0}
for it in range(5):
    N=O.copy();todo=np.argwhere(O<0)
    for y,x in todo:
        b=-1
        for c,e in((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
            if 0<=c<H and 0<=e<W and O[c,e]>=0 and rank[O[c,e]]>(rank[b] if b>=0 else -1):b=O[c,e]
        N[y,x]=b
    O=N
O[O<0]=BLK
# flat ground: exact diamonds
wl=yel|dith|red;side=np.zeros_like(wl);side[:,1:]|=wl[:,:-1];side[:,:-1]|=wl[:,1:]
for it in range(2):
    N=FL.copy()
    for y,x in np.argwhere((FL<0)&(img==0)&(O!=SKY)&~side):
        for c,e in((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
            if 0<=c<H and 0<=e<W and FL[c,e]>=0:N[y,x]=FL[c,e]
    FL=N
yy,xx=np.mgrid[0:H,0:W]
def white(ph):
    dx=(xx+.5+8)%16-8;dy=(yy+.5-4*ph+4)%8-4
    return abs(dx)/8+abs(dy)/4<1
def near(y0,y1,x0,x1):
    f=FL[max(0,y0):y1,max(0,x0):x1];return int((f==1).sum()>(f==0).sum())
X=xx+.5;Yy=yy+.5
T1=(X>8)&(X<63)&(Yy>496-(63-X)/2)&(Yy<496+(63-X)/2)&(yy>476)&(yy<514)
T2=(X>192)&(X<250)&(Yy>450-(X-184)/2)&(Yy<453+(X-184)/2)&(yy<467)&(yy>428)
T3=(X>215)&(Yy>547.5-(X-184)/2)&(Yy<np.where(X<223,563.5-(X-184)/2,544+(X-223)/2))&(yy>518)&(yy<556)
for T in(T1,T2,T3):
    ys,xs=np.where(T);FL[T]=near(ys.min()-6,ys.max()+6,xs.min()-14,xs.max()+14)
for ph in(0,1):
    m=FL==ph;O[m]=np.where(white(ph),np.where(yy<190,LIT,WHT),BLK)[m]
# the two spikes become plain pyramids
prof=[(148,0),(158,3),(167,7),(174,12),(177,16),(180,16),(188,0)]
for cx in(104,152):
    for y in range(148,188):
        wd=np.interp(y+.5,*zip(*prof))
        a=int(round(cx-wd));b=int(round(cx+wd));O[y,a:cx]=LIT;O[y,cx:b]=BLK if 0 else DRK
        if y<180:
            if b<W:O[y,b]=BLK
            O[y,a-1]=BLK
O[640:]=np.where(O[632:640].repeat(1,0)==WHT,BLK,O[632:640])
np.save('painted.npy',O)
RGB=np.array([(181,235,242),(0,0,0),(255,255,255),(101,101,101),(174,174,174)],np.uint8)
im=Image.fromarray(RGB[O]).resize((W*3,H*3),0);im.save('painted.png')
o=Image.new('RGB',(1560,980));o.paste(im.crop((0,0,768,972)),(0,0));o.paste(im.crop((0,972,768,1944)),(790,0));o.save('v.png')

# --- cut into tiles: pick the best of three palettes for each 16x16 block
PAL=[(BLK,WHT,DRK),(BLK,WHT,LIT),(BLK,DRK,LIT)]
sub={WHT:[LIT,DRK],LIT:[WHT,DRK],DRK:[LIT,BLK],BLK:[DRK]}
cost={(WHT,LIT):1,(LIT,WHT):1,(DRK,LIT):1.2,(LIT,DRK):1.2,(DRK,BLK):1.5,(BLK,DRK):9,(WHT,DRK):3}
R=H//8;attr=np.zeros(((R+3)//4*4//2,16),int);I=np.zeros((H,W),int);bad=0
for by in range((R+1)//2):
    for bx in range(16):
        B=O[by*16:by*16+16,bx*16:bx*16+16];best=None
        for p,P in enumerate(PAL):
            c=0;o=np.zeros(B.shape,int)
            for v in np.unique(B):
                if v==SKY:continue
                if v in P:o[B==v]=P.index(v)+1
                else:
                    w=next(q for q in sub[v] if q in P);o[B==v]=P.index(w)+1;c+=cost.get((v,w),5)*(B==v).sum()
            if best is None or c<best[0]:best=(c,p,o)
        bad+=best[0]>0;attr[by,bx]=best[1];I[by*16:by*16+16,bx*16:bx*16+16]=best[2]
t=I.reshape(R,8,32,8).transpose(0,2,1,3).reshape(-1,64)
U,inv,cnt=np.unique(t,axis=0,return_inverse=True,return_counts=True);print('tiles',len(U),'blocks with a swapped shade',bad)
# too many for the machine: fold the rarest tiles into their closest look-alikes
MAX=250;U=U.copy();cnt=cnt.copy();inv=inv.reshape(-1);W8=np.ones((4,4));W8[0,:]=W8[:,0]=30
for i in range(4):W8[i,i]=0
W8[1,3]=W8[3,1]=1.5;W8[2,3]=W8[3,2]=1;W8[1,2]=W8[2,1]=2.5
alive=np.ones(len(U),bool);D=np.array([[W8[a,b].sum() for b in U] for a in U]);np.fill_diagonal(D,1e9)
hits=[]
while alive.sum()>MAX:
    C=D*cnt[:,None];C[~alive]=1e18;C[:,~alive]=1e18
    a,b=np.unravel_index(C.argmin(),C.shape);hits.append((round(float(D[a,b])),int(cnt[a])));inv[inv==a]=b;cnt[b]+=cnt[a];alive[a]=False
print('folded',len(hits),'worst',sorted(hits)[-8:])
I=U[inv].reshape(R,32,8,8).transpose(0,2,1,3).reshape(H,W)
np.savez('cut.npz',I=I,attr=attr,O=O)
cl=np.array([[SKY]+list(p) for p in PAL])
show=cl[attr[:(R+1)//2].repeat(16,0).repeat(16,1)[:H],I]
im=Image.fromarray(RGB[show]).resize((W*3,H*3),0);im.save('painted.png')
o=Image.new('RGB',(1560,980));o.paste(im.crop((0,0,768,972)),(0,0));o.paste(im.crop((0,972,768,1944)),(790,0));o.save('v.png')
