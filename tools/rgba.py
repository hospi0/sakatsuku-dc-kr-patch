# -*- coding: utf-8 -*-
"""풀컬러(RGBA) 그림 글자 그리기. 그림=float 배열 (h,w,4) 0~255"""
import numpy as np, functools
from PIL import Image,ImageDraw,ImageFont
SS=8
FONTS={'gs':'C:/Windows/Fonts/batang.ttc','bh':'C:/claude/utils/font/blackhansans/BlackHanSans-Regular.ttf','go':'C:/Windows/Fonts/NotoSansKR-VF.ttf','se':'C:/Windows/Fonts/NotoSerifKR-VF.ttf'}
@functools.lru_cache(None)
def font(px,wg,fn='go'):
    f=ImageFont.truetype(FONTS.get(fn,fn),px,index=2 if fn=='gs' else 0)
    try: f.set_variation_by_axes([wg])
    except Exception: pass
    return f
@functools.lru_cache(None)
def ref(px,wg,fn):
    b=font(px,wg,fn).getbbox('가한글를핸'); return b[1],b[3]
def cover(text,H,wg=700,maxw=None,sx=1.0,slant=0.0,gap=0.0,fn='go',spc=0.7):
    """글자 덮임(0~1). H=한글 글자 높이(점). 라틴 꼬리 여유 위·아래 있음 → (배열, 위쪽 여유)"""
    px=int(H*SS)
    for _ in range(3): t,b=ref(px,wg,fn); px=max(8,round(px*H*SS/(b-t)))
    t,b=ref(px,wg,fn); f=font(px,wg,fn); x=0; P=[]
    for i,c in enumerate(text):
        P.append((x,c)); x+=f.getlength(c)*(spc if c==' ' else 1)+(gap*SS if i<len(text)-1 else 0)
    up=3; pad=int(slant*H*SS)+SS*4; hh=int(round(H))+up*2
    im=Image.new('L',(int(x)+pad*2+px//2,hh*SS),0); d=ImageDraw.Draw(im)
    for X,c in P: d.text((pad+X,up*SS-t),c,font=f,fill=255)
    if slant: im=im.transform(im.size,Image.AFFINE,(1,slant,-slant*(hh*SS*.5),0,1,0),Image.BICUBIC)
    bb=im.getbbox()
    if not bb: return np.zeros((hh,1)),up
    im=im.crop((bb[0],0,bb[2],hh*SS)); w=im.width*sx/SS
    if maxw and w>maxw: w=maxw
    W=max(1,int(np.ceil(w))); im=im.resize((max(1,round(w*SS)),hh*SS),Image.LANCZOS); z=Image.new('L',(W*SS,hh*SS)); z.paste(im,((W*SS-im.width)//2,0))
    return (np.asarray(z,float)/255).reshape(hh,SS,W,SS).mean((1,3)),up
def dil(a,r):
    """둥근 넓히기 r(실수)"""
    if r<=0: return a
    o=a.copy(); R=int(np.ceil(r))
    for y in range(-R,R+1):
        for x in range(-R,R+1):
            d=(x*x+y*y)**.5
            if (x or y) and d<r+.75: o=np.maximum(o,roll(a,y,x)*min(1,r+.75-d))
    return o
def roll(a,y,x):
    o=np.zeros_like(a); h,w=a.shape[:2]; y=int(y);x=int(x)
    if abs(y)>=h or abs(x)>=w: return o
    o[max(0,y):h+min(0,y),max(0,x):w+min(0,x)]=a[max(0,-y):h-max(0,y),max(0,-x):w-max(0,x)]; return o
def over(I,A,col):
    """I 위에 덮임 A(0~1) 색 col((h,1,3)|3|4개) 을 얹음"""
    c=np.asarray(col,float); al=A
    if c.shape[-1]==4: al=A*c[...,3]/255; c=c[...,:3]
    ba=I[...,3]/255; oa=al+ba*(1-al); m=oa>1e-4
    out=(c*al[...,None]+I[...,:3]*(ba*(1-al))[...,None])
    I[...,:3][m]=(out/np.maximum(oa,1e-4)[...,None])[m]; I[...,3]=oa*255
def rows(c,y0,n,h):
    """c=색 하나 또는 색 여러 개(위→아래)를 h 줄짜리로"""
    c=np.asarray(c,float)
    if c.ndim==1: return c
    k=np.interp(np.arange(h),[y0+i*(n-1)/(len(c)-1) for i in range(len(c))],np.arange(len(c)))
    return np.stack([np.interp(k,np.arange(len(c)),c[:,j]) for j in range(c.shape[1])],1)[:,None,:]
def put(I,box,text,fill=(255,255,255),edge=None,ew=1,sh=None,sho=(1,1),shb=0,al='c',H=None,wg=700,sx=1.0,slant=0,gap=0,fn='go',dy=0,dx=0,minsx=.55,fit=True,spc=.7):
    """box(x0,y0,x1,y1) 안에 text. 줄바꿈 ^ . H=글자 높이(없으면 상자 높이에서 테두리 뺌)"""
    x0,y0,x1,y1=box; T=text.split('^'); n=len(T); e=int(np.ceil(ew)) if edge is not None else 0
    s=max(0,sho[0]) if sh is not None else 0; q=(y1-y0)/n
    W=x1-x0-2*e-(max(0,sho[1]) if sh is not None else 0); h,w=I.shape[:2]; M=np.zeros((h,w)); F=np.zeros((h,w,3)); C=np.asarray(fill,float)
    HH=H or q-2*e-s
    for i,t in enumerate(T):
        a,up=cover(t,HH,wg,None,sx,slant,gap,fn,spc)
        if fit and a.shape[1]>W: 
            if W/a.shape[1]*sx<minsx: print('  좁음',t,round(W/a.shape[1]*sx,2),box)
            a,up=cover(t,HH,wg,W,sx,slant,gap,fn,spc)
        ah,aw=a.shape; X=x0+e+dx+{'l':0,'c':(W-aw)//2,'r':W-aw}[al]; Y=int(round(y0+q*i+(q-s-HH)/2))-up+dy
        for yy in range(ah):
            if 0<=Y+yy<h:
                u0=max(0,-X); u1=min(aw,w-X)
                if u1>u0: M[Y+yy,X+u0:X+u1]=np.maximum(M[Y+yy,X+u0:X+u1],a[yy,u0:u1])
        r=rows(C,Y+up,HH,h); F[max(0,Y):Y+ah]=np.broadcast_to(r,(h,w,3))[max(0,Y):Y+ah] if C.ndim>1 else C
    E=dil(M,ew) if edge is not None else M
    if sh is not None:
        S=roll(E,*sho)
        if shb: S=blur(S,shb)
        over(I,S,sh)
    if edge is not None: 
        ec=np.asarray(edge,float); over(I,E,rows(ec,y0,y1-y0,h) if ec.ndim>1 else ec)
    over(I,M,F)
def blur(a,r):
    k=np.exp(-np.arange(-3,4)**2/(2*r*r)); k/=k.sum()
    a=np.apply_along_axis(lambda v:np.convolve(v,k,'same'),0,a); return np.apply_along_axis(lambda v:np.convolve(v,k,'same'),1,a)
def clear(I,box): x0,y0,x1,y1=box; I[y0:y1,x0:x1]=0
def lr(I,box,mask=None,n=2):
    """좌우 바깥 n 점의 색을 이어 상자를 메움"""
    x0,y0,x1,y1=box; w=x1-x0; L=np.median(I[y0:y1,max(0,x0-n):x0],1) if x0 else None; R=np.median(I[y0:y1,x1:x1+n],1) if x1<I.shape[1] else None
    if L is None: L=R
    if R is None: R=L
    t=((np.arange(w)+.5)/w)[None,:,None]; B=L[:,None]*(1-t)+R[:,None]*t
    I[y0:y1,x0:x1]=B if mask is None else np.where(mask[...,None],B,I[y0:y1,x0:x1])
def tb(I,box,n=1):
    x0,y0,x1,y1=box; h=y1-y0; T=np.median(I[max(0,y0-n):y0,x0:x1],0); B=np.median(I[y1:y1+n,x0:x1],0); t=((np.arange(h)+.5)/h)[:,None,None]; I[y0:y1,x0:x1]=T[None]*(1-t)+B[None]*t
def rowfill(I,box,bad,seed=1):
    """상자에서 bad(글자)인 점을 같은 줄의 성한 점(무늬째)으로 메움"""
    x0,y0,x1,y1=box; g=np.random.default_rng(seed)
    for y in range(y0,y1):
        b=bad[y-y0]; ok=np.nonzero(~b)[0]
        if not len(ok): continue
        ix=np.nonzero(b)[0]; I[y,x0+ix]=I[y,x0+ok[g.integers(0,len(ok),len(ix))]]
def grow(m,r=1):
    o=m.copy()
    for y in range(-r,r+1):
        for x in range(-r,r+1): o|=roll(m.astype(float),y,x)>0
    return o
def load(p): return np.asarray(Image.open(p).convert('RGBA'),float).copy()
def save(I,p): Image.fromarray(np.clip(np.round(I),0,255).astype('u1')).save(p)

def hfill(I,box,bad,smooth=0):
    """줄마다 글자 점을 좌우의 가장 가까운 성한 점으로 이어 메움"""
    x0,y0,x1,y1=box; xs=np.arange(x1-x0)
    for y in range(y0,y1):
        b=bad[y-y0]; ok=np.nonzero(~b)[0]
        if len(ok) and b.any():
            for c in range(4): I[y,x0:x1,c]=np.where(b,np.interp(xs,ok,I[y,x0:x1,c][ok]),I[y,x0:x1,c])
def cvfill(I,box,bad,r=3):
    import cv2
    x0,y0,x1,y1=box; a=np.clip(I[y0:y1,x0:x1],0,255).astype('u1')
    I[y0:y1,x0:x1,:3]=cv2.inpaint(a[...,:3].copy(),bad.astype('u1'),r,cv2.INPAINT_TELEA)
def bevel(I,box,text,H,face,rim,sho=(3,3),fn='gs',bold=0,al='c',tex=None,sx=1.0,gap=0,dy=0,rimw=1.6,wg=700,shcol=(0,0,0,255)):
    """왼쪽 위 밝은 테 + 속 + 검은 그림자 (돌판·붓글씨)"""
    x0,y0,x1,y1=box; J=np.zeros((I.shape[0],I.shape[1],4)); put(J,box,text,(255,255,255),al=al,H=H,fn=fn,sx=sx,gap=gap,dy=dy,wg=wg)
    M=J[...,3]/255; M=dil(M,bold) if bold else M
    over(I,np.maximum(roll(M,*sho),roll(M,max(1,sho[0]-1),max(1,sho[1]-1))),shcol)
    over(I,dil(M,rimw),rim); c=np.asarray(face,float)
    f=rows(c,y0,y1-y0,I.shape[0]) if c.ndim>1 else c
    F=np.broadcast_to(f,(*M.shape,3)).copy()
    if tex is not None: F=np.clip(F*tex[:M.shape[0],:M.shape[1],None],0,255)
    over(I,M,F)
