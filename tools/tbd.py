"""TBD/DAT 그림 = <개수> + 16B×n <형식 u32(하위 0x01xx~0x03xx, 상위비트 0x80), 폭 u16, 높이 u16, 위치 u32, 번호 u32>. 형식: 바이트0=화소(0 1555,1 565,2 4444) 바이트1=1 트위들,3 VQ,9 줄 그대로"""
import sys,struct,hashlib,numpy as np; sys.path.insert(0,'tools'); import gd,zar,bz,lz
from functools import lru_cache
def heads(d,s=0):
    if len(d)<20: return []
    n,=struct.unpack_from('<I',d,s)
    if not 0<n<400 or s+4+16*n>len(d): return []
    r=[]
    for i in range(n):
        t,w,h,o,k=struct.unpack_from('<IHHII',d,s+4+16*i)
        if t==0xFFFFFFFF or w==0xFFFF: continue
        if t>>28 not in(0,4,8) or t>>16&0xfff or (t>>8&0xff) not in(1,2,3,4,5,6,7,8,9,13,16) or w not in(8,16,32,64,128,256,512,1024) or h not in(8,16,32,64,128,256,512,1024) or s+o>=len(d): return []
        r.append((i,t&0xffff,w,h,o,k,t>>28))
    return r
@lru_cache(None)
def tw(w,h):
    m=min(w,h); y,x=np.mgrid[0:h,0:w]; r=np.zeros((h,w),int); a,b=x%m,y%m
    for i in range(11): r|=((b>>i&1)<<(2*i))|((a>>i&1)<<(2*i+1))
    return r+(x//m+y//m)*m*m
def px(v,f):
    v=v.astype(int)
    if f==1: return np.stack([(v>>11)*255//31,(v>>5&63)*255//63,(v&31)*255//31,v*0+255],-1)
    if f==0: return np.stack([(v>>10&31)*255//31,(v>>5&31)*255//31,(v&31)*255//31,(v>>15)*255],-1)
    return np.stack([(v>>8&15)*17,(v>>4&15)*17,(v&15)*17,(v>>12)*17],-1)
def dec(b,t,w,h):
    f,k=t&0xff,t>>8
    if k==3:
        cb=np.frombuffer(b[:2048],'<u2').reshape(256,4); ix=np.frombuffer(b[2048:2048+w*h//4],np.uint8)[tw(w//2,h//2)]; q=cb[ix]; v=np.zeros((h,w),int); v[0::2,0::2]=q[...,0]; v[1::2,0::2]=q[...,1]; v[0::2,1::2]=q[...,2]; v[1::2,1::2]=q[...,3]
    elif k in(1,13): v=np.frombuffer(b[:w*h*2],'<u2')[tw(w,h)]
    elif k==9: v=np.frombuffer(b[:w*h*2],'<u2').reshape(h,w)
    else: return None
    return px(v,f).astype('u1')
def one(f):
    D=gd.Disc(); d=D.file(f); r=[]; BAD=[]; S=[((),d)]+[(p,b) for p,b,ok in zar.items(d)]
    for p,b in S:
        for i,t,w,h,o,k,z4 in heads(b):
            z={3:2048+w*h//4,4:2048+w*h//4*4//3+4}.get(t>>8,w*h*2); c=b[o:o+z]
            if z4==8: c=bz.unbz(b,o)[0]
            if z4==4:
                try: c=lz.unlz(b,o)[0]
                except Exception as e: c=b''
            if len(c)<z: BAD.append((f,p,i,hex(t),w,h,z4,len(c),z))
            c=c[:z]
            if len(c)==z: r.append((f,p,o,t,w,h,hashlib.md5(c).hexdigest(),c))
    return r,BAD
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; import collections,pickle
    from PIL import Image,ImageDraw
    D=gd.Disc(); fs=[f for f in D.F if not f.startswith(('BCAST','SSONG','SOUND','DP','GAME/BIND'))]
    with ProcessPoolExecutor(10) as e: Q=list(e.map(one,fs)); R=[x for r,_ in Q for x in r]; B=[x for _,b in Q for x in b]; print('안 풀림',len(B),B[:8])
    U={}
    for x in R: U.setdefault(x[6],[]).append(x)
    print('그림',len(R),'고유',len(U),'파일',len({x[0] for x in R})); print(collections.Counter(hex(x[3]) for x in R)); print(collections.Counter(v[0][0].split('/')[0] for v in U.values())); pickle.dump(U,open('work/tbd.pkl','wb'))
    no=[f for f in fs if f.endswith('.TBD') and f not in {x[0] for x in R}]; print('못 읽은 TBD',len(no),no[:8])
    V=[v[0] for v in U.values() if v[0][4]*v[0][5]>=64*64]
    n=0
    for s in range(0,len(V),96):
        W=Image.new('RGB',(16*130,6*140),(60,0,60)); dr=ImageDraw.Draw(W)
        for q,x in enumerate(V[s:s+96]):
            a=dec(x[7],*x[3:6])
            if a is None: continue
            i=Image.fromarray(a); i.thumbnail((128,128)); W.paste(i,(q%16*130,q//16*140+11),i); dr.text((q%16*130,q//16*140),f'{s+q}')
        W.save(f'work/pv/tbd{n:02d}.png'); n+=1
    print('장',n)
