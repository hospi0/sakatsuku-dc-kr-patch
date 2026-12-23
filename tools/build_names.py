"""선수 이름표 5,029명 한글화 (build_font 앞, build_text 다음). 칸 크기 그대로, 이름 칸 밖은 손대지 않는다.
BPINFO.BIN 2곳(머리 64 + 92B 레코드, 앞 14B 이름) · FLOW_PRG 모듈 15개(30B = 이름 14 + 읽기 16) · CSAVE3(29B = 이름 13 + 읽기 16)"""
import os,sys,re,struct,unicodedata; sys.path.insert(0,'tools'); import gd,enc,sdb,kana
nf=sdb.nf; N=5029
MOD=dict(AUTOSAVE=225124,BACKUP=247152,BPMATCH=369260,CHALMODE=292884,CSAVE=241380,CSAVE4=250676,DMCLBEDT=524644,ENDOPT=342740,EXFLAG=242880,EXTRADE=250960,FREELOAD=251660,LOAD=250560,SONGSAVE=252800,SPF_READ=363832,VTRLOAD=252220)
HAND={'朴 成基':'박 성기','朴 永浩':'박 영호','波間田 兄':'하마다 형','波間田 弟':'하마다 동생','曽ヶ端 準':'소가하타 히토시','ﾗｲﾃﾞﾏｲｽﾀｰ':'라이데마스터','ｱﾅｽﾃｲｼｱ':'아나스타시아','ﾄﾞﾗｺﾞﾐﾚｽｸ':'드라고미레스','ﾛｼﾞｸﾞﾚｲｴﾌ':'로지그레예프','ｽﾓﾘｴﾌｽｷｰ':'스모레프스키','ｽﾄﾌｧﾉﾋﾞｯﾁ D':'스토파노비 D','ｽﾄﾌｧﾉﾋﾞｯﾁ J':'스토파노비 J','ｽﾞﾄﾞﾗﾌｺｳﾞｨﾁ':'즈드라코비치','ｴｼﾞｰﾆｮﾊﾞｲｱｰﾉ':'에지뉴바이아'}
W=lambda t:sum(1 if ord(c)<128 else 2 for c in t)
hira=lambda t:''.join(chr(ord(c)-0x60) if 'ァ'<=c<='ヶ' else c for c in t)
KJ='[一-鿿々〆ヶぁ-ん]'
def part(n,y):
    """한 토막: 한자면 읽기(일본식), 가타카나뿐이면 외국식"""
    if not re.search(KJ,n): return sdb.kn(n)
    # 上·内·浦 앞의 う는 장음이 아니다(이노우에·마츠우라·타케노우치)
    return kana.conv(hira(nf(y)))
def full(n,y):
    n=n.strip(); y=y.strip()
    if n in HAND: return HAND[n]
    if not re.search(KJ,n): return sdb.kn(n)
    a=re.split('[ 　]+',n); b=y.split(); assert len(a)==len(b),(n,y)
    return ' '.join(part(p,q) for p,q in zip(a,b))
def short(k,lim):
    """성은 온전히, 이름만 앞에서 줄인다. 띄어쓰기는 지킨다"""
    if W(k)<=lim: return k
    if ' ' not in k:
        r=k
        while W(r)>lim: r=r[:-1]
        return r
    a,b=k.split(' ',1); room=(lim-W(a)-1)//2
    if room<=0:
        while W(a)>lim: a=a[:-1]
        return a
    b=b.replace(' ','')
    q=b[:min(room,2)]
    if q[-1]=='이' and len(q)>1 and b[2:3]=='치': q=q[:-1]
    return a+' '+q
def cs(b): return b.split(b'\0')[0].decode('cp932')
def recs(d,s,st,nl):
    i=0
    while True:
        r=d[s+st*i:s+st*i+st]
        if len(r)<st: return
        yield s+st*i,r[:nl],r[nl:]; i+=1
def csave3(d):
    o=[]
    for p,a,b in recs(d,242468,29,13):
        try: n,y=cs(a),cs(b)
        except UnicodeDecodeError: break
        if not n or not y or not re.fullmatch("[ｦ-ﾟ A-Za-z.･\\-']+",y): break
        o.append((p,n,y))
    return o
def nm(d,k):
    r=d[k:k+14]; a,_,z=r.partition(b'\0')
    if len(a)<2 or len(a)>13 or z.strip(b'\0'): return None
    try: t=a.decode('cp932')
    except UnicodeDecodeError: return None
    return t if re.fullmatch("[一-鿿々〆ヶぁ-んァ-ヴーｦ-ﾟA-Za-z.・･ '-]+",t) else None
STAFF=[(326,'ﾚﾑ','ﾄﾑｼｴ'),(453,'ﾀﾞﾑｲ','ｱﾝﾀﾞｰﾋﾙ')]   # 감독·코치·스카우트 표(56B 간격, 이름 14B): (수, 첫 이름, 끝 이름)
TOWN={('安芸郡','あげ'):'아키군',('伊勢崎市','いせざき'):'이세사키시',('茨木市','いばらぎ'):'이바라키시',('各務原市','かがみがはら'):'카카미가하라시',('城崎郡','きのざき'):'키노사키군',('曽於郡','そお'):'소오군',('西之表市','にしのおもて'):'니시노오모테시',('佐伯郡','さえき'):'사에키군'}
def town(n,y):
    """홈타운 이름: 원래 읽기 + 행정 단위. 읽기에 단위가 이미 들어 있으면 그것을 쓴다"""
    k=n[-1]; S={'市':'시','郡':'군','区':'구','町':'마치','村':'무라','群':'군'}; r=kana.conv(hira(nf(y)))
    if (n,y) in TOWN: return TOWN[n,y]
    if y.startswith('にい') or 'みにいかわ' in y or 'かにいかわ' in y or 'もにいかわ' in y: r=r.replace('니이','니')
    r=r.replace('고오리','고리')
    if k in '市郡区群': return r+S[k]
    if k in '町村':
        for a in ('ちょう','まち','むら','そん'):
            if y.endswith(a) and len(y)>len(a)+1: return r
        t=sdb.tr(n); e=t[-1] if t and t[-1]=='초' else t[-2:] if t and t[-2:] in('마치','무라') else S[k]
        return r+e
    return r
def extra(D,A,put):
    P={}
    for l in open('trans/ko/person2.txt',encoding='utf-8'):
        for q in l.strip().split('|'): a,b=q.split('='); P[a]=b
    def f(n):
        t=n.strip(); r=HAND.get(t) or P.get(t) or A.get(t) or (sdb.tr(t) if re.search(KJ,t) else sdb.kn(t))
        r=r and r.replace('·','･'); assert r,n; assert not re.search('[぀-ヺｦ-ﾟ一-鿿]',r),(n,r); return short(r,13)
    seen={}
    for g in sorted(D.F):
        if not re.match('FLOW_PRG|ATFIRST',g) or not g.endswith('.BIN') or D.F[g][1]>8<<20: continue
        d=D.file(g); C=[]
        for n,a,z in STAFF:
            x=a.encode('cp932').ljust(14,b'\0'); k=d.find(x)
            while k>=0:
                L=[nm(d,k+56*i) for i in range(n)]
                if all(L) and L[-1]==z: C+=[(k+56*i,14,t,f(t)) for i,t in enumerate(L)]
                k=d.find(x,k+1)
        if g=='FLOW_PRG/PL_EDIT.BIN':
            L=[nm(d,298784+92*i) for i in range(177)]; assert all(L) and L[-1]=='若林 源三'; C+=[(298784+92*i,14,t,f(t)) for i,t in enumerate(L)]   # 만화 주인공(이름을 똑같이 쓰면 능력치가 바뀐다)
        if g=='FLOW_PRG/HOMETOWN.BIN':
            R=[(88326+126*i,cs(d[88326+126*i:][:35]),cs(d[88361+126*i:][:35])) for i in range(1268)]
            H=bytearray(open('build/files/'+g,'rb').read())
            for k,n,y in R:
                e=enc.enc(town(n,y)); assert len(e)<35; seen[n,y]=town(n,y); H[k:k+35]=e+bytes(35-len(e))
            open('build/files/'+g,'wb').write(H); print('지명',len(R))
        if C: put(g,C); seen.update({c[2]:c[3] for c in C})
    open('work/names2.txt','w',encoding='utf-8').write('\n'.join(f'{k}\t{v}' for k,v in seen.items()))
def main():
    D=gd.Disc(); T=[]; d=D.file('FLOW_PRG/AUTOSAVE.BIN'); s=MOD['AUTOSAVE']
    for i in range(N): r=d[s+30*i:s+30*i+30]; T.append((cs(r[:14]),cs(r[14:])))
    F=[full(*t) for t in T]; S=[short(k,13) for k in F]; bad=set(); ks=set(enc.ks())
    for (n,y),k in zip(T,S):
        if re.search('[぀-ヿｦ-ﾟ一-鿿]',k): print('남은 일본어',n,k)
        bad|={c for c in k if '가'<=c<='힣' and c not in ks}
    bad-=set(enc.M)
    if bad: print('글자표 뒤에 추가:',''.join(sorted(bad)))
    for c in sorted(bad): enc.code(c)
    enc.save()
    def put(f,cells):
        o=D.file(f); P='build/files/'+f
        d=bytearray(open(P,'rb').read()) if os.path.exists(P) else bytearray(o); keep=bytes(d); assert len(d)==len(o); m=bytearray(len(d))
        for p,l,n,k in cells:
            assert cs(o[p:p+l])==n,(f,hex(p),n); e=enc.enc(k); assert len(e)<l,(k,l)
            d[p:p+l]=e+bytes(l-len(e)); m[p:p+l]=b'\1'*l
        assert all(m[i] or d[i]==keep[i] for i in range(len(d))); os.makedirs(os.path.dirname(P),exist_ok=True); open(P,'wb').write(d); print(f,len(cells))
    for f in ('ETC_DATA/BPINFO.BIN','ATFIRST/BPINFO.BIN'): put(f,[(64+92*i,14,T[i][0],S[i]) for i in range(N)])
    for m,s in MOD.items(): put(f'FLOW_PRG/{m}.BIN',[(s+30*i,14,T[i][0],S[i]) for i in range(N)])
    c=csave3(D.file('FLOW_PRG/CSAVE3.BIN')); print('CSAVE3 끝',c[-1]); put('FLOW_PRG/CSAVE3.BIN',[(p,13,n,short(full(n,y),12)) for p,n,y in c])
    extra(D,{n:f for (n,_),f in zip(T,F)},put); enc.save()
    Z=[(n,a,b) for (n,y),a,b in zip(T,F,S) if a!=b]; print('줄임',len(Z))
    open('work/names.txt','w',encoding='utf-8').write('\n'.join(f'{n}\t{y}\t{a}\t{b}' for (n,y),a,b in zip(T,F,S)))
    return T,F
if __name__=='__main__': main()
