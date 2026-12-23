"""응원가 편집"""
import sys; sys.path.insert(0,'tools'); from atl import *
def disk(a,x,y,cw,rx,ry,t,H):
    P=a.O[y:y+24,x:x+cw]; q=P[P[...,3]>200][:,:3]; s=q.max(1)-q.min(1); c=np.median(q[s>=np.percentile(s,80)],0) if len(q) else np.array((90,90,90.))
    a.I[y:y+24,x:x+cw]=0; Y,X=np.mgrid[y:y+24,x:x+cw].astype(float); u=(X-(x+cw/2-.8)); v=(Y-(y+13)); u2=u+v*.12
    d=np.hypot(u2/rx,v/ry); al=np.clip((1-d)*min(rx,ry)+.5,0,1); sh=np.clip(1.12-.35*(u/rx*.5+v/ry*.6),.55,1.35)
    C=np.clip(c[None,None]*sh[...,None],0,255); hi=np.clip(1-np.hypot((u2+rx*.45)/(rx*.45),(v+ry*.5)/(ry*.35)),0,1)*.5; C=C*(1-hi[...,None])+255*hi[...,None]
    a.I[y:y+24,x:x+cw,:3]=C; a.I[y:y+24,x:x+cw,3]=al*255
    put(a.I,(x,y+2,x+cw,y+22),t,[(255,255,255),(255,255,255),(210,210,225)],None,sh=BK,sho=(1,2),H=H,wg=750,al='c',slant=.12,minsx=.2)
def pill(a,x,y,w,t,H,tw):
    """흰 글자만 지우고 다시: 줄마다 색 띠의 가운데 색"""
    b=(x,y,x+w,y+24); P=a.O[y:y+24,x:x+w]; bad=(P[...,:3].min(2)>120)&(P[...,3]>120)
    bad[:3]=False; bad[21:]=False; hfill(a.I,b,grow(bad,1)&(P[...,3]>100)); a.I[y:y+24,x:x+w,3]=P[...,3]
    if t: put(a.I,(x,y+2,x+tw,y+22),t,(255,255,255),None,H=H,wg=600,al='c',minsx=.3)
    if w>=48:
        k=2; s=x+tw+1; L=(x+w-s-3)/k
        for j in range(k): 
            u=int(s+j*L); a.I[y+11:y+13,u:int(u+L-3)]=(255,255,255,255)
def run():
    a=A(383); W=[(255,255,255),(255,255,255),(200,200,215)]
    for y,t in zip([25,64,103,143,183,223,262],'제목 짓기|작곡|박자|템포|불러오기|저장|종료'.split('|')):
        a.bg(10,y,84,y+24,''); a.draw((8,y-1,88,y+23),t,fill=W,H=19,al='c',slant=.12,wg=700)
    a.l(100,26,263,62); put(a.I,(98,26,268,61),'응원가 에디트',(30,30,215),(235,170,80),.7,sh=(120,60,10,255),sho=(2,2),H=28,wg=850,slant=.18,al='l')
    a.right(205,120,287,144); a.draw((204,122,242,144),'박자',fill=W,H=18,al='c',sx=.9,slant=.1); a.draw((250,122,290,144),'템포',fill=W,H=18,al='c',sx=.9,slant=.1)
    a.bg(334,106,364,134,''); a.bg(462,106,495,134,''); a.draw((330,106,372,134),'느림',fill=W,H=20,al='c',slant=.1); a.draw((456,106,498,134),'빠름',fill=W,H=20,al='c',slant=.1)
    PB=[(235,240,255),(190,200,250),(170,180,245)]
    a.bg(108,150,280,180,''); a.bg(108,184,280,212,''); a.draw((104,150,284,179),'샘플 데이터',fill=PB,sh=(20,20,110,255),H=22,al='c',slant=.15,sx=1.1); a.draw((104,184,284,212),'저장 파일',fill=PB,sh=(20,20,110,255),H=22,al='c',slant=.15,sx=1.1)
    a.l(305,147,386,168); a.l(305,170,376,192); a.draw((306,146,390,169),'멜로디',fill=W,H=18,slant=.15,al='l'); a.draw((306,170,376,192),'리듬',fill=W,H=18,slant=.15,al='l')
    a.bg(452,146,508,167,''); a.draw((449,145,511,168),'셋잇단',fill=(255,240,255),H=17,al='c',sh=(70,10,80,255),sho=(1,1))
    a.bg(336,320,408,347,''); a.bg(336,353,408,380,''); PO=[(255,235,220),(240,190,165)]
    a.draw((326,320,418,346),'3박자',fill=PO,sh=(110,30,15,255),H=20,al='c',slant=.12); a.draw((326,353,418,379),'4박자',fill=PO,sh=(110,30,15,255),H=20,al='c',slant=.12)
    N='도 도# 레 레# 미 파 파# 솔 솔# 라 라# 시 도 도# 레 레# 미 파 파# 솔 솔# 라 라# 시 도'.split()
    for k,t in enumerate(N):
        disk(a,96+24*(k%17),240 if k<17 else 264,24,10.6,8.6,t,16)
        disk(a,40+16*(k%17),377 if k<17 else 401,16,7.4,8.8,t,14)
    V='아 이 우 에 오'.split(); X=[(288,264),(400,264),(96,288),(208,288),(320,288)]
    for t,(x,y) in zip(V,X): pill(a,x,y,24,t,15,24); pill(a,x+24,y,72,t,15,24); pill(a,x+96,y,16,t,14,16)
    for k,t in enumerate(V): pill(a,168+48*k,400,48,t,14,17)
    for k,t in enumerate(V): a.bg(340+32*k,194,364+32*k,215,'',); a.draw((337+32*k,193,367+32*k,215),t,fill=(255,255,255),H=17,al='c',sho=(1,1))
    for x,t in ((394,'일'),(417,'본')): a.I[424:455,x:x+23]=0; put(a.I,(x,425,x+23,450),t,[(255,60,50),(200,20,20)],(20,0,0),1.2,H=20,wg=850,al='c')
