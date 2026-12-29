"""Title picture: God's Remix #333 (real still) under NES rules, the Remilia smiley as its ball."""
import numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
C={0x0F:(0,0,0),0x00:(102,102,102),0x10:(173,173,173),0x30:(255,254,255),0x2C:(72,205,222),0x3C:(181,235,242),0x28:(234,206,20),0x27:(234,158,34)}
W,H=256,128;HZ=80;TOP=48   # mountains start below the logo, so no colour block holds both
MODE=sys.argv[1] if len(sys.argv)>1 else 'one'
src=np.asarray(Image.open("./art/match_333_2023.png").convert('RGB')).astype(float)
cv=np.full((H,W),0x3C)
bay=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
for y in range(HZ):
    p=np.clip(1-(y-37)/11,0,1)                      # sky: one plain colour behind the logo, then dots, then pale
    for x in range(W):
        if bay[y%4,x%4]<p:cv[y,x]=0x2C
# mountains and floor from the real picture
sx=lambda x:int((x+.5)*800/W)
top=262;hor=372
lum=src.mean(2);sat=np.ptp(src,axis=2)
for x in range(W):
    for y in range(TOP,HZ):
        yy=int(top+(y-TOP+.5)*(hor-top)/(HZ-TOP));m=(sat[yy,sx(x)]<14)&(lum[yy,sx(x)]<150)
        if m:
            t=(y-TOP)/(HZ-TOP);cv[y,x]=0x10 if bay[y%4,x%4]<t*.75-.1 else 0x00
blk=Image.open("./art/match_333_2023.png").convert('L').crop((0,374,800,600)).resize((W,H-HZ),Image.BOX)
f=np.asarray(blk);cv[HZ:]=np.where(f>128,0x30,0x0F)
# lettering
LINES={'two':[('Milady',12,29),('Madness',34,29)],'one':[('Milady Madness',22,32)],'big':[('Milady',12,32),('Madness',34,32)]}[MODE]
G=np.zeros((H,W),bool)
for txt,cy,size in LINES:
    m=Image.new('L',(W*8,H*8));dr=ImageDraw.Draw(m);ft=ImageFont.truetype('OLDENGL.TTF',size*8);x=W*4-dr.textlength(txt,font=ft)/2-4*(len(txt)-1)
    for ch in txt:dr.text((x,cy*8),ch,font=ft,fill=255,anchor='lm');x+=dr.textlength(ch,font=ft)+8   # one dot more air between letters
    G|=np.asarray(m.resize((W,H),Image.BOX))>118
n=lambda g:sum(np.roll(g,a,b).astype(int) for a,b in((1,0),(-1,0),(1,1),(-1,1)))
G&=n(G)>0;G|=n(G)==4                                  # no loose dots, no pinholes
o=G.copy()
for dy in(-1,0,1):
    for dx in(-1,0,1):o|=np.roll(np.roll(G,dy,0),dx,1)
o|=np.roll(np.roll(o,1,0),1,1);o|=n(o)>=3             # even outline with a small shadow, gaps closed
cv[o]=0x0F;cv[G]=0x30;print('logo rows',np.where(o.any(1))[0][[0,-1]],'cols',np.where(o.any(0))[0][[0,-1]])
# smiley, 48 dots, sitting on the floor
im=Image.open('./art/smiley.jpg').convert('RGB').crop((94,50,994,946)).resize((48,48),Image.BOX);s=np.asarray(im).astype(int)
gx=104;gy=80;Y,X=np.mgrid[0:48,0:48]+.5;d=((X-24)**2+(Y-24)**2)**.5
q=np.where(s.max(2)<130,0x0F,np.where((X-19)**2+(Y-18)**2>24**2,0x27,0x28));q=np.where(d>22.3,0x0F,q)
b=cv[gy:gy+48,gx:gx+48];b[d<24]=q[d<24]
PAL=[(0x0F,0x30,0x28,0x27),(0x0F,0x2C,0x3C,0x30),(0x0F,0x00,0x10,0x3C),(0x0F,0x00,0x10,0x30)]
idx=np.zeros((H,W),int);at=np.zeros((8,16),int);rgb=lambda k:np.array(C[k],float)
for by in range(8):
    for bx in range(16):
        B=cv[by*16:by*16+16,bx*16:bx*16+16];best=None
        for p,P in enumerate(PAL):
            e=0;o=np.zeros(B.shape,int)
            for v in np.unique(B):
                dd=[((rgb(int(v))-rgb(k))**2).sum() for k in P];i=int(np.argmin(dd));o[B==v]=i;e+=dd[i]*(B==v).sum()
            if best is None or e<best[0]:best=(e,p,o)
        at[by,bx]=best[1];idx[by*16:by*16+16,bx*16:bx*16+16]=best[2]
t=idx.reshape(16,8,32,8).transpose(0,2,1,3).reshape(-1,64)
U,inv,cnt=np.unique(t,axis=0,return_inverse=True,return_counts=True);inv=inv.reshape(-1);cnt=cnt.copy();print('tiles',len(U))
face=np.zeros((16,32),bool);face[10:16,13:19]=True;prot=np.zeros(len(U),bool);prot[inv.reshape(16,32)[face]]=True
slots=[i for i in list(range(0x27,0x97))+list(range(0xA0,0x100))];alive=np.ones(len(U),bool)
D=np.array([(U!=u).sum(1) for u in U]).astype(float);hi=(U>1).any(1);D[np.ix_(~hi,hi)]+=1000;np.fill_diagonal(D,1e9);w=[]   # black and white floor never borrows coloured tiles
while alive.sum()>len(slots):
    K=D*cnt[:,None];K[~alive|prot]=1e18;K[:,~alive]=1e18;a,b=np.unravel_index(K.argmin(),K.shape);w.append(D[a,b]);inv[inv==a]=b;cnt[b]+=cnt[a];alive[a]=0
print('folded',len(w),w[-5:]);keep=np.where(alive)[0];sl={k:slots[i] for i,k in enumerate(keep)}
M='./mod/src/mm/';enc=lambda x:np.packbits((x&1).astype(np.uint8),axis=1).tobytes()+np.packbits((x>>1&1).astype(np.uint8),axis=1).tobytes()
T=bytearray(4096)
for k,s_ in sl.items():T[s_*16:s_*16+16]=enc(U[k].reshape(8,8))
open(M+'title_tiles_a.bin','wb').write(T[0x270:0x970]);open(M+'title_tiles_b.bin','wb').write(T[0xA00:])
open(M+'title_map.bin','wb').write(bytes(sl[k] for k in inv))
A=np.zeros((16,16),int);A[1:9]=at;out=bytearray()
for r in range(8):
    for c in range(8):out.append(int(A[r*2,c*2]|A[r*2,c*2+1]<<2|A[r*2+1,c*2]<<4|A[r*2+1,c*2+1]<<6))
open(M+'title_colours.bin','wb').write(out);open(M+'title_palette.bin','wb').write(bytes(v for p in PAL for v in p))
I=U[inv].reshape(16,32,8,8).transpose(0,2,1,3).reshape(H,W);pp=at.repeat(16,0).repeat(16,1)
R=np.array([[C[k] for k in p] for p in PAL],np.uint8)[pp,I];Image.fromarray(R).resize((1024,512),0).save(f'title_{MODE}.png')
