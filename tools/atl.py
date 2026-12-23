# -*- coding: utf-8 -*-
"""묶음 그림 명세 실행기. A(번호) 로 열고 c/r/t/fillbox 로 글자를 바꾼 뒤 done()"""
import sys; sys.path.insert(0,'tools'); import numpy as np, rgba
from rgba import put,grow,hfill,cvfill,over,cover,rows
OUT={}; SRC=[None]; BK=(0,0,0,255)
class A:
    def __init__(s,i,**d): s.i=i; s.I=SRC[0](i); s.O=s.I.copy(); s.d=dict(sh=BK,sho=(2,2),al='l',wg=700,slant=0,sx=1.0); s.d.update(d); OUT[i]=s.I
    def ink(s,b,mask=None):
        x0,y0,x1,y1=b; m=(s.O[y0:y1,x0:x1,3]>90) if mask is None else mask
        if not m.any(): return None
        y=np.nonzero(m.any(1))[0]; x=np.nonzero(m.any(0))[0]; return (x0+int(x[0]),y0+int(y[0]),x0+int(x[-1])+1,y0+int(y[-1])+1)
    def pick(s,b,mask=None,dark=False,q=75):
        x0,y0,x1,y1=b; P=s.O[y0:y1,x0:x1]; L=P[...,:3].sum(2)*(-1 if dark else 1); m=(P[...,3]>200) if mask is None else mask; R=[]
        ys=np.nonzero(m.any(1))[0]
        if not len(ys): return (255,255,255)
        lo,hi=ys[0],ys[-1]+1; n=4
        for k in range(n):
            u,v=lo+(hi-lo)*k//n,max(lo+(hi-lo)*(k+1)//n,lo+(hi-lo)*k//n+1); mm=m[u:v]; l=L[u:v][mm]
            if len(l)<3: R.append(None); continue
            t=np.percentile(l,q); R.append(np.median(P[u:v][mm][l>=t][:,:3],0))
        g=[r for r in R if r is not None] or [np.array((255.,255,255))]; R=[r if r is not None else g[0] for r in R]; return [tuple(r) for r in R]
    def draw(s,b,t,**o):
        k=dict(s.d); k.update(o); k.pop('_wide',0); k.pop('_w',0); f=k.pop('fill',None); cl=k.pop('_auto',None)
        put(s.I,b,t,f if f is not None else cl,k.pop('edge',None),k.pop('ew',1),**k)
    def c(s,x0,y0,x1,y1,t,keep=False,**o):
        """투명 바탕: 지우고 원래 글자 자리에"""
        b=s.ink((x0,y0,x1,y1)); 
        if b is None: print('  빈칸',s.i,(x0,y0,x1,y1),t); return
        a=s.pick(b) if 'fill' not in o and 'fill' not in s.d else None
        s.I[y0:y1,x0:x1]=0
        if t=='': return
        w=o.pop('w',None) or s.d.get('_w'); bb=(b[0],b[1],max(b[2],b[0]+w) if w else b[2],b[3])
        if o.pop('wide',s.d.get('_wide',0)): bb=(b[0],b[1],x1,b[3])
        s.draw(bb,t,_auto=a,**{k:v for k,v in o.items()})
    def r(s,x0,y0,x1,y1,t,tol=40,m=2,g=1,box=None,dark=False,lab=None,area=None,q=75,**o):
        """줄마다 고른 판: 줄 바탕색(가장 흔한 색)에서 먼 점=글자 → 좌우로 이어 메움. box=글자 놓을 자리(없으면 원래 글자 자리)"""
        P=s.O[y0:y1,x0:x1]; bad=np.zeros(P.shape[:2],bool)
        for y in range(P.shape[0]):
            v=P[y,:,:3]; k=(v//18).astype(int); key=k[:,0]*10000+k[:,1]*100+k[:,2]; u,n=np.unique(key,return_counts=True)
            if lab is not None: ref=np.median(v[lab[0]:lab[1]],0)
            else: ref=np.median(v[key==u[n.argmax()]],0)
            bad[y]=np.abs(v-ref).max(1)>tol
        bad0=bad.copy(); bb=s.ink((x0,y0,x1,y1),bad0); 
        hfill(s.I,(x0,y0,x1,y1),grow(bad,g))
        if bb is None: print('  글자 없음',s.i,(x0,y0,x1,y1),t); return
        a=s.pick((x0,y0,x1,y1),bad0,dark,q) if 'fill' not in o and 'fill' not in s.d else None
        s.draw(box or bb,t,_auto=a,**o) if t else None
    def bg(s,x0,y0,x1,y1,t,col=None,box=None,**o):
        """단색 판: 상자 전체를 한 색(또는 줄별 가장자리 색)으로"""
        if col is None: rgba.lr(s.I,(x0,y0,x1,y1))
        else: s.I[y0:y1,x0:x1]=np.asarray(col,float) if len(col)==4 else (*col,255)
        if t: s.draw(box or (x0,y0,x1,y1),t,_auto=(255,255,255),**o)
    def tile(s,x,y,t,W=112,H=32,x0=80,**o):
        """어두운 판+오른쪽이 올라간 색 띠(모든 판이 같은 모양)"""
        O=s.O[y:y+H,x:x+W]; N=O.copy(); xs=np.arange(W); u=np.clip((xs-x0)/13,0,1); top=24-8*(u*u*(3-2*u))
        def md(v,ex=True):
            v=v.reshape(-1,4); q=v[(v[:,:3].min(1)<150)&(v[:,:3].max(1)>22)] if ex else v; q=q if len(q)>2 else v
            k=(q[:,:3]//18).astype(int); k=k[:,0]*10000+k[:,1]*100+k[:,2]; uu,n=np.unique(k,return_counts=True); return np.median(q[k==uu[n.argmax()]],0)
        T=np.zeros((H,4)); M=md(O[4:15,2:W-2]); 
        for r in range(H): T[r]=md(O[r,x0+14:W-2]) if r<3 else M
        T[1:3]=np.where(np.abs(T[1:3]-M).max(1,keepdims=True)>70,M,T[1:3])
        B=np.zeros((H,4))
        for r in range(H): B[r]=md(O[r,x0-20:W-2],False) if r>=27 else 0
        core=O[25:28,1:W-2].reshape(-1,4); core=core[(core[:,:3].max(1)-core[:,:3].min(1))>40]; core=np.median(core,0) if len(core) else B[27]
        for r in range(27): B[r]=core
        hl=np.minimum(core+45,255)
        for r in range(H):
            f=np.clip(r-top+1,0,1); h=np.clip(1.6-(r-top),0,1)*(r-top>-.6)
            c=B[r][None]*(1-h[:,None])+hl[None]*h[:,None]; row=T[r][None]*(1-f[:,None])+c*f[:,None]; N[r,1:W-1]=row[1:W-1]
        s.I[y:y+H,x:x+W]=N
        if t=='': return
        k=dict(H=19,slant=.2,sho=(2,2),al='l',wg=720,fill=[(255,255,255),(255,255,255),(238,238,255)]); k.update(o)
        s.draw((x+5,y+3,x+W-3,y+29),t,**k)

    def l(s,x0,y0,x1,y1,t="",box=None,n=3,**o):
        """왼쪽 바깥 n 점 색으로 줄마다 채움"""
        s.I[y0:y1,x0:x1]=np.median(s.O[y0:y1,x0-n:x0],1)[:,None]
        if t: s.draw(box or (x0,y0,x1,y1),t,_auto=(255,255,255),**o)

    def lr2(s,x0,y0,x1,y1,xm,t='',sl=1.0,n=4,box=None,**o):
        """왼쪽 색/오른쪽 색 두 덩이(가운데 xm 에서 비스듬히 갈림)로 메움"""
        L=np.median(s.O[y0:y1,x0-n:x0],1); R=np.median(s.O[y0:y1,x1:x1+n],1); h=y1-y0; xs=np.arange(x0,x1)
        for r in range(h):
            f=np.clip((xs-(xm-sl*(r-h/2)))/2+.5,0,1)[:,None]; s.I[y0+r,x0:x1]=L[r]*(1-f)+R[r]*f
        if t: s.draw(box or (x0,y0,x1,y1),t,_auto=(255,255,255),**o)
    def right(s,x0,y0,x1,y1,near=None,tol=60,n=4):
        """오른쪽 바깥 색으로 줄마다 채움. near=그 색 비슷한 점(글자)만"""
        P=s.O[y0:y1,x0:x1]; R=np.median(s.O[y0:y1,x1:x1+n],1)[:,None]; m=np.ones(P.shape[:2],bool) if near is None else grow(np.abs(P[...,:3]-np.array(near)).max(2)<tol,1)
        s.I[y0:y1,x0:x1]=np.where(m[...,None],R,P)

    def k(s,x0,y0,x1,y1,t,cols=((235,230,60),(0,0,0)),tol=60,g=1,box=None,extra=None,**o):
        """글자 색(여럿)에 가까운 점과 그 둘레만 좌우로 이어 메움"""
        P=s.O[y0:y1,x0:x1]; bad=np.zeros(P.shape[:2],bool)
        for c in cols: bad|=np.abs(P[...,:3]-np.array(c)).max(2)<(tol if max(c)>90 else 32)
        if extra is not None: bad|=extra(P)
        b0=np.abs(P[...,:3]-np.array(cols[0])).max(2)<tol; bb=s.ink((x0,y0,x1,y1),b0)
        hfill(s.I,(x0,y0,x1,y1),grow(bad,g))
        if t: s.draw(box or bb or (x0,y0,x1,y1),t,_auto=cols[0],**o)

    def h(s,x0,y0,x1,y1,t,H=None,echo=None,eo=(2,-5),wg=800,slant=0,sx=1.05,sh=None,sho=(2,2),w=None,al='l',erase=True,cols=None,shb=0,box=None,mask=None,dx=0):
        """가로 그라데이션 글자. echo=(색) 이면 뒤에 어긋난 색 글자"""
        b=s.ink((x0,y0,x1,y1),mask)
        if b is None: print('  빈칸',s.i,(x0,y0,x1,y1),t); return
        P=s.O[b[1]:b[3],b[0]:b[2]]; m=P[...,3]>200; L=P[...,:3].sum(2); W=b[2]-b[0]; C=[]
        for k in range(5):
            u,v=W*k//5,W*(k+1)//5; mm=m[:,u:v]; l=L[:,u:v][mm]; C.append(np.median(P[:,u:v][mm][l>=np.percentile(l,72)][:,:3],0) if len(l)>5 else (C[-1] if C else np.array((255.,255,255))))
        if cols is not None: C=[np.asarray(c,float) for c in cols]
        if erase: s.I[y0:y1,x0:x1]=0
        bb=box or (b[0],b[1],(b[0]+w) if w else max(b[2],b[0]+10),b[3]); H=H or (b[3]-b[1])*.8
        J=np.zeros_like(s.I); put(J,bb,t,(255,255,255),al=al,H=H,wg=wg,slant=slant,sx=sx,minsx=.4,dx=dx); M=J[...,3]/255
        xs=np.nonzero(M.max(0)>.2)[0]; g=np.linspace(xs[0],xs[-1]+1,len(C)); X=np.arange(M.shape[1]); F=np.stack([np.interp(X,g,[c[i] for c in C]) for i in range(3)],1)[None]
        F=np.broadcast_to(F,(*M.shape,3))
        if echo is not None: over(s.I,rgba.roll(M,*eo) if False else shift(M,eo),(*echo,255))
        if sh is not None:
            S=shift(M,sho); over(s.I,rgba.blur(S,shb) if shb else S,sh)
        over(s.I,M,F)
def shift(M,o):
    dx,dy=o; N=np.zeros_like(M); h,w=M.shape; N[max(0,dy):h+min(0,dy),max(0,dx):w+min(0,dx)]=M[max(0,-dy):h-max(0,dy),max(0,-dx):w-max(0,dx)]; return N
