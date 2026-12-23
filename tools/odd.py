"""밉맵·작은 VQ·MCH 그림 훑어보기 → work/pv/m*.png"""
import sys; sys.path.insert(0,'tools'); import numpy as np,gd,tbd,bz,lz,gfxsel,struct
from PIL import Image,ImageDraw
D=gd.Disc(); V=gfxsel.load(); ims=[]; cache={}
for i,v in enumerate(V):
    f,p,o,t,w,h,md,c=v[0]
    if tbd.dec(c,t,w,h) is not None: continue
    d=cache.setdefault(f,D.file(f)); pos=0
    for q in p: hl,=struct.unpack_from('<H',d,pos+q[0]); pos+=q[0]+hl
    y=next(y for y in tbd.heads(d[pos:]) if y[4]==o); s=d[pos+o:pos+o+400000]; b=bz.unbz(s)[0] if y[6]==8 else lz.unlz(s)[0] if y[6]==4 else s
    k=t>>8; ff=t&255
    if k==2:
        of=(w*h-1)//3*2+(2 if y[6] else 6)
        if len(b)<of+w*h*2: of=len(b)-w*h*2
        a=np.frombuffer(b[of:of+w*h*2],'<u2')[tbd.tw(w,h)]
    else:
        n=256 if k!=16 else (16 if w<=16 else 32 if w<=32 else 128 if w<=64 else 256); cb=np.frombuffer(b[:n*8],'<u2').reshape(n,4); of=n*8+(((w*h//4-1)//3+1) if k==4 else 0); ix=np.frombuffer(b[of:of+w*h//4],'u1').astype(int)
        if len(ix)<w*h//4: print('짧음',i); continue
        q=cb[ix[tbd.tw(w//2,h//2)]%n]; a=np.zeros((h,w),int); a[0::2,0::2]=q[...,0]; a[1::2,0::2]=q[...,1]; a[0::2,1::2]=q[...,2]; a[1::2,1::2]=q[...,3]
    ims.append((i,Image.fromarray(tbd.px(a,ff).astype('u1'))))
for f in [f for f in D.F if 'MCH' in f and f.endswith('.TBD')]:
    d=D.file(f)
    for j in range(d[0]):
        t,w,h,o,k=struct.unpack_from('<IHHII',d,4+16*j); c=d[o:o+2048+w*h//4]
        if w<8 or w>1024 or h>1024 or len(c)<2048+w*h//4: continue
        ims.append((f[-9:-4]+str(j),Image.fromarray(tbd.dec(c,0x300|(t&255),w,h))))
print(len(ims)); W=None; pg=-1; ims.sort(key=lambda x:-min(256,x[1].size[1]))
def new():
    global W,dr,pg,X,Y,rh; W=Image.new('RGB',(1980,2200),(70,0,70)); dr=ImageDraw.Draw(W); pg+=1; X=Y=rh=0
new()
for i,im in ims:
    if max(im.size)>256: im.thumbnail((256,256))
    if X+im.size[0]>1980: X=0; Y+=rh+12; rh=0
    if Y+im.size[1]+12>2200: W.save(f'work/pv/m{pg}.png'); new()
    W.paste(im,(X,Y+11),im); dr.text((X,Y),str(i),fill=(255,255,0)); X+=im.size[0]+3; rh=max(rh,im.size[1])
W.save(f'work/pv/m{pg}.png'); print(pg)
