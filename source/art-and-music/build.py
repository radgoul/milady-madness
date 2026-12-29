"""Painted pictures -> game data: palettes per block, tiles, which tile sits in which of the 256 places while the camera moves."""
import sys,os,numpy as np
from collections import Counter,defaultdict
from paint2 import *
from rects import OWNER
from cheese import cheese
COL[3]=(0x3C,0x0F,0x30,0x28,0x38,0x16,0x26);COL[4]=(0x0F,)+COL[4][1:]
P3[2]=(WD,ACC,WL)
START={1:0xF8,2:0xF8,3:0xF8,4:0x487,5:0xF8};MARGIN=12;LIMIT=250
RR={}
for k in range(5):RR.update({int(a):b.astype(int) for a,b in np.load(f'r/rect{k}.npz').items()})
def arm():
    """race 4: the swinging spoon is drawn in red"""
    nt,atr,ph,p,img=composite(3);T=tiles(ph[1][0]);P=[]
    for i in(52,53,54):
        r,x,t,_=rect(i);h,w=t.shape;full=np.zeros((h*8,256),int);full[:,x*8:(x+w)*8]=T[t].transpose(0,2,1,3).reshape(h*8,w*8)
        P.append(nescol(3,nt[r:r+h],atr[r:r+h],ph,np.full(h,1),full)[:,x*8:(x+w)*8])
    d=(P[0]!=P[1])|(P[1]!=P[2])
    for i,C in zip((52,53,54),P):
        a=d&np.isin(C,(0x16,0x26,0x06));a=opened(a,2,2);l=shift(a,1,0)|shift(a,-1,0)|shift(a,0,1)|shift(a,0,-1)
        O=RR[i];O[a]=ACC;O[l&~a&d&(C==0x0F)]=BLK
arm()
for i in range(6,52):   # race 3: pink bridge, light crest
    O=RR[i];O[O==ACC]=WL;O[O==AC2]=ACC
def build(c,dolls=()):
    O=np.load(f'r/p{c}.npz')['O'].astype(int)
    if c==3:O,_=cheese(O)
    if c==2:O[O==AC2]=ACC
    for im,y,x in dolls:
        s=O[y:y+im.shape[0],x:x+im.shape[1]];m=(im>=0)&(s==SKY);s[m]=im[m]
    R=len(O)//8;O=np.pad(O,((0,8*(R%2)),(0,0)),mode='edge');R2=len(O)//8
    rc=NESP[np.array(COL[c])].astype(int);w=np.array([.6,1,.5])
    PAL=[(SKY,BLK,WHT,WD),(SKY,BLK,WHT,WL),(SKY,BLK,WD,WL),(SKY,)+P3[c]]
    dist=((rc[:,None]-rc[None])**2*w).sum(2);np.fill_diagonal(dist,0);dist[1:,0]=9e5;dist[WHT,WD]*=2
    if c==4:dist[BLK,0]=0
    cost=np.array([[dist[a][list(q)].min() for a in range(7)] for q in PAL]);sel=np.array([[int(dist[a][list(q)].argmin()) for a in range(7)] for q in PAL])
    ids=[i for i in range(101) if OWNER(i)==c];cells=defaultdict(lambda:np.zeros(7))
    for by in range(R2//2):
        for bx in range(16):cells[by,bx]+=np.bincount(O[by*16:by*16+16,bx*16:bx*16+16].ravel(),minlength=7)*4
    for i in ids:
        r,x,t,_=rect(i);h,W=t.shape
        for a in range(h):
            for b in range(W):cells[(r+a)//2,(x+b)//2]+=np.bincount(RR[i][a*8:a*8+8,b*8:b*8+8].ravel(),minlength=7)*(4/len(ids))
    at=np.zeros((R2//2,16),int);bad=0
    for (by,bx),n in cells.items():
        if by<len(at):e=cost@n;at[by,bx]=e.argmin()
    key=lambda im,q:sel[q][im].astype(np.uint8).tobytes()
    grid=[[key(O[y*8:y*8+8,x*8:x*8+8],at[y//2,x//2]) for x in range(32)] for y in range(R)]
    rk={}
    for i in ids:
        r,x,t,_=rect(i);h,W=t.shape;rk[i]=[[key(RR[i][a*8:a*8+8,b*8:b*8+8],at[min((r+a)//2,len(at)-1),(x+b)//2]) for b in range(W)] for a in range(h)]
    # visibility in camera pixels
    def uses():
        U=defaultdict(set)
        for y in range(R):
            for k in grid[y]:U[k].add(y)
        for i in ids:
            r=rect(i)[0]
            for a,l in enumerate(rk[i]):
                for k in l:U[k].update(range(r,min(R,r+len(rk[i]))))
        return U
    BL,SO=bytes(64),bytes([1]*64)
    def spans(U):
        S=[]
        for k,ys in U.items():
            if k in(BL,SO):continue
            ys=sorted(ys);a=b=ys[0]
            for y in ys[1:]+[None]:
                if y is None or (8*y+32-MARGIN)-(8*b+264+MARGIN)<24:
                    if y is not None:b=y;continue
                    S.append((8*a+32-MARGIN,8*b+264+MARGIN,k));break
                S.append((8*a+32-MARGIN,8*b+264+MARGIN,k));a=b=y
        return S
    fold=0
    while 1:
        U=uses();S=spans(U);ev=sorted([(a,1) for a,b,k in S]+[(b,-1) for a,b,k in S]);n=m=0;at_=0
        for x,d in ev:
            n+=d
            if n>m:m,at_=n,x
        if fold==0:first=m
        if m<=LIMIT:break
        live=[k for a,b,k in S if a<=at_<b];X=np.array([np.frombuffer(k,np.uint8) for k in live]);cnt=Counter(k for l in grid for k in l)
        for i in ids:
            for l in rk[i]:cnt.update(set(l))
        PC=rc[np.array([list(q) for q in PAL])[1]];V=PC[X].reshape(len(X),-1).astype(np.float32);D=((V[:,None,:]-V[None])**2).sum(2);D+=((X[:,None]!=X[None]).sum(2)*4000);C_=np.array([cnt[k] for k in live],float)
        best=[]
        for i in range(len(live)):
            D[i,i]=1e18;j=D[i].argmin();best.append((D[i,j]*C_[i],i,j))
        best.sort();done=set();mp={}
        for z,i,j in best:
            if i in done or j in done:continue
            mp[live[i]]=live[j];done|={i,j};fold+=1
            if len(mp)>=max(2,(m-LIMIT)//3):break
        g=lambda k:mp.get(k,k);grid=[[g(k) for k in l] for l in grid];rk={i:[[g(k) for k in l] for l in v] for i,v in rk.items()}
    # places: 0 sky, 1 black, 255 marker of the game
    S.sort();free={s:-10**6 for s in range(2,255)};slot={};last={};H=defaultdict(list)
    for a,b,k in S:
        s=min((s for s in free if free[s]<=a),key=lambda s:free[s]);free[s]=b;H[s].append((a,b,k));slot[(a,b,k)]=s
    pool={BL:0,SO:1};
    def pid(k):return pool.setdefault(k,len(pool))
    st=START[c];init=[0]*256;init[1]=1;E=[]
    for s,l in H.items():
        cur=l[0][2];
        if l[0][0]<=st or c==4 or 1:init[s]=pid(l[0][2])
        for (a,b,k),(a2,b2,k2) in zip(l,l[1:]):
            q=a2 if c!=4 else b   # change as early as allowed in the direction the race runs
            q=max(b,a2-120) if c!=4 else min(a2,b+120)
            E.append((q,s,pid(k),pid(k2)));
            if q<=st:init[s]=pid(k2)
    E.sort();done=sum(q<=st for q,*_ in E)
    def find(k,y):
        if k==BL:return 0
        if k==SO:return 1
        for a,b,kk in byk[k]:
            if a<=8*y+32 and 8*y+264<=b:return slot[(a,b,kk)]
        raise KeyError
    byk=defaultdict(list)
    for z in S:byk[z[2]].append(z)
    nt=np.array([[find(k,y) for k in grid[y]] for y in range(R)],np.uint8)
    rt={i:np.array([[find(k,min(R-1,rect(i)[0])) for k in l] for l in rk[i]],np.uint8) for i in ids}
    # picture of the result, straight from the data
    keys=list(pool);ntp=np.array([[keys.index(k) for k in l] for l in grid]);T=np.array([np.frombuffer(k,np.uint8).reshape(8,8) for k in keys]);im=T[ntp].transpose(0,2,1,3).reshape(R*8,256);A=at.repeat(16,0).repeat(16,1)[:R*8];RO=np.array(PAL)[A,im];show(c,RO,f'r/f{c}.png')
    worst=max(Counter(q//32 for q,*_ in E).values()) if E else 0
    print(f'race {c+1}: most at once {first}->{m}, folded {fold}, tiles {len(keys)}, swaps {len(E)}, busiest 32px {worst}, colour clashes {(RO!=O[:R*8]).mean()*100:.1f}%')
    np.savez(f'r/b{c}.npz',nt=nt,at=at,T=T,init=np.array(init),E=np.array(E).reshape(-1,4),done=done,RO=RO,ntp=ntp,**{f'rect{i}':v for i,v in rt.items()})
if __name__=='__main__':
    import json
    c=int(sys.argv[1]);D=[]
    if os.path.exists('dolls.npz'):
        z=np.load('dolls.npz')
        for n,y,x in json.load(open('dolls.json')).get(str(c),[]):D.append((z[n],y,x))
    build(c,D)
