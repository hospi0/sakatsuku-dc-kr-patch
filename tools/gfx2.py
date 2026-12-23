"""단급 판·붓글씨·결과 띠·금액표·비서 소개"""
import sys; sys.path.insert(0,'tools'); import rgba,numpy as np
from rgba import put,hfill,cvfill,bevel,grow
N='일 이 삼 사 오 육 칠 팔 구 십'.split()
ST={1356:'초단',**{1358+k:N[9-k]+'급' for k in range(10)},1368:'초단',**{1369+k:N[1+k]+'단' for k in range(8)},1377:'오의 전수',1378:'특별 대전'}
def stones(src):
    R={}; I={i:src(i) for i in ST}; G={}
    ref=[I[1356],I[1359]]
    for i,a in I.items():
        k=int(np.abs(a[2:12,:,:3]-I[1356][2:12,:,:3]).mean()>np.abs(a[2:12,:,:3]-I[1358][2:12,:,:3]).mean()); G.setdefault(k,[]).append(i)
    for k,L in G.items():
        A=np.stack([I[i] for i in L]); S=[]
        for a in A:
            c=a[...,:3]; b=np.zeros(c.shape[:2],bool); q=c[10:54,13:113]; b[10:54,13:113]=grow((q[...,0]>q[...,2]+12)|(q.max(2)<75)|((q[...,0]-q[...,2]>-4)&(q.max(2)<120)),3); S.append(b)
        S=np.array(S); W=(~S)[...,None]; n=W.sum(0); m=(A*W).sum(0)/np.maximum(n,1); hole=n[...,0]<1
        m[...,3]=255; cvfill(m,(0,0,128,64),hole,4)
        # 메운 자리에 잔 무늬를 얹음
        g=np.random.default_rng(3); m[...,:3][hole]+=g.normal(0,4,(hole.sum(),1))
        for i in L:
            a=m.copy(); t=ST[i]
            if ' ' in t: bevel(a,(15,14,111,52),t,23,[(250,240,170),(225,215,110),(200,190,80)],(90,85,50,120),(2,2),'gs',.55,sx=.86,rimw=.6)
            else: bevel(a,(14,10,112,54),t,36,[(255,235,215),(250,205,150),(250,185,110)],(110,85,60,120),(2,2),'gs',.8,gap=3,rimw=.7)
            R[i]=a
    return R
def tex(h,w,s=7):
    g=np.random.default_rng(s); import cv2; t=cv2.resize(g.random((h//9+1,w//9+1)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC); return 1-np.clip(t-.72,0,1)*.9
def brush(src):
    R={}
    for i,t in [*((1333+k,N[k]) for k in range(10)),(1343,'초'),(1344,'급'),(1345,'단')]:
        a=np.zeros((128,128,4)); bevel(a,(6,8,118,114),t,96,[(255,225,60),(255,205,25),(255,190,5)],(255,255,221,255),(5,5),'gs',2.2,tex=tex(128,128,i),rimw=1.8); R[i]=a
    a=np.zeros((256,512,4)); T=tex(256,512); F=[(255,225,60),(255,205,25),(255,190,5)]; O=src(1346)
    bevel(a,(0,4,132,122),'패',100,F,(255,255,221,255),(5,5),'gs',2.4,tex=T,rimw=2); bevel(a,(134,4,268,122),'퇴',100,F,(255,255,221,255),(5,5),'gs',2.4,tex=T,rimw=2)
    bevel(a,(0,132,330,226),'완전 제패',78,F,(255,255,221,255),(4,4),'gs',2,tex=T,rimw=1.8,gap=2); R[1346]=a
    return R
def bars(src):
    """결과 띠: 글자 사이 성한 열의 줄별 색 × 첫 줄의 가로 밝기로 빈 판을 다시 만들고 글자를 얹음"""
    A=[(4,20),(8,19),(14,22),(15,22.4),(28,28),(43,35),(50,38.5),(57,42),(61,49)]
    A2=[(4,18),(8,13),(14,15),(28,21),(36,25),(50,31.5),(62,37)]
    B=[(4,36),(12,32),(20,28.5),(28,25),(36,21.5),(43,19),(50,16),(57,13),(61,20)]
    # 글, 틈 열들, 몸 모양, 좌우 합, 무늬줄 [(첫줄,첫 왼끝,끝줄,끝 왼끝)], 색, 글꼴, 굵기, 높이, 자간
    D={1261:('우승',[136,137,138,139,140],A,258,[(15,4,21,12),(29,16,35,23),(44,27,49,32)],[(255,250,215),(240,225,150),(150,125,60)],'gs',1.1,40,16),
       1262:('예선 돌파',[76,77,78,189,190],A,254,[(14,3,20,9),(28,14,34,20),(43,25,49,30)],[(255,255,255),(205,215,225),(120,135,150)],'gs',.9,36,1),
       1266:('준우승',[91,176,177],A,254,[(16,2,22,10),(30,13,36,20),(45,25,51,30)],[(245,240,250),(180,170,185),(100,90,105)],'gs',1.0,39,8),
       1264:('J1 승격',[95,96,97,98],A2,255,[(15,3,21,11),(29,12,35,18),(43,22,49,28)],[(255,255,130),(255,235,95),(255,200,60)],'bh',0,37,2),
       1263:('예선 패퇴',[77,78,130,131,132,190],B,253,[(13,28,19,23),(29,18,35,13),(44,10,50,4)],[(255,255,255),(215,220,228),(130,135,150)],'gs',.9,36,1),
       1265:('J2 강등',[94,95,96,168],B,254,[(13,28,19,23),(29,18,35,13),(43,11,49,4)],[(255,255,255),(238,243,255),(205,215,250)],'bh',0,37,2)}
    R={}
    for i,(t,gc,sh,sm,ST_,F,fn,bold,H,gap) in D.items():
        o=src(i); a=o.copy(); top=np.median(o[4:6,:,:3],0).mean(1); xs=np.arange(256); q=[x for x in range(40,215) if o[4,x,3]>250]; pf=np.polyfit(q,top[q],2); ramp=np.maximum(np.polyval(pf,xs),30)
        for y in range(4,59):
            g=o[y,gc,:3]; k=np.argsort(np.abs(g/ramp[gc][:,None]-np.median(g/ramp[gc][:,None],0)).sum(1))[:max(1,len(gc)*2//3)]; c=np.median(g[k]/ramp[np.array(gc)[k]][:,None],0)
            sp=next((z for z in ST_ if z[0]<=y<=z[2]),None)
            L=np.interp(y,[z[0] for z in (sp[:2],sp[2:])],[z[1] for z in (sp[:2],sp[2:])]) if sp else np.interp(y,*zip(*sh)); Rr=sm-L
            row=np.zeros((256,4)); row[:,:3]=np.clip(c[None]*ramp[:,None],0,255); al=np.clip(np.minimum(xs-L+1,Rr-xs+1),0,1)*255; row[:,3]=al
            if not sp and y>8: w=np.interp(y,[8,20,56],[3,4,6]); e=(xs<L+w)|(xs>Rr-w); row[e,:3]=row[e,:3]*.12
            a[y]=row
        g=np.random.default_rng(1); a[4:59,:,:3]=np.clip(a[4:59,:,:3]+g.normal(0,3,(55,256,1)),0,255)
        if fn=='gs': bevel(a,(24,6,232,58),t,H,F,(60,45,20,255) if i==1261 else (30,30,40,255),(2,2),fn,bold,gap=gap,rimw=1.0,sx=1.15 if i!=1261 else 1.35,shcol=(10,10,15,230))
        else: put(a,(14,10,240,56),t,F,None,sh=(30,15,20,230),sho=(2,2),H=H,fn=fn,sx=1.25)
        R[i]=a
    Y=[(255,255,0),(255,255,0),(255,220,0),(255,165,0)]
    a=src(1267); o=a.copy(); clean=src(1260)
    # 1267: 속 바탕을 다시 칠하고 테두리는 그대로
    for y in range(22,64):
        for x in range(88,226):
            pass
    y0=int(np.argmax(o[:,200,3]>128)); y1=63-int(np.argmax(o[::-1,200,3]>128)); base=np.median(o[y0+4:y1-3,224:228],(0,1))
    for y in range(y0+2,y1-1): a[y,112:220]=np.where(o[y,112:220,3:]>0,base,base)
    # 왼쪽 꺾인 자리는 1260 의 같은 모양(26점 왼쪽)에서 옮김
    a[y0-1:y1+2,88:117]=clean_shift(clean,o,y0,y1)
    put(a,(98,y0+3,218,y1-1),'회전 패퇴',Y,None,sh=(0,0,0,255),sho=(2,2),H=20,fn='bh',slant=.18)
    R[1267]=a
    a=src(1260); o=a.copy(); yb=int(np.argmax(o[:,190,3]>128)); ye=63-int(np.argmax(o[::-1,150,3]>128)); base=np.median(o[yb+4:yb+12,188:192],(0,1)); a[:yb,122:178]=0; a[yb:ye-1,122:178]=np.where(np.arange(yb,ye-1)[:,None,None]<yb+2,o[yb:ye-1,184:185],base)
    put(a,(124,8,176,56),'위',Y,None,sh=(0,0,0,255),sho=(3,3),H=36,fn='bh')
    R[1260]=a
    return R
def clean_shift(c,o,y0,y1):
    yb=int(np.argmax(c[:,190,3]>128)); h=y1+2-(y0-1); return c[yb-1:yb-1+h,95:124]
P={2077:(None,'엔'),2078:(None,'엔'),2079:(None,'엔'),2080:(None,'엔'),2081:(None,'엔'),2082:(None,'엔'),2083:('만','엔'),2084:(None,'엔'),2091:('억','엔')}
def prices(src):
    R={}; g=[(255,255,255),(255,255,255),(255,255,255),(221,221,221),(204,204,204),(170,170,170)]
    for i in range(2077,2092):
        a=src(i)
        if i in P:
            k,e=P[i]; a[:,97:]=0; put(a,(97,7,118,25),e,g,None,sh=(20,20,20,255),sho=(1,1),H=15,wg=700)
            if k: a[:,57:90]=0; put(a,(57,3,84,27),k,g,None,sh=(20,20,20,255),sho=(2,2),H=19,wg=850,sx=1.1)
        else: a[:,95:]=0; put(a,(94,7,121,25),'만엔',g,None,sh=(20,20,20,255),sho=(1,1),H=14,wg=700,sx=.84)
        R[i]=a
    return R
S={2171:('타카시마 유코','8월 19일','아이치현','클래식 발레·바이올린'),2172:('제니퍼 스콜','10월 24일','영국','연금술'),2173:('야마구치 사리','9월 6일','카나가와현','스노보드·마라톤'),2174:('미츠야 쿄코','3월 3일','오이타현','애완동물 기르기'),2175:('시노하라 사야카','5월 28일','홋카이도','피부 관리·격투기 관전'),2176:('나가이 에리','9월 29일','오키나와현','해양 스포츠'),2177:('글로리아 놀튼','4월 1일','미국','사냥·드라이브'),2178:('미나미 나나코','12월 14일','쿄토부','요리·꽃꽂이'),2179:('야마사키 마스미','11월 2일','토쿄도','봉제 인형 수집·쇼핑')}
def secs(src):
    R={}; I={i:src(i) for i in S}
    def mode(v,ex=()):
        v=[tuple(x) for x in v.astype(int) if not any(max(abs(x[c]-e) for c in range(3))<12 for e in ex)]
        return np.array(max(set(v),key=v.count) if v else (0,0,0,255),float)
    V=np.zeros((40,256)); C=np.zeros((40,256))
    for a in I.values():
        for y in range(4,37):
            l=a[y,30,:3]; r=a[y,247,:3]
            if np.abs(l-r).max()<30: continue
            dl=np.abs(a[y,:,:3]-l).max(1); dr=np.abs(a[y,:,:3]-r).max(1); V[y]+=(dr<20); C[y]+=(dr<20)|(dl<20)
    M=np.zeros((40,256)); B={}
    for y in range(4,37):
        ok=C[y]>0; 
        if not ok.any(): continue
        v=np.where(ok,V[y]/np.maximum(C[y],1),np.nan); best=min(range(150,247),key=lambda x:np.nansum(np.where(np.arange(256)<x,v,1-v))); B[y]=best
    ys=sorted(B); 
    for y in ys: B[y]=int(np.median([B[q] for q in ys if abs(q-y)<=4])) if y>8 else B[y]
    print('비서 띠 경계',B)
    for y in ys: M[y,B[y]:]=1
    for i,a in I.items():
        n,b,o,h=S[i]; O=a.copy()
        ex=[238,17] if i!=2177 else [238]
        lc=mode(O[5:27,5:150].reshape(-1,4),ex)
        rc=mode(O[9:28,200:246].reshape(-1,4),[238,17,0])
        for y in range(4,37):
            L=lc if 5<=y<28 else mode(O[y,5:170],ex if 28<=y<35 and i not in(2171,) else ()); Rr=mode(O[y,200:252],[238,17,0] if 7<y<32 else ())
            if 8<y<28: Rr=rc
            a[y,5:248]=np.where(M[y,5:248,None]>0,Rr,L)
            if i==2172 and 8<y<34: a[y,248:253]=R[2171][y,248:253]*np.array([rc[0]/187,rc[1]/187,rc[2]/187,1]).clip(0,255)
        # 경계 밝은 테
        for y in range(4,28):
            x=int(np.argmax(M[y]>0)); 
            if M[y].any(): a[y,x-1,:3]=(a[y,x-3,:3]+a[y,x+2,:3])/2
        put(a,(8,4,240,35),n,(238,238,238),(20,20,20),.8,sh=(0,0,0,190),sho=(2,2),shb=.8,H=24,wg=600,slant=.16,sx=.95)
        W=(238,238,238)
        def wipe(x0,y0,x1,y1):
            for y in range(y0,y1): a[y,x0:x1]=mode(O[y,4:250])
        def t(x0,y0,x1,y1,s,wg=500,al='l',sx=.92): put(a,(x0,y0,x1,y1),s,W,None,sh=(0,0,0,255),sho=(1,1),H=17,wg=wg,al=al,sx=sx)
        wipe(3,73,62,99); t(6,75,62,97,'혈액형',650)
        wipe(3,102,249,128); t(6,103,62,126,'생일',650); t(72,103,170,126,b,al='c')
        wipe(3,131,249,157); t(6,131,62,154,'출신지',650); t(72,131,170,154,o,al='c')
        wipe(3,159,254,186); t(6,159,48,182,'취미',650); t(48,159,248,182,h,al='c' if len(h)<9 else 'l')
        if i==2178:
            for x,c in ((112,'비'),(167,'밀'),(222,'임')): wipe(x,46,x+24,69); t(x,46,x+24,69,c,al='c')
        R[i]=a
    return R
def make(src):
    R={**stones(src),**brush(src),**bars(src),**prices(src),**secs(src)}
    return R
if __name__=='__main__':
    for i,I in make(lambda i:rgba.load(f'work/tx/{i}.png')).items(): rgba.save(I,f'work/tk/{i}.png')
