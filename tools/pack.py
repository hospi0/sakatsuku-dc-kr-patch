# -*- coding: utf-8 -*-
"""압축기(최소 길이): bz=8비트 창 128, lz=16비트 창 256워드"""
import numpy as np
def runs(a,W):
    """거리별 이어지는 길이의 최댓값과 그 거리"""
    n=len(a); best=np.zeros(n,int); bd=np.zeros(n,int); s=np.zeros(n,int); sd=np.zeros(n,int); idx=np.arange(n)
    for d in range(1,min(W,n-1)+1):
        ne=np.nonzero(a[d:]!=a[:-d])[0]+d; nx=np.append(ne,n)
        k=np.searchsorted(ne,idx[d:]); r=np.zeros(n,int); r[d:]=nx[k]-idx[d:]
        m=r>best; best[m]=r[m]; bd[m]=d
        if d==16: s,sd=best.copy(),bd.copy()
    if n-1<16: s,sd=best.copy(),bd.copy()
    return best,bd,s,sd
def bz(b,mx=256):
    a=np.frombuffer(b,np.uint8); n=len(a); L,D,S,E=runs(a,128); L=np.minimum(L,mx).tolist(); S=np.minimum(S,9).tolist(); D=D.tolist(); E=E.tolist()
    c=[0]*(n+1); t=[0]*n
    for i in range(n-1,-1,-1):
        x=9+c[i+1]; k=0
        if S[i]>=2 and 9+c[i+S[i]]<x: x=9+c[i+S[i]]; k=1
        if L[i]>=2 and 17+c[i+L[i]]<x: x=17+c[i+L[i]]; k=2
        c[i]=x; t[i]=k
    T=[]; i=0
    while i<n:
        if t[i]==0: T.append((1,b[i:i+1])); i+=1
        elif t[i]==1: T.append((0,bytes([(32-E[i])<<3|(S[i]-2)]))); i+=S[i]
        else: T.append((0,bytes([128-D[i],L[i]-1]))); i+=L[i]
    T.append((0,b'\0\0')); o=bytearray()
    for j in range(0,len(T),8): g=T[j:j+8]; o.append(sum(f<<q for q,(f,_) in enumerate(g))); o+=b''.join(x for _,x in g)
    return bytes(o)
def lz(b,mx=256):
    a=np.frombuffer(b,'>u2'); n=len(a); L,D,_,_=runs(a,256); L=np.minimum(L,mx).tolist(); D=D.tolist(); T=[]; i=0
    while i<n:
        if L[i]>=2: T.append((0,bytes([(-D[i])&255,L[i]-1]))); i+=L[i]
        else: T.append((1,b[2*i:2*i+2])); i+=1
    T.append((0,b'\0\0')); o=bytearray()
    for j in range(0,len(T),16): g=T[j:j+16]; v=sum(f<<q for q,(f,_) in enumerate(g)); o+=v.to_bytes(2,'big'); o+=b''.join(x for _,x in g)
    return bytes(o)
if __name__=='__main__':
    import pickle,sys; sys.path[:0]=['tools']; from bz import unbz; from lz import unlz
    Z=pickle.load(open('work/comp.pkl','rb'))
    for k in ['CMDSTDM.SPR@0','PRACTICE.SPR@0','NAME.BIN@90ec','DROOM01.BIN@59c4','DROOM01.BIN@9614','TITLE.BIN@478cc','TOWNSEL.BIN@2f224','DROOM03.BIN@9220','TOWNSEL.BIN@3328c']:
        f,p=k.split('@'); v=next(x for x in Z[f] if x[0]==int(p,16)); d=open('work/disc/'+f,'rb').read()
        if v[3]=='bz':
            # 원본이 쓴 가장 긴 길이·거리
            q=v[0]; n=0; M=0;e=0
            while n<len(v[2]):
                fl=d[q]; q+=1
                for i in range(8):
                    if n>=len(v[2]): break
                    c=d[q]; q+=1
                    if fl>>i&1: n+=1
                    elif c&128: n+=(c&7)+2
                    else: M=max(M,d[q]+1); n+=d[q]+1; q+=1
            z=bz(v[2]); ok=unbz(z)[0]==v[2]
        else: M='';z=lz(v[2]); ok=unlz(z)[0]==v[2]
        print(k,'원본',v[1]-v[0],'새',len(z),ok,'원본 최대 길이',M,'뒤',d[v[1]:v[1]+8].hex())
