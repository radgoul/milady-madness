"""The Milady Madness songs: K-pop light rave remixes of the original race tunes, for the game's own sound engine.
Writes mod/src/mm/songs.s and mod/src/mm/songs.json (the frames, for the player in listen.py)."""
import re,json,os
OUT='./mod/src/mm/'
N={'C':0,'Cs':1,'D':2,'Ds':3,'E':4,'F':5,'Fs':6,'G':7,'Gs':8,'A':9,'As':10,'B':11}
def idx(s):
    m=re.match(r'([A-G]s?)(\d)$',s);return N[m[1]]+12*(int(m[2])-2)+1          # 1 = C2
CH={'':(0,4,7),'m':(0,3,7)}
def chord(c):
    m=re.match(r'([A-G]s?)(m?)$',c);r=N[m[1]];return r,CH[m[2]]
def lead(bars,S,V,keep=None):
    """each bar 'Fs5:4 r2 ...' in 16ths; short notes get a small fall, long rests an echo"""
    out=[]
    for b in bars:
        ev=[];last=None;tot=0
        for t in b.split():
            ev.append(None)
            if t[0]=='r':
                n=int(t[1:]);tot+=n
                if last and n>=2:ev+=[(0,S,0),(last,S,3),(0,(n-2)*S,0)]
                else:ev.append((0,n*S,0))
                last=None;continue
            nn,l=t.split(':');l=int(l);k=idx(nn);F=l*S;tot+=l
            if l==1:ev+=[(k,F-1,V),(0,1,0)]
            elif l==2:ev+=[(k,F-S//2-1,V),(k,S//2,V-4),(0,1,0)]
            else:ev+=[(k,F//2,V),(k,F-F//2-S,V-3),(k,S-1,4),(0,1,0)]
            last=k
        assert tot==16,(b,tot);out.append([e for e in ev if e is None or e[1]>0])
    return out
def stabs(ch,S,hits,V=7,oc=4):
    r,q=chord(ch);base=r+12*(oc-2)+1
    if r>=7:base-=12
    t=[base+q[1],base+q[2],base+12];ev=[];pos=0;hits=list(hits)
    for i,h in enumerate(hits):
        ev.append(None)
        if h>pos:ev.append((0,(h-pos)*S,0));ev.append(None)
        n=min((hits[i+1] if i+1<len(hits) else 16)-h,3);F=n*S;L=[]
        for j in range(F//2):
            v=max(1,V-j*(1 if n<3 else 1)//1+0) if j else V
            L.append((t[j%3],2,max(2,V-j//1)))
        L=L[:6]                                    # two turns through the chord, then quiet
        used=sum(x[1] for x in L);L.append((0,F-used,0));ev+=L;pos=h+n
    if pos<16:ev.append((0,(16-pos)*S,0))
    return [e for e in ev if e is None or e[1]>0]
def arp(ch,S,V=6,oc=4,pat=(0,1,2,3,2,1,2,3)*2):
    r,q=chord(ch);base=r+12*(oc-2)+1
    if r>=7:base-=12
    t=[base,base+q[1],base+q[2],base+12,base+12+q[1]]
    return [(t[p],S,V if i%4==0 else V-2) for i,p in enumerate(pat)]
def low(ch,S,kick,pat):
    """triangle: a falling kick on the beats, bass in between"""
    r,_=chord(ch);b=r+13 if r>=5 else r+25         # F3 to E4 on the note table
    ev=[];i=0
    while i<16:
        c=pat[i];ev.append(None)
        if c=='k' and kick:ev+=[(37,1,1),(25,1,1),(18,1,1),(13,1,1)];j=i+1;S0=S-4
        elif c in'k.':
            ev.append((0,S,1));i+=1;continue
        else:j=i+1;S0=S;
        while j<16 and pat[j]=='-':j+=1
        if c=='k':
            if (j-i)*S-4>0:ev.append((0,(j-i)*S-4,1))
        else:
            n=b+(12 if c=='o' else 7 if c=='f' else 0);ev+=[(n,(j-i)*S-1,1),(0,1,1)]
        i=j
    return ev
DR={'k':[(13,1,9),(15,2,6)],'h':[(1,1,4)],'o':[(3,2,6),(3,2,4),(2,2,2)],'s':[(6,1,11),(8,2,9),(6,2,5),(5,1,2)],'c':[(5,1,8),(5,1,3),(5,2,9),(5,2,4)],'g':[(7,1,4),(7,1,2)],'x':[(4,3,10),(4,4,7),(3,5,5),(3,6,3),(2,6,2)]}
def drums(p,S):
    ev=[];i=0;p=p.ljust(16,'.')
    while i<16:
        ev.append(None);c=p[i];j=i+1
        while j<16 and p[j] in'.-':j+=1
        F=(j-i)*S
        if c in DR:
            u=0
            for n,l,v in DR[c]:
                l=min(l,F-u)
                if l>0:ev.append((n,l,v));u+=l
            if F>u:ev.append((1,F-u,0))
        else:ev.append((1,F,0))
        i=j
    return ev
def box(key,S,V=8):
    """our own little melody ('Same Tune, Different Hat'), moved to the key of the song"""
    T=[(76,4),(79,2),(84,6),(83,4),(79,6),(76,2),(72,4),(74,4)];sh=key if key<=5 else key-12;bars=[[],[]];p=0
    for m,l in T:
        k=m+sh-35;b=bars[p//16];F=l*S;b+=[(k,F//3,V),(k,F//3,V-3),(k,F-2*(F//3),V-5)];p+=l
    return bars
def quiet(S,v=0):return [(0 if v else 1,16*S,0)]
HOUSE='k.b.k.b.k.b.k.bo';HOUSE2='k.bbk.bok.bbk.of';FLOOR='k-o-k-o-k-o-k-o-'
D1='k.o.c.o.k.o.c.o.';D2='khohchohkhohchoh';DF='khohchohs.s.ssss';DX='x...c.o.k.o.c.o.';BR='khshsgh.hgkhsghg'
class Song:
    def __init__(s,S,key):s.S=S;s.key=key;s.v=[[],[],[],[]]
    def add(s,l,c,lo,d):
        n=len(l);assert n==len(c)==len(lo)==len(d),(n,len(c),len(lo),len(d))
        for v,x in zip(s.v,(l,c,lo,d)):
            for b in x:assert sum(e[1] for e in b if e)==16*s.S,(b,sum(e[1] for e in b if e));v.append(b)
RP=(0,3,6,8,11,14);RP2=(2,6,10,14);RP3=(0,3,6,10,12,14)
def build(S,key,prog,A,B,br=False,hook=None,V=10,intro=4,stab=RP,dk=None):
    s=Song(S,key);q=[quiet(S,1)];P=lambda n:[prog[i%len(prog)] for i in range(n)]
    dr=lambda n,x=1:[drums((dk or (DX if (i==0 and x) else DF if i==n-1 else D1 if i%2==0 else D2)) if not(dk and i==0 and x) else 'x.s.'+dk[4:],S) for i in range(n)]
    lo=lambda n,p=HOUSE:[low(c,S,1,p if i%4<3 else HOUSE2) for i,c in enumerate(P(n))]
    if hook:
        h=lead(hook,S,V-1);n=len(h);s.add(h,[stabs(c,S,(0,),6) for c in P(n)],[low(c,S,1,'k...k...k...k...') for c in P(n)],[drums('x...h...h...h.h.' if i==0 else 'k.h.k.h.k.h.k.hh' if i<n-1 else 'k.k.k.k.ssssssss',S) for i in range(n)])
    a=lead(A,S,V);s.add(a,[stabs(c,S,stab) for c in P(len(a))],lo(len(a)),dr(len(a)))
    b=lead(B,S,V);s.add(b,[arp(c,S,6) for c in P(len(b))],[low(c,S,1,FLOOR if i%4<3 else HOUSE2) for i,c in enumerate(P(len(b)))],dr(len(b)))
    x=box(key,S)*2;s.add(x,[stabs(c,S,(0,8),5) for c in('F','G','Em','Am') for c in[tr(c,key)]],[low(tr(c,key),S,0,'b-------o---f---') for c in('F','G','Em','Am')],[drums(d,S) for d in('x...............','....h.......h...','....h...h...h.h.','k.k.k.k.ssssssss')])
    return s
NM=['C','Cs','D','Ds','E','F','Fs','G','Gs','A','As','B']
def tr(c,k):
    m=re.match(r'([A-G]s?)(m?)$',c);return NM[(N[m[1]]+k)%12]+m[2]
L=lambda t:[x.strip() for x in t.strip().split('|')]
arpbar='Fs4:1 Fs5:1 Cs5:1 Fs5:1 Cs4:1 Fs5:1 Cs5:1 Fs5:1 '*2
SONGS={}
# race 1: the original is a slow F sharp, C sharp, F sharp, G sharp over a rolling pattern
SONGS[0]=build(7,6,['B','Cs','Asm','Dsm'],L('''Fs5:3 Fs5:3 Gs5:2 Fs5:4 Cs5:4|Cs5:3 Ds5:3 F5:6 Gs5:4|Fs5:3 F5:3 Cs5:6 r4|Ds5:2 F5:2 Fs5:4 Gs5:4 As5:4|Cs6:6 As5:2 Gs5:4 Fs5:4|Gs5:3 F5:3 Cs5:6 Ds5:2 F5:2|Fs5:3 Cs5:3 Fs5:2 Gs5:3 Fs5:3 Gs5:2|As5:4 Gs5:4 Fs5:8'''),
 L('''Ds5:2 Fs5:2 Cs6:4 As5:2 Fs5:2 Gs5:4|F5:2 Gs5:2 Cs6:4 Gs5:2 F5:2 Cs5:4|Cs5:2 F5:2 As5:4 Gs5:2 F5:2 Fs5:4|Fs5:3 Gs5:3 As5:6 r4|Ds5:2 Fs5:2 Cs6:4 As5:2 Fs5:2 Gs5:4|F5:2 Gs5:2 Cs6:4 Ds6:2 Cs6:2 Gs5:4|As5:3 As5:3 Gs5:2 Fs5:3 F5:3 Cs5:2|Fs5:12 r4'''),hook=[arpbar]*4)
# race 2: the famous climbing tune
a1='r2 Ds5:2 Gs5:2 B5:2 Cs6:4 B5:2 Gs5:2|Cs6:4 B5:2 Gs5:2 Cs6:4 B5:2 Fs5:2|Fs5:2 Gs5:2 Ds5:8 r4|'
SONGS[1]=build(6,11,['E','Fs','Dsm','Gsm'],L(a1+'r4 As4:2 As4:2 B4:4 r4|'+a1+'Ds5:2 Ds5:2 Fs5:4 Gs5:8'),
 L('''Fs5:3 Ds5:3 Cs5:8 r2|Fs5:2 Ds5:3 Cs5:3 B4:8|Gs5:3 Fs5:3 Ds5:8 r2|Ds5:2 Cs5:3 B4:3 Cs5:8|B5:3 Gs5:3 Fs5:8 r2|Cs6:2 B5:3 Gs5:3 Fs5:8|As5:3 Gs5:3 Fs5:2 Ds5:4 Fs5:4|Gs5:12 r4'''))
# race 3: three notes going round and round over a beat of four
SONGS[2]=build(6,2,['G','A','Fsm','Bm'],L('''B4:2 Cs5:2 A4:2 B4:2 Cs5:2 A4:2 B4:2 Cs5:2|A4:2 B4:2 Cs5:2 A4:2 B4:2 Cs5:2 A4:2 B4:2|Cs5:2 A4:2 B4:2 Fs5:4 E5:2 D5:2 Cs5:2|B4:6 r2 E5:2 D5:2 Cs5:2 B4:2|B5:2 Cs6:2 A5:2 B5:2 Cs6:2 A5:2 B5:2 Cs6:2|A5:2 B5:2 Cs6:2 A5:2 E5:2 Fs5:2 A5:4|Fs5:2 E5:2 Cs5:2 E5:2 Fs5:4 A5:4|B5:8 r8'''),
 L('''E5:4 D5:2 Cs5:2 B4:2 Cs5:2 B4:2 Cs5:2|D5:2 D5:2 D5:4 r2 Fs5:2 E5:2 D5:2|Cs5:3 D5:3 E5:2 Fs5:8|D5:3 Cs5:3 B4:10|Fs5:4 G5:2 Fs5:2 E5:2 Fs5:2 E5:2 D5:2|E5:3 Fs5:3 A5:8 r2|Fs5:3 E5:3 Cs5:2 E5:4 Fs5:4|B5:12 r4'''),stab=RP3)
# race 4, the cheese rave: the quick run up to the high note
SONGS[3]=build(7,2,['G','A','Bm','Fsm'],L('''r2 As4:1 B4:1 Cs5:1 B4:1 Cs5:1 D5:1 Fs5:6 r2|D5:4 B4:8 r2 B4:2|D5:4 A4:8 r2 A4:2|B4:3 Cs5:3 D5:10|r2 As4:1 B4:1 Cs5:1 B4:1 Cs5:1 D5:1 Fs5:4 A5:4|E5:4 Cs5:8 r2 Cs5:2|D5:3 E5:3 Fs5:2 B5:4 A5:4|Fs5:6 E5:2 D5:8'''),
 L('''B4:3 D5:3 Fs5:2 Fs5:6 E5:2|E5:3 Cs5:3 A4:8 r2|D5:3 Fs5:3 A5:2 B5:4 A5:4|Fs5:12 r4|G5:3 Fs5:3 D5:2 B4:4 D5:4|E5:3 E5:3 Fs5:2 E5:4 Cs5:4|D5:2 D5:2 r2 D5:2 Fs5:2 Fs5:2 A5:4|B5:8 A5:4 Cs6:4'''))
# race 5, silly: climbs, falls over, and gets faster all the time (three ticks a step, the engine speeds up)
tw='C5:1 Cs5:1 D5:1 Ds5:1 D5:1 Cs5:1 '
SONGS[4]=build(6,5,['As','C','Am','Dm'],L('''r2 C5:2 F5:2 G5:2 A5:2 As5:4 As5:2|A5:6 r4 C5:2 F5:2 G5:2|A5:2 As5:4 As5:2 A5:2 F5:2 G5:4|F5:2 G5:2 D5:6 r6|r2 C5:2 F5:2 G5:2 A5:2 As5:4 C6:2|D6:4 C6:4 A5:4 G5:4|A5:2 As5:2 A5:2 G5:2 F5:4 E5:4|F5:12 r4'''),
 L(tw+tw+'C5:2 r2|G5:2 r2 E5:2 r2 C5:2 E5:2 G5:4|'+tw+tw+'C5:4|A5:2 F5:2 D5:4 A4:4 r4|'+tw.replace('5:','6:').replace('C6','C6')+tw+'C5:4|E5:2 G5:2 C6:4 As5:2 A5:2 G5:4|A5:3 G5:3 F5:2 E5:4 D5:4|F5:4 C5:4 F5:4 r4'))
# race 6: the stomping A sharp, fast, with a broken beat
s1='As4:2 As4:1 r1 As4:2 As4:1 r1 As4:2 C5:2 Cs5:4|As4:2 As4:1 r1 As4:2 As4:1 r1 As4:2 Gs4:2 F4:4|'
run='Ds6:1 Cs6:1 As5:1 Gs5:1 Fs5:1 F5:1 Ds5:1 F5:1 Fs5:1 Gs5:1 As5:1 Cs6:1 Ds6:1 F6:1 Ds6:1 Cs6:1'
SONGS[5]=build(5,1,['Fs','Gs','Fm','Asm'],L(s1+'As4:2 As4:1 r1 As4:2 As4:1 r1 As4:2 C5:2 Cs5:4|Ds5:4 Cs5:4 As4:8|'+s1.replace('As4','As5').replace('C5','C6').replace('Cs5','Cs6').replace('Gs4','Gs5').replace('F4','F5')+'Cs6:4 C6:4 Gs5:4 F5:4|As5:12 r4'),
 L(run+'|Ds6:4 C6:4 Gs5:8|'+run+'|As5:4 Cs6:4 F5:8|Fs5:3 Gs5:3 As5:2 Cs6:8|C6:3 Ds6:3 C6:2 Gs5:8|Gs5:3 F5:3 Gs5:2 C6:4 Gs5:4|As5:12 r4'),dk=BR)
# after the last race
SONGS[6]=build(7,6,['B','Cs','Dsm','Asm'],L('''As4:3 As4:1 As4:2 As4:2 Gs4:4 Gs4:4|Gs4:3 Gs4:1 Gs4:2 Gs4:2 Fs4:2 Cs5:2 Ds5:4|Ds5:3 Cs5:1 B4:2 As4:2 Gs4:2 Fs4:2 F4:2 Fs4:2|Cs5:4 r4 Cs5:4 r4|As5:3 As5:1 As5:2 As5:2 Gs5:4 Gs5:4|Gs5:3 Gs5:1 Gs5:2 Gs5:2 Fs5:2 Cs6:2 Ds6:4|Ds6:2 As5:1 Gs5:1 Fs5:2 Gs5:2 As5:4 Fs5:4|Gs5:4 As5:4 Cs6:8'''),
 L('''Ds5:1 F5:1 Fs5:1 Gs5:1 As5:1 Gs5:1 Fs5:1 F5:1 Ds5:4 Fs5:4|F5:1 Fs5:1 Gs5:1 As5:1 Cs6:1 As5:1 Gs5:1 Fs5:1 F5:4 Gs5:4|As5:2 Fs5:2 Ds5:2 As5:2 Fs5:2 Ds5:2 B5:4|Cs6:8 r8'''))
# title: our own melody, a music box first, then the beat
def title():
    S=7;s=Song(S,0);P=['F','G','Em','Am'];tn=['E5:4 G5:2 C6:6 B5:4','G5:6 E5:2 C5:4 D5:4']
    s.add(box(0,S)*2,[stabs(c,S,(0,),5) for c in P],[low(c,S,0,'b---------------') for c in P],[drums(d,S) for d in('x','....h.......h...','h...h...h...h...','k.k.k.k.ssssssss')])
    s.loop=4
    A=tn+['E5:4 G5:2 C6:6 D6:4','B5:6 G5:2 A5:8']+tn+['G5:3 E5:3 G5:2 B5:4 D6:4','C6:12 r4']
    s.add(lead(A,S,10),[stabs(c,S,RP) for c in P*2],[low(c,S,1,HOUSE if i%4<3 else HOUSE2) for i,c in enumerate(P*2)],[drums(DX if i==0 else DF if i==7 else D1 if i%2==0 else D2,S) for i in range(8)])
    B=L('A5:3 A5:3 C6:2 A5:4 G5:4|B5:3 A5:3 G5:2 D5:8|G5:3 G5:3 B5:2 G5:4 E5:4|C6:3 B5:3 A5:10|A5:3 A5:3 C6:2 D6:4 C6:4|B5:3 C6:3 D6:2 G5:8|E6:4 D6:4 B5:4 G5:4|A5:12 r4')
    s.add(lead(B,S,10),[arp(c,S) for c in P*2],[low(c,S,1,FLOOR if i%4<3 else HOUSE2) for i,c in enumerate(P*2)],[drums(DX if i==0 else DF if i==7 else D1 if i%2==0 else D2,S) for i in range(8)])
    return s
SONGS[8]=title()
def raid():
    s=Song(1,0);up=[(k,3,8) for k in range(37,49)]+[(k,3,8) for k in range(48,36,-1)];s.S=1
    s.v[0]=[up,up,[(37,8,11),(37,8,8),(37,16,5),(37,16,3),(0,48,0)]];s.v[1]=[[(k,d,6) for k,d,_ in up]]*2+[[(32,8,9),(32,8,7),(29,16,5),(29,16,2),(0,48,0)]]
    k=[(37,1,1),(25,1,1),(18,1,1),(13,1,1),(0,14,1)];s.v[2]=[k*4]*2+[[(37,1,1),(25,1,1),(13,44,1),(0,50,1)]]
    s.v[3]=[[(1,18,0),(6,1,8),(8,3,5),(1,14,0)]*2]*2+[DR['x']+[(1,72,0)]];s.end=True;return s
SONGS[9]=raid()

DIV={4:0}
HEAD=[(0xB0,0x08,0x08),(0x70,0x08,0x08),(0xFF,0x00,0x08),(0x30,0x00,0x08)]
SILLY=4
def enc(v,ev,vol=None):
    o=bytearray()
    for n,d,x in ev:
        if v!=2 and n==0:pass                       # a rest needs no volume on the two melody voices
        elif v!=2 and x!=vol:o+=bytes([0x0E,x]);vol=x
        while d>0:
            q=min(d,255);o+=bytes([0xC1+n if v==3 else 0x80+n,q]);d-=q
    return bytes(o),vol
def units(bar):
    u=[[]]
    for e in bar:
        if e is None:u.append([])
        else:u[-1].append(e)
    return [tuple(x) for x in u if x]
def silly(bar):
    """three ticks a step instead of six frames: halve, keep every event at least one tick"""
    out=[];t=0;pos=0
    for e in bar:
        if e is None:out.append(e);continue
        n,d,x=e
        t+=d;q=t//2-pos
        if q>0:out.append((n,q,x));pos+=q
    return out
def main():
    from collections import Counter
    data={(k,v):[units(silly(b) if k==SILLY else b) for b in s.v[v]] for k,s in SONGS.items() for v in range(4)}
    use=Counter()
    for (k,v),bars in data.items():
        for b in {tuple(b) for b in bars}:
            for u in b:use[(3 if v==3 else 2 if v==2 else 0,u)]+=1
    small={};ph={}                                  # small pieces, then whole bars
    def bar(v,b):
        c=3 if v==3 else 2 if v==2 else 0;o=[];vol=None
        for u in b:
            e,_=enc(v,u);p,nv=enc(v,u,vol);n=use[(c,u)]
            if n*len(p)>3*n+len(e)+1:o.append((small.setdefault(e,f'mm_bit_{len(small):03d}'),));vol=None
            else:o.append(p);vol=nv
        return tuple(o)
    txt=['; MILADY MADNESS: songs made by work/mm/songs.py. Remixes of the original race tunes, plus our own little melody.'];tot=0
    for (k,v),bars in data.items():
        s=SONGS[k];h=HEAD[v];lp=getattr(s,'loop',0);bs=[bar(v,b) for b in bars];i=0
        txt.append(f'mm_song{k}_{v}:\n    .byte ${h[0]:02X}, ${h[1]:02X}, ${h[2]:02X}');tot+=6
        while i<len(bs):
            if i==lp:txt.append(f'mm_song{k}_{v}_loop:')
            j=i+1
            while j<len(bs) and bs[j]==bs[i] and j!=lp and not(k==SILLY and v==0 and j%4==0):j+=1
            if k==SILLY and v==0 and i%4==0:txt.append('    .byte SEQ_ACCELERATE');tot+=1
            txt.append(f"    seq_repeat {j-i}, {ph.setdefault(bs[i],f'mm_bar_{len(ph):03d}')}");tot+=4;i=j
        txt.append('    seq_end' if getattr(s,'end',False) else f'    seq_jump mm_song{k}_{v}_loop')
    hx=lambda b:'    .byte '+', '.join(f'${x:02X}' for x in b)
    for b,l in ph.items():
        txt.append(l+':');run=b''
        for p in b:
            if isinstance(p,tuple):
                if run:txt.append(hx(run));tot+=len(run);run=b''
                txt.append(f'    .byte SEQ_BIT\n    .word {p[0]}');tot+=3
            else:run+=p
        if run:txt.append(hx(run));tot+=len(run)
        txt.append('    seq_return');tot+=1
    for b,l in small.items():txt.append(f'{l}:\n{hx(b)}, SEQ_BIT_END');tot+=len(b)+1
    open(OUT+'songs.s','w',newline='\n').write('\n'.join(txt)+'\n');print('bars',len(ph),'small pieces',len(small),'bytes',tot)
    fr={k:[[e for b in v for e in b if e] for v in s.v] for k,s in SONGS.items()}
    fr[SILLY]=[[e for b in v for e in silly(b) if e] for v in SONGS[SILLY].v]
    print({k:(len(s.v[0]),round(sum(e[1] for b in s.v[0] for e in b if e)/60,1)) for k,s in SONGS.items()})
    json.dump({'songs':fr},open('songs.json','w'))
if __name__=='__main__':main()
