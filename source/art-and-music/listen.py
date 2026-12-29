"""listen.py: plays songs.json the way the NES does (4 voices, its mixer) into r/song<k>.wav"""
import json,sys,numpy as np,wave,re
SR=44100;S=json.load(open('songs.json'))['songs'];CPU=1789773.
per=[0]+[int(x) for l in open('./mod/src/bank3/audio_tables.s').read().split('\n')[5:10] for x in re.findall(r'\d+',l.split(';')[0].split('.word')[1])]
NP=[4,8,16,32,64,96,128,160,202,254,380,508,762,1016,2034,4068]
rng=np.random.default_rng(1);r=1;b=[]
for _ in range(32767):b.append(r&1);f=(r^(r>>1))&1;r=(r>>1)|(f<<14)
LF=np.array(b,float)
def render(k,loops=1,pr=None):
    V=S[str(k)]
    if str(k)=='4':V=[[(q,d*2.3,x) for q,d,x in v] for v in V]
    n=int(sum(e[1] for e in V[0])*SR/60)+1;out=[]
    for v in range(4):
        y=np.zeros(n);t=0;ph=0.
        for q,d,x in V[v]:
            a,b=int(t*SR/60),int((t+d)*SR/60);t+=d;m=b-a;i=np.arange(m)
            if v<2:
                if q and x:f=CPU/16/(per[q]+1);p=(i*f/SR)%1;y[a:b]=(p<(.5 if v==0 else .25))*x
            elif v==2:
                if q:f=CPU/32/(per[q]+1);p=(ph+i*f/SR);ph=(p[-1]+f/SR)%1;st=np.floor((p%1)*32);y[a:b]=np.where(st<16,15-st,st-16);last=y[b-1]
                elif a:y[a:b]=7.5
            elif x:f=CPU/NP[q];y[a:b]=LF[((i+a)*f/SR).astype(int)%32767]*x
        out.append(y)
    p=out[0]+out[1];tn=out[2]/8227+out[3]/12241
    mix=np.where(p>0,95.88/(8128/np.maximum(p,1e-9)+100),0)+np.where(tn>0,159.79/(1/np.maximum(tn,1e-9)+100),0)
    # the console's soft low cut
    d=np.diff(mix,prepend=mix[0]);c=.996;import itertools
    z=np.fromiter(itertools.accumulate(d,lambda a,b:a*c+b),float,n);return z/np.abs(z).max()*.8
if __name__=='__main__':
    for k in(sys.argv[1:] or S):
        z=render(k);w=wave.open(f'r/song{k}.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((z*32767).astype('<i2').tobytes());w.close()
        rms=[round(float(np.sqrt((q**2).mean())),2) for q in np.array_split(z,8)];print(k,round(len(z)/SR,1),'s loud',rms)
