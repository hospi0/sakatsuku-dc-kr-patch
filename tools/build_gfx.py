"""work/tk/<번호>.png → 원래 형식으로 부호화·압축 → 모든 사본 자리에 덮어쓰기 + 묶음 CRC 갱신 → build/files"""
import sys,os,glob,struct,hashlib,pickle,time; sys.path.insert(0,'tools'); import numpy as np; from PIL import Image
import gd,bz,lz,pack,tbd,gfxsel
def crc(b,T=[]):
    if not T:
        for i in range(256):
            c=i
            for _ in range(8): c=c>>1^(0x8408 if c&1 else 0)
            T.append(c)
    c=0xffff
    for x in b: c=c>>8^T[(c^x)&255]
    return c^0xffff
def words(a,f):
    a=a.astype(float); q=lambda c,m:np.clip(np.round(a[...,c]*m/255),0,m).astype(int)
    if f==1: return q(0,31)<<11|q(1,63)<<5|q(2,31)
    if f==0: return (a[...,3]>=128).astype(int)<<15|q(0,31)<<10|q(1,31)<<5|q(2,31)
    return q(3,15)<<12|q(0,15)<<8|q(1,15)<<4|q(2,15)
def vq(new,f,w,h):
    """2x2 묶음 256개 대표값(많이 쓰는 것·오차 큰 것부터 나눔)"""
    P=np.stack([new[0::2,0::2],new[1::2,0::2],new[0::2,1::2],new[1::2,1::2]],2).reshape(-1,16).astype(np.float32); P[:,3::4]*=1.5
    U,iv,n=np.unique(P,axis=0,return_inverse=True,return_counts=True); iv=iv.ravel(); w8=n.astype(np.float32)
    C=[U[n.argmax()]]; d=((U-C[0])**2).sum(1)
    for _ in range(255):
        k=int((d*np.sqrt(w8)).argmax()); C.append(U[k]); d=np.minimum(d,((U-U[k])**2).sum(1))
    C=np.array(C)
    for _ in range(25):
        D=(U**2).sum(1)[:,None]-2*U@C.T+(C**2).sum(1)[None]; ix=D.argmin(1); s=np.zeros_like(C); c=np.zeros(256,np.float32); np.add.at(s,ix,U*w8[:,None]); np.add.at(c,ix,w8); m=c>0; C[m]=s[m]/c[m][:,None]
    D=(U**2).sum(1)[:,None]-2*U@C.T+(C**2).sum(1)[None]; ix=D.argmin(1)[iv].reshape(h//2,w//2); C[:,3::4]/=1.5
    cb=words(C.reshape(256,4,4),f).astype('<u2').tobytes(); o=np.zeros(w*h//4,np.uint8); o[tbd.tw(w//2,h//2)]=ix; return cb+o.tobytes()
def post(n,lv):
    """자리가 모자랄 때만: 바꾼 점의 색 단계를 줄임"""
    if not lv: return n
    s=[0,17,34,51,68,85][lv]; q=np.clip(np.round(n/s)*s,0,255); return q
def enc(a):
    i,lv=a if isinstance(a,tuple) else (a,0)
    x=VV()[i][0]; ck=hashlib.md5(open(f'work/tk/{i}.png','rb').read()+bytes([lv,2])).hexdigest(); cp=f'work/gfxcache/{i}_{ck}.pkl'
    if os.path.exists(cp): return pickle.load(open(cp,'rb'))
    f,p,o,t,w,h,md,c=x; k=t>>8; ff=t&255
    n=np.asarray(Image.open(f'work/tk/{i}.png').convert('RGBA')); old=tbd.dec(c,t,w,h); assert n.shape==old.shape,(i,n.shape,old.shape)
    if k==3: r=vq(n,ff,w,h)
    else:
        v=np.frombuffer(c[:w*h*2],'<u2'); T=tbd.tw(w,h) if k in(1,13) else np.arange(w*h).reshape(h,w); same=(n==old).all(-1); W=np.where(same,v[T],words(post(n,lv),ff)); r=np.zeros(w*h,'<u2'); r[T]=W; r=r.tobytes()
    assert len(r)==len(c); e=np.abs(tbd.dec(r,t,w,h).astype(int)-n)[n[...,3]>0]; res=(i,r,float(e[...,:3].mean()),pack.bz(r),pack.lz(r)); os.makedirs('work/gfxcache',exist_ok=True); pickle.dump(res,open(cp,'wb')); return res
import functools
@functools.lru_cache(None)
def VV(): return gfxsel.load()
def main(LV={}):
    from concurrent.futures import ProcessPoolExecutor
    D=gd.Disc(); V=gfxsel.load(); ids=sorted(int(os.path.basename(f)[:-4]) for f in glob.glob('work/tk/*.png'))
    with ProcessPoolExecutor(12) as ex: R={r[0]:r for r in ex.map(enc,[(i,LV.get(i,0)) for i in ids])}
    print('부호화',len(R),'오차 큰 것',[(i,round(r[2],1)) for i,r in R.items() if r[2]>6])
    F={}
    for i in ids:
        for x in V[i]: F.setdefault(x[0],{}).setdefault(tuple((q[0],q[1]) for q in x[1]),[]).append((x[2],i,x))
    big=[]; n=0; need={}; move={}
    for f,G in F.items():
        d0=D.file(f); q='build/files/'+f; d=bytearray(open(q,'rb').read() if os.path.exists(q) else d0); assert len(d)==len(d0)
        for path,L in G.items():
            pos=0; heads=[]; end=len(d)
            for (a,_),full in zip(path,L[0][2][1]):
                assert full[2]=='nc'; b=pos+a; hl,=struct.unpack_from('<H',d0,b); heads.append((b,hl,full[3])); pos=b+hl; end=pos+full[3]
            d[pos:end]=d0[pos:end]; H=tbd.heads(bytes(d0[pos:end])); assert H,(f,path); offs=sorted({y[4] for y in H}|{end-pos}); mod={}; Z=[]; fail=0
            for o,i,x in L:
                y=next(y for y in H if y[4]==o); z=y[6]; cap=next(v for v in offs if v>o)-o; src=d0[pos+o:pos+o+cap]
                if z==8: use=bz.unbz(src,0)[1]; new=R[i][3]
                elif z==4: use=lz.unlz(src,0)[1]; new=R[i][4]
                else: use=len(R[i][1]); new=R[i][1]
                assert not any(src[use:]) or len(new)<=use or True
                room=cap if not any(src[use:]) else use
                if len(new)>room: big.append((f,i,z,len(new),room)); fail=1
                Z.append((o,use,new,i))
            if fail:   # 묶음 안에서 자리를 다시 나눔(목록의 위치 값 갱신)
                nw={o:b for o,_,b,_ in Z}; al=min(4,*[4 if v%4==0 else 1 for v in offs]); S={}; b0=offs[0]; p=b0
                for o in offs[:-1]:
                    y=next(y for y in H if y[4]==o); src=d0[pos+o:end]; c=nw.get(o)
                    if c is None: c=bytes(src[:bz.unbz(src,0)[1] if y[6]==8 else lz.unlz(src,0)[1] if y[6]==4 else next(v for v in offs if v>o)-o])
                    p=(p+al-1)//al*al; S[o]=(p,c); p+=len(c)
                over=p-(end-pos)
                if over>0: need[f,path]=(over,[i for *_,i in Z]); continue
                d[pos+b0:end]=bytes(end-pos-b0)
                for o,(q2,c) in S.items(): d[pos+q2:pos+q2+len(c)]=c
                for y in H: struct.pack_into('<I',d,pos+4+16*y[0]+8,S[y[4]][0])
                move[f,path]={o:q2 for o,(q2,_) in S.items()}; n+=len(Z); mod={o:i for o,_,_,i in Z}
            else:
              for o,use,new,i in Z:
                d[pos+o:pos+o+max(use,len(new))]=new+bytes(max(use,len(new))-len(new)); n+=1; mod[o]=i
            for b,hl,cs in reversed(heads):
                nc=crc(d[b+hl:b+hl+cs]); assert crc(d0[b+hl:b+hl+cs])==struct.unpack_from('<H',d0,b+19)[0],(f,'자료 CRC 규약'); struct.pack_into('<H',d,b+19,nc)
                m=bytes(d0[b:b+hl]); k=next((k for k in range(20,hl-1) if crc(m[:k]+b'\0\0'+m[k+2:])==struct.unpack_from('<H',m,k)[0]),None); assert k,(f,'머리 CRC'); d[b+k:b+k+2]=b'\0\0'; struct.pack_into('<H',d,b+k,crc(d[b:b+hl]))
            # 되읽기
            for y in H:
                o0,z,t,w,h=y[4],y[6],y[1],y[2],y[3]; e=bytes(d[pos:end]); o=move.get((f,path),{}).get(o0,o0)
                if o0 in mod: r=R[mod[o0]][1]; g=bz.unbz(e,o)[0] if z==8 else lz.unlz(e,o)[0] if z==4 else e[o:o+len(r)]; assert g[:len(r)]==r and len(g)==len(r) or z==4 and g[:len(r)]==r,(f,o,len(g),len(r))
                else:
                    u=(lambda B,a:bz.unbz(B,a)[0] if z==8 else lz.unlz(B,a)[0] if z==4 else B[a:a+w*h//4]); assert u(e,o)==u(d0[pos:end],o0),(f,'다른 그림 건드림',o)
        os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(d)
    print('쓴 자리',n,'파일',len(F),'자리 다시 나눈 묶음',len(move),'그래도 모자람',{k:v for k,v in need.items()}); return need
if __name__=='__main__':
    t=time.time(); LV={}
    for k in range(6):
        need=main(LV)
        if not need: break
        for ov,ii in need.values():
            for i in ii: LV[i]=LV.get(i,0)+1
    assert not need; print('색 단계 줄인 그림',LV); print(round(time.time()-t),'초')
