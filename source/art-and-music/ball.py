"""The Remilia smiley as a 16x16 rolling ball: 33 angles and an empty back, cleaned for tiny size."""
import numpy as np
from PIL import Image
im=np.asarray(Image.open('./art/smiley.jpg').convert('RGB')).astype(int);dark=im.max(2)<110
cx,cy,r=544,498,446;N=8;s=(np.arange(16*N)+.5)/(8*N)-1;X,Y=np.meshgrid(s,s);rr=X**2+Y**2;Z=np.sqrt(np.clip(1-rr,0,1))
px=lambda m:m.reshape(16,N,16,N).mean((1,3))
disc=px(rr<1)>.5;inner=px(rr<.745)>.5;ring=disc&~inner;core=px(rr<.60)>.5
def frame(ax,ay):
    x=X*np.cos(ax)-Z*np.sin(ax);z=X*np.sin(ax)+Z*np.cos(ax);y=Y*np.cos(ay)-z*np.sin(ay);z=Y*np.sin(ay)+z*np.cos(ay)
    k=1.17;u=np.clip(cx+x*r*k,0,im.shape[1]-1).astype(int);v=np.clip(cy+y*r*k,0,im.shape[0]-1).astype(int)
    return (px(dark[v,u]&(z>.1)&(x**2+y**2<.60))>.40)&core
a=np.pi/8;pos=[(0,0)]+[(k,0) for k in(-3,-2,-1,1,2,3)]+[(0,k) for k in(-3,-2,-1,1,2,3)]
pos+=[(i,j) for i in(-1,1) for j in(-1,1)]+[(i,j) for i in(-2,2) for j in(-1,1)]+[(i,j) for i in(-1,1) for j in(-2,2)]+[(i,j) for i in(-3,3) for j in(-1,1)]+[(i,j) for i in(-1,1) for j in(-3,3)]
A=.62  # smaller turns, so the face stays in view
fr=[frame(i*a*A,j*a*A) for i,j in pos]+[np.zeros((16,16),bool)]
shade=(px((X-.0+.22)**2+(Y+.25)**2>.80)>.5)&inner
base=np.where(ring,1,np.where(shade,3,2))*disc
def rock(p,q):
    i=2.2*np.sin((p-q)*np.pi/8);j=-.9+1.2*np.sin((p+q)*np.pi/8)
    return int(np.argmin([(a1-i)**2+(b1-j)**2 for a1,b1 in pos]))
lut=bytes(rock(c,w) for w in range(16) for c in range(16))
quad=lambda f:b''.join(np.packbits(f[y:y+8,x:x+8],axis=1).tobytes() for y,x in((0,0),(0,8),(8,0),(8,8)))
M='./mod/src/mm/'
open(M+'ball_a.bin','wb').write(quad((base&1)>0));open(M+'ball_b.bin','wb').write(quad((base&2)>0))
open(M+'ball_faces.bin','wb').write(b''.join(map(quad,fr)));open(M+'ball_roll.bin','wb').write(lut)
C=np.array([(120,120,120),(0,0,0),(234,206,20),(234,158,34)],np.uint8)
o=Image.new('RGB',(17*70,140))
for k,f in enumerate(fr):
    b=base.copy();b[f]=1;o.paste(Image.fromarray(C[b]).resize((64,64),0),(k%17*70,k//17*70))
o.save('faces.png');print(sorted({v for v in lut}))
