"""Paints the God's Remix enemies over the old drawings (same tiles, same moves) and writes mod/src/mm/enemies/*.
Colours everywhere: 1 light, 2 black, 3 the main colour. Reads the old pictures from the original cartridge."""
import re,os,numpy as np
from sheet import D,load
D0='./';OUT=D0+'mod/src/mm/enemies/';os.makedirs(OUT,exist_ok=True)
rom=open(D0+'build/original/USA.nes','rb').read()[16:];lab={}
for m in re.finditer(r'al (\w+) \.(\w+)',open('orig.lbl').read()):lab.setdefault(m[2],int(m[1],16)&0xFFFF)
B=lambda bank,a,n:rom[bank*0x8000+a-0x8000:bank*0x8000+a-0x8000+n]
W=lambda bank,a:int.from_bytes(B(bank,a,2),'little')
def rle(bank,a,n):
    o=bytearray()
    while len(o)<n:
        v=B(bank,a,1)[0];a+=1
        if v in(0,255):k=B(bank,a,1)[0] or 256;a+=1;o+=bytes([v])*k
        else:o.append(v)
    return bytes(o[:n])
def pack(b):
    o=bytearray();i=0
    while i<len(b):
        v=b[i];i+=1;o.append(v)
        if v in(0,255):
            n=1
            while i<len(b) and b[i]==v and n<255:n+=1;i+=1
            o.append(n)
    return bytes(o)
def tiles(b):
    u=np.unpackbits(np.frombuffer(b,np.uint8).reshape(-1,2,8,1),axis=3);return (u[:,0]+2*u[:,1]).copy()
def raw(t):return np.stack([np.packbits(t&1,axis=2),np.packbits(t>>1,axis=2)],1).tobytes()
def size(L):return max(t[1] for t in L)+8,max(t[2] for t in L)+8
def get(P,L):
    h,w=size(L);o=np.zeros((h,w),np.uint8)
    for t,dy,dx,a in reversed(L):
        g=P[t]
        if a&0x40:g=g[:,::-1]
        if a&0x80:g=g[::-1]
        y=h-8-dy;s=o[y:y+8,dx:dx+8];s[g>0]=g[g>0]
    return o
clash=[]
def put(P,L,img,own=None,name=''):
    """cut img into the tiles of drawing L; a pixel goes to the first tile that covers it"""
    h,w=size(L);used=np.zeros((h,w),bool);own=own if own is not None else {}
    for t,dy,dx,a in L:
        y=h-8-dy;g=np.where(used[y:y+8,dx:dx+8],0,img[y:y+8,dx:dx+8]).astype(np.uint8);used[y:y+8,dx:dx+8]=True
        if a&0x40:g=g[:,::-1]
        if a&0x80:g=g[::-1]
        if t in own and (own[t]!=g).any():clash.append((name,hex(t),int((own[t]!=g).sum())));continue
        own[t]=g.copy();P[t]=g
    lost=int(((img>0)&~used).sum())
    if lost:print('  outside the tiles:',name,lost)
    return own
def outline(m,b,o=2):
    """m picture, adds a black line just inside its edge"""
    a=np.pad(m>0,1);e=(m>0)&~(a[:-2,1:-1]&a[2:,1:-1]&a[1:-1,:-2]&a[1:-1,2:]);r=m.copy();r[e]=o;return r
def art(s):return np.array([[int(c) if c in'123' else 0 for c in l] for l in s.strip('\n').split('\n')],np.uint8)
def place(h,w,a,y,x):
    o=np.zeros((h,w),np.uint8);H,V=a.shape
    for j in range(H):
        for i in range(V):
            if a[j,i] and 0<=y+j<h and 0<=x+i<w:o[y+j,x+i]=a[j,i]
    return o
def disc(o,cy,cx,ry,rx,v):
    y,x=np.mgrid[:o.shape[0],:o.shape[1]];o[((y-cy)/ry)**2+((x-cx)/rx)**2<=1]=v

# --- striped sock that flips end over end (was the green Slinky)
slink=[tiles(rle(0,W(0,lab['actor_pattern_sources']+2*k),80)) for k in range(23)]
def sock(k):
    n=23+k if k<21 else 34+k;L=[t for t in D[n] if 1<=t[0]<=5];P=np.zeros((256,8,8),np.uint8);P[1:6]=slink[k];o=get(P,L);m=o>0;h,w=o.shape
    if k==22:                                  # the ring where it lands: a pink ring
        r=np.where(o==2,2,np.where(o==1,1,3))*m
    else:
        s=[(y,x) for y,x in zip(*np.nonzero(o==1))]
        if not s:
            y0=max(np.nonzero(m)[0]);s=[(y,x) for y,x in zip(*np.nonzero(m)) if y>=y0-1 and x<w/2] or [(y0,int(np.nonzero(m[y0])[0][0]))]
        d=np.full((h,w),999);q=list(s)
        for p in s:d[p]=0
        while q:
            y,x=q.pop(0)
            for j,i in((1,0),(-1,0),(0,1),(0,-1)):
                a,b=y+j,x+i
                if 0<=a<h and 0<=b<w and m[a,b] and d[a,b]==999:d[a,b]=d[y,x]+1;q.append((a,b))
        r=np.where((d-1)//2%2==0,3,1)*m;r[o==1]=2 if k not in(18,) else 1
        r=outline(r.astype(np.uint8),2)
    P2=np.zeros((256,8,8),np.uint8);put(P2,L,r.astype(np.uint8),name=f'sock{k}')
    for t in range(1,6):                       # tiles the drawing does not show keep their old picture
        if not any(q[0]==t for q in L):P2[t]=slink[k][t-1]
    return P2[1:6]
SOCK={k:sock(k) for k in list(range(8))+list(range(15,21))+[22]}

# --- the rival: a black smiley (was Steelie)
rival=[]
for up in(0,1):
    o=np.zeros((16,16),np.uint8);disc(o,7.5,7.5,8,8,3);disc(o,7.5,7.5,7,7,2)
    e=5+up
    for x in(5,9):o[e:e+3,x:x+2]=1
    o[e-1,4]=1;o[e-1,11]=1;o[e-2,3]=1;o[e-2,12]=1       # cross eyebrows
    for x,y in((4,11),(5,10),(6,10),(7,10),(8,10),(9,10),(10,10),(11,11)):o[min(y+up,14),x]=1
    P=np.zeros((256,8,8),np.uint8);put(P,D[105],o,name='rival');rival.append(P[0x84:0x88])

BL={1:(0x101,48,'r'),4:(0x120,53,'r'),5:(0x193,18,'r'),6:(0x169,19,'r'),7:(0x120,31,'r'),8:(0x13F,13,'r'),17:(0x14C,8,'r'),18:(0x101,31,'r'),19:(0x101,31,'r'),20:(0x101,31,'r'),21:(0x11F,47,'r'),22:(0x101,32,'r'),9:(0x161,7,'r')}
blk={n:tiles(rle(3,lab[f'ppu_block_{n:02d}'],16*c) if k=='r' else B(3,lab[f'ppu_block_{n:02d}'],16*c)) for n,(a,c,k) in BL.items()}
USE={0:[1,5,6],1:[18,17,8,5,6],2:[19,7,8,9,5,6],3:[20,4,5,6],4:[21,5,6],5:[22,7,8,5,6]}
touched=set()
def commit(c,own):
    for t,g in own.items():
        hit=[n for n in USE[c] if BL[n][0]-0x100<=t<BL[n][0]-0x100+BL[n][1]]
        if not hit:print('  no block for tile',c,hex(t))
        for n in hit:blk[n][t-(BL[n][0]-0x100)]=g;touched.add(n)
PS={c:load(c,'old')[0].copy() for c in range(6)}

# --- melted acid smileys (were the acid pools)
own={};P=PS[2]
for k,(ey,sk) in {19:(4,0),20:(3,1),21:(3,1),22:(4,2),51:(5,2),52:(4,1)}.items():
    o=get(P,D[k]);m=o>0;r=np.where(m,3,0).astype(np.uint8);h,w=r.shape
    ys,xs=np.nonzero(m);cy=int(round(ys.mean()));cx=xs.mean()
    top=m&~np.pad(m,((2,0),(0,0)))[:-2];r[top]=1;r=outline(r,2)
    q=lambda y,x:r.__setitem__((int(y),int(x)),2) if 0<=y<h and 0<=x<w and m[int(y),int(x)] else None
    c0=int(np.floor(cx))
    pair=lambda y,d:(q(y,c0-d),q(y,c0+1+d))
    for y in(-3,-2,-1):pair(cy+y,2)
    pair(cy+1,5);pair(cy+2,4)
    for d in(0,1,2,3):pair(cy+3 if d<3 else cy+2,d)
    put(P,D[k],r,own,f'pool{k}')
commit(2,own);commit(5,own)
# --- white pill (was the magic wand)
own={}
def pill(h,w,y0,x0,y1,x1,rad):
    y,x=np.mgrid[:h,:w].astype(float);dx,dy=x1-x0,y1-y0;t=np.clip(((x-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy),0,1);d=np.hypot(x-x0-t*dx,y-y0-t*dy);r=np.where(d<=rad,np.where(t<.5,1,3),0).astype(np.uint8);return outline(r,2)
for k,a in((49,(3.6,3.6,10.8,12.6,3.4)),(50,(11.6,3.8,11.6,15,3.6))):
    h,w=size(D[k]);r=pill(h,w,*a);cov=np.zeros((h,w),bool)
    for t,dy,dx,_ in D[k]:cov[h-8-dy:h-dy,dx:dx+8]=True
    put(P,D[k],np.where(cov,r,0),own,f'pill{k}')
commit(2,own)
# --- flag with a heart, the same in every race
HEART=art('''
.11.11.
1111111
1111111
.11111.
..111..
...1...''')
own={};P=PS[0]
for f,k in enumerate((4,5,6,7)):
    h,w=size(D[k]);r=np.zeros((24,16),np.uint8);wv=lambda x:2+x*.42+1.1*np.sin(x*.62+f*np.pi/2)*(x/13)
    for x in range(2,14):
        y=int(round(wv(x)));r[y:y+10,x]=2;r[y+7:y+9,x]=3;r[y+9,x]=1;r[y,x]=1
        if x==13:r[y:y+10,x]=1
    for j in range(6):
        for i in range(7):
            if HEART[j,i]:r[int(round(wv(4+i)))+2+j,4+i]=1
    r[0:24,0]=1;r[0:24,1]=2
    cov=np.zeros((24,16),bool)
    for t,dy,dx,_ in D[k]:cov[24-8-dy:24-dy,dx:dx+8]=True
    put(P,D[k],np.where(cov,r,0),own,f'flag{k}')
commit(0,own)
# --- start rails: candy cane
own={};P=PS[0]
for k in(66,67):
    for t,_,_,_ in D[k]:
        g=P[t].copy();y,x=np.mgrid[:8,:8];st=((x+(y if k==67 else -y))//2)%2==0;own[t]=np.where((g==2)&st,1,np.where(g==1,1,np.where(g==2,3,g))).astype(np.uint8)
commit(0,own)
# --- the giant rave mouse (was the vacuum cleaner)
P=PS[3]
def mouse(big):
    o=np.zeros((32,24),np.uint8);s=1 if big else 0
    for x in(4.5,18.5):disc(o,5-0*s,x,5.2,4.7,2)
    disc(o,14,11.5,10.2,11.2,2);
    for x in(4.5,18.5):disc(o,5,x,4.1,3.6,1);disc(o,5.3,x,2.6,2.2,3)
    disc(o,14,11.5,9.2,10.2,1)
    for x in(6,16):o[8:13,x:x+2]=2;o[9,x+1]=1
    if big:o[8:10,5:9]=2;o[8:10,15:19]=2;o[10:13,5:9]=1;o[10:13,15:19]=1;o[10,6:8]=2;o[10,16:18]=2
    o[12:14,11:13]=3
    disc(o,18.3-s*.8,11.5,3.4+s,5.2+1.6*s,2);disc(o,20.2-s*.4,11.5,1.4+s*.5,3+s,3)
    o[15-s:18-s,10:12]=1;o[15-s:18-s,12:14]=1;o[15-s:18-s,12]=1;o[15-s:18-s,11]=np.where(o[15-s:18-s,11]>0,1,1);o[17-s,9]=2
    o[14,1:3]=2;o[16,1:4]=2;o[14,21:23]=2;o[16,20:23]=2                              # whiskers
    return o
old={k:get(P,D[k]).copy() for k in(96,98,99,100,101,102)};A=mouse(0);Z=mouse(1);own={}
Z[16:24,16:24]=A[16:24,16:24];Z[24:,:8]=A[24:,:8]
put(P,D[96],A,own,'mouse');put(P,D[97],Z,own,'mouse big')
for k in(102,101,100,99,98):
    h,w=size(D[k]);o=old[k];r=np.zeros((h,24),np.uint8)
    for x in range(min(24,w)):
        c=np.nonzero(o[:,x])[0];f=np.nonzero(old[96][:,x])[0]
        lim=-1 if not len(c) else (c[-1] if not len(f) or c[-1]<f[-1] else h-1)
        r[:lim+1,x]=A[:lim+1,x]
    r=r[:,:w];cov=np.zeros((h,w),bool)
    for t,dy,dx,_ in D[k]:cov[h-8-dy:h-dy,dx:dx+8]=True
    put(P,D[k],np.where(cov,r,0),own,f'mouse{k}')
commit(3,own)
# --- toy squeaky hammer (was the wooden hammer)
ham=tiles(b''.join(rle(0,lab[f'pattern_run_{k}'],64) for k in range(192,201))+rle(0,lab['pattern_run_201'],16))
H=np.zeros((256,8,8),np.uint8);H[0x19:0x19+37]=ham;own={}
HEADROW={89:lambda y,x:y<=9+.35*x-(0 if x>8 else 2),90:lambda y,x:y<=9.5+.25*x,91:lambda y,x:y<=6.5+.45*abs(x-6)+2,92:lambda y,x:True,93:lambda y,x:True,94:lambda y,x:True}
for k,f in HEADROW.items():
    o=get(H,D[k]);r=o.copy()
    for y,x in zip(*np.nonzero(o)):
        if f(y,x):r[y,x]=(3 if (x+2*y)//2%3==0 else 2) if o[y,x]!=3 else (3 if (x-y)%4 else 2)
        else:r[y,x]=1 if o[y,x]!=3 else 3
    put(H,D[k],r,own,f'hammer{k}')
ham=H[0x19:0x19+37]
# --- small cats (were the mini marbles)
CAT=art('''
.2.....2.
232...232
233222332
233333332
232333232
233333332
.2311132.
..22222..''')
P=PS[4];own={}
def cat(h,w,dx,sq):
    a=CAT.copy();
    if dx:a[4,1:8]=3;a[4,2+dx]=2;a[4,6+dx]=2;a[6,1:8]=[0,3,3,3,3,3,0] ;a[6]=CAT[6];a[6,1:8]=[2,3,1,1,1,3,2]
    if sq:a=np.delete(a,3,0)
    if w<9:a=np.delete(a,4,1)
    H,V=a.shape;return place(h,w,a,h-H,max(0,(w-V)//2))
for i,k in enumerate(range(73,82)):
    h,w=size(D[k]);cov=np.zeros((h,w),bool)
    for t,dy,dx,_ in D[k]:cov[h-8-dy:h-dy,dx:dx+8]=True
    put(P,D[k],np.where(cov,cat(h,w,-1 if i<3 else 1 if i>5 else 0,i%2),0),own,f'cat{k}')
MINI='''
.222222.
23333332
2{0}2
23333332
23133132
23311332
.222222.'''
put(P,D[72],place(8,8,cat(8,8,0,0),0,0),own,'cat72')
for k,e in((82,'233233'),(83,'323323'),(84,'332332')):put(P,D[k],place(8,8,art(MINI.format(e)),1,0),own,f'cat{k}')
SQ=art('''
..22.2....2.22..
.2332322223233..
2333333333333332
2322332222332232
2333332112333332
2333333113333332
.23333333333332.
..222222222222..''')
B1=art('''
.1..............
...3........3...
1.............1.
................
................
.3............3.
...1........1...
......3..3......''')
for k,a in((69,SQ),(70,B1)):
    r=a.copy()
    for t,dy,dx,_ in D[k][1:]:own[t]=r[:8,dx:dx+8].copy();P[t]=own[t]
own[0x35]=art('''
...1....
...1....
..111...
1111111.
..111...
..1.1...
.1...1..
........''');own[0x36]=art('''
......3.
..1.....
.....1..
........
.....3..
..1.....
......1.
...3....''')
for t in(0x35,0x36):P[t]=own[t]
commit(4,own)
# --- hearts with wings (were the birds)
bird=tiles(b''.join(rle(0,lab[f'pattern_run_{k}'],n) for k,n in((170,64),(171,64),(172,64),(173,32))));K=np.zeros((256,8,8),np.uint8);nb=len(bird);K[0x31:0x31+nb]=bird;own={}
WING={85:art('''
........................
........................
........................
.22222.....2.2.....2222.
2111112..223232..221112.
21111112233333322111112.
.2211111233333321111122.
...22211233333321112....
......222333332222......
.......2.23332..........
..........232...........
...........2............
........................
........................
........................
........................'''),86:art('''
22...........22.
212.........212.
2112.......2112.
2112.......2112.
21112..2..21112.
211122323221112.
.2112333332112..
.2112333332112..
..212333332122..
...2.23332.2....
......232.......
.......2........
................
................
................
................'''),87:art('''
22...2.2...22...
2122232322212...
.21123332112....
..2223332222....
.....232........
......2.........
................
................'''),88:art('''
..22......22....
.212......212...
.2112....2112...
.21122..22112...
..212322232 2...
..22333333322...
...233333332....
...233333332....
....2333332.....
.....23332......
......232.......
.......2........
................
................
................
................'''.replace(' ','.'))}
for k,a in WING.items():
    h,w=size(D[k]);cov=np.zeros((h,w),bool)
    for t,dy,dx,_ in D[k]:cov[h-8-dy:h-dy,dx:dx+8]=True
    r=np.zeros((h,w),np.uint8);r[:a.shape[0],:a.shape[1]]=a[:h,:w];put(K,D[k],np.where(cov,r,0),own,f'heart{k}')
bird=K[0x31:0x31+nb]

if __name__=='__main__':
    from PIL import Image,ImageDraw
    from paint2 import NESP
    print('clashes',clash)
    w=lambda n,b:open(OUT+n,'wb').write(b)
    for n in touched:w(f'block{n:02d}.bin',raw(blk[n]))
    for k,t in SOCK.items():w(f'sock{k:02d}.bin',pack(raw(t)))
    for i in(0,1):w(f'rival{i}.bin',raw(rival[i]))
    for i in range(10):w(f'run{192+i}.bin',pack(raw(ham[4*i:4*i+4])))
    for i in range(4):w(f'run{170+i}.bin',pack(raw(bird[4*i:4*i+4])))
    import json;json.dump(sorted(touched),open(OUT+'blocks.json','w'));print('blocks',sorted(touched),sum(len(blk[n]) for n in touched)*16,'bytes')
    im=Image.new('RGB',(1500,1100),(120,130,140));d=ImageDraw.Draw(im);y=4
    def row(items,pal,y):
        x=4;hh=0
        for n,a in items:
            i=Image.fromarray(np.where(a[...,None]>0,NESP[np.array([0x0F]+pal)][a],np.uint8([120,130,140])).astype(np.uint8));i=i.resize((i.width*4,i.height*4),0)
            if x+i.width>1490:x=4;y+=hh+14;hh=0
            d.text((x,y),str(n),fill='white');im.paste(i,(x,y+11));x+=max(20,i.width)+8;hh=max(hh,i.height)
        return y+hh+14
    def sk(k):
        Q=np.zeros((256,8,8),np.uint8);Q[1:6]=SOCK[k];return get(Q,[t for t in D[23+k if k<21 else 34+k] if t[0]<6])
    y=row([(23+k,sk(k)) for k in SOCK],[0x30,0x0F,0x25],y)
    def rv(i):
        Q=np.zeros((256,8,8),np.uint8);Q[0x84:0x88]=rival[i];return get(Q,D[105])
    g=lambda c,l:[(k,get(PS[c],D[k])) for k in l]
    y=row([('rival',rv(0)),('rival',rv(1))]+g(0,[4,5,6,7,66,67]),[0x30,0x0F,0x25],y)
    y=row(g(2,[19,20,21,22,51,52,49,50]),[0x39,0x0F,0x29],y)
    y=row(g(3,[96,97,98,99,100,101,102]),[0x30,0x0F,0x25],y)
    y=row([(k,get(H,D[k])) for k in range(89,95)],[0x28,0x16,0x06],y)
    y=row(g(4,range(69,85)),[0x30,0x0F,0x25],y)
    y=row([(k,get(K,D[k])) for k in(85,86,87,88)],[0x30,0x0F,0x15],y)
    im.crop((0,0,1500,y)).save('v.png')
