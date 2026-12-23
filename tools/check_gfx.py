"""build/files 에서 그림을 다시 풀어 work/tkout/<번호>.png 로 + 글 빌드 결과 보존 확인"""
import sys,os,pickle,struct; sys.path.insert(0,'tools'); import numpy as np; from PIL import Image
import gfxsel,tbd,bz,lz,glob,gd
V=gfxsel.load(); os.makedirs('work/tkout',exist_ok=True); bad=0
for f in glob.glob('work/tk/*.png'):
    i=int(os.path.basename(f)[:-4]); first=None
    for x in V[i]:
        d=open('build/files/'+x[0],'rb').read(); d0=gd.Disc().file(x[0]) if not first else None; p=0; e=len(d)
        for q in x[1]: h,=struct.unpack_from('<H',d,p+q[0]); p+=q[0]+h; e=p+q[3]
        b=d[p:e]
        if first is None:
            b0=d0[p:e]; k=next(y[0] for y in tbd.heads(b0) if y[4]==x[2]); 
        H=[y for y in tbd.heads(b) if (y[1],y[2],y[3])==(x[3],x[4],x[5])]; ok=[]
        for y in H:
            if first is not None and False: continue
            c=bz.unbz(b,y[4])[0] if y[6]==8 else lz.unlz(b,y[4])[0] if y[6]==4 else b[y[4]:y[4]+len(x[7])]; ok.append((y[0],c[:len(x[7])]))
        if first is None: first=next(c for n,c in ok if n==k)
        elif first not in [c for _,c in ok]: bad+=1; print('사본 다름',i,x[0])
    Image.fromarray(tbd.dec(first,*x[3:6])).save(f'work/tkout/{i}.png')
print('사본 다름 합',bad)
import re
for f in ['RECON','SCDRF','SEARCH','NEWCON']:
    a=np.frombuffer(open(f'build/files/FLOW_PRG/{f}.BIN','rb').read(),'u1'); b=np.frombuffer(open(f'work/files_text_bak/FLOW_PRG/{f}.BIN','rb').read(),'u1'); w=np.nonzero(a!=b)[0]; print(f,len(w),w[:1],w[-1:],{(q[0],q[4]) for v in V for x in v if x[0].endswith('/'+f+'.BIN') for q in x[1]})
