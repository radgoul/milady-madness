"""Small one-colour 'Milady Madness' lettering for the high score page: at most 65 tiles."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
for size in(27,26,25,24,23,22):
    m=Image.new('L',(120*4,72*4));d=ImageDraw.Draw(m);F=ImageFont.truetype('OLDENGL.TTF',size*4)
    d.text((60*4,20*4),'Milady',font=F,fill=255,anchor='mm');d.text((60*4,46*4),'Madness',font=F,fill=255,anchor='mm')
    g=(np.asarray(m.resize((120,72),Image.BOX))>120).astype(np.uint8)
    t=g.reshape(9,8,15,8).transpose(0,2,1,3).reshape(-1,64);ids={bytes(64):0};nt=[]
    for x in t:nt.append(ids.setdefault(x.tobytes(),len(ids)))
    if len(ids)-1<=65:break
print('size',size,'tiles',len(ids)-1)
M='./mod/src/mm/'
open(M+'logo_tiles.bin','wb').write(b''.join(np.packbits(np.frombuffer(k,np.uint8)).tobytes() for k in list(ids)[1:]).ljust(520,b'\0'))
S=np.zeros((11,32),int);S[0:9,9:24]=np.array(nt).reshape(9,15);s=[int(v)+0x26 if v else 0 for v in S.reshape(-1)[17:17+320]]
out=[];i=0
while i<320:
    j=i
    if s[i]==0:
        while j<320 and s[j]==0 and j-i<200:j+=1
        out.append(f'    chr_zero {j-i}')
    else:
        while j<320 and s[j] and j-i<8:j+=1
        out.append('    chr_lit '+', '.join(f'${v:02X}' for v in s[i:j]))
    i=j
open('logo_block.txt','w').write('\n'.join(out)+'\n')
