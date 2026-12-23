"""글 넣기: 주소가 있는 글은 같은 파일 안에서 자리를 다시 나눠 넣고 주소를 고친다. 파일 크기는 그대로.
 - 코드 옆 상수(mov.l @(disp,PC))만 가리키는 글: 제자리에 들어가면 제자리
 - 주소 없는 글: 원래 길이 안에 들어갈 때만 제자리
 결과 build/files/<이름>"""
import sys,os,struct,pickle,collections; sys.path.insert(0,'tools'); import gd,ko,enc,mksrc
KEEP=set('ﾌﾌtA ﾌﾌLｿ ﾌﾌﾌｾ ﾋﾋ ｴﾀOﾀ ﾚﾑ ｨｹ ﾑｺ ﾈﾅ ｩｪ ﾒｫ ﾘｮ ｺｱ ﾈｯ ﾋﾉﾉ ﾇﾁﾄｻ ﾇﾂﾄｻ'.split())   # 글이 아닌 자료(숫자가 글처럼 보인 것)
def code_ref(d,p):
    for q in range(max(0,(p-1024)&~1),p,2):
        w=struct.unpack_from('<H',d,q)[0]
        if w>>12==0xD and ((q+4)&~3)+(w&255)*4==p: return True
    return False
def str_at(d,b,q):
    v=struct.unpack_from('<I',d,q)[0]-b
    return d[v:d.find(b'\0',v)] if 0<=v<len(d) else None
def near(d,q,b): return any(0<struct.unpack_from('<I',d,z)[0]-b<len(d) for z in (q-4,q+4) if 0<=z<len(d)-3)
def one(a):
    f,(b,G,M),d=a; o=bytearray(d); T={}; rep=dict(f=f,n=0,move=0,miss=[],skip=0,free=0); pool=[]
    for k,(x,p) in G.items():
        s=x.decode('cp932'); t,e=ko.ko(s)
        if t is None or s in KEEP or not s.strip(' ﾟ'): continue
        ks={q for q in p}
        if len(p)>1:       # 끝 네 자리가 0000 인 외딴 값은 주소가 아니라 숫자로 본다
            p=[q for q in p if (b+k)&0xffff or near(d,q,b)] or p
        if s=='中国' and any(str_at(d,b,q-4)=='近畿'.encode('cp932') or str_at(d,b,q+4)=='四国'.encode('cp932') for q in p): t='추고쿠'
        y=enc.enc(t)
        if y==x: continue
        T[k]=(x,y,p)
    seen={}; mv=[]; rep['n']=len(T); allow=bytearray(len(d))
    def cap(k,x):          # 글 + NUL + 정렬 채움
        e=k+len(x)+1
        while e<len(d) and e%4 and d[e]==0 and e not in G: e+=1
        return min(e,len(d))
    for k,(x,y,p) in sorted(T.items()):
        e=cap(k,x); allow[k:e]=b'\1'*(e-k)
        for q in p: allow[q:q+4]=b'\1'*4
    ref={k:any(code_ref(d,q) for q in v[2]) for k,v in T.items()}
    need=sum(max(0,k+len(v[1])+1-cap(k,v[0])) for k,v in T.items())
    def debug():
        # 자리가 모자랄 때만: 개발용 기록 문구(코드 상수만 가리키는 영문)를 비운다
        import re
        L=[]; ref2=collections.defaultdict(list)
        for q in range(0,len(d)-3,4):
            v=struct.unpack_from('<I',d,q)[0]-b
            if 0<v<len(d) and d[v-1]==0: ref2[v].append(q)
        for v,q in ref2.items():
            e=d.find(b'\0',v); x=d[v:e]
            if v in G or len(x)<14 or b' ' not in x or not all(32<=c<127 or c==10 for c in x) or not re.search(rb'[a-z]{3}',x): continue
            if any(allow[v:e+1]) or not all(code_ref(d,z) for z in q): continue
            L.append((v,e))
        return L
    dbg=[]
    def run(al):
        o=bytearray(d); pool=[]
        for v,e in dbg: o[v:e]=bytes(e-v); pool.append([v+1,e+1])
        full=al<0
        if al<=0: al=1
        mv=[]; seen={}
        for k,(x,y,p) in sorted(T.items()):
            e=cap(k,x)
            if not full and k+len(y)+1<=e and (ref[k] or not need or al==4):
                o[k:e]=y+bytes(e-k-len(y)); seen.setdefault(y,k); u=(k+len(y)+al)//al*al
                if e-u>=6: pool.append([u,e])
            else: mv.append((len(y),k)); o[k:e]=bytes(e-k); pool.append([k,e])
        pool.sort(); L=[]
        for u,e in pool:
            if L and L[-1][1]==u: L[-1][1]=e
            else: L.append([u,e])
        n=0
        for ln,k in sorted(mv,reverse=True):
            x,y,p=T[k]
            if y in seen: v=seen[y]
            else:
                c=None
                for r in L:
                    u=(r[0]+al-1)//al*al
                    if u+ln+1<=r[1] and (c is None or r[1]-r[0]<c[1]-c[0]): c=r
                if c is None:
                    left=sum(l+1 for l,j in mv if o[T[j][2][0]:T[j][2][0]+4]==d[T[j][2][0]:T[j][2][0]+4] and T[j][1] not in seen)
                    return None,(k,left)
                v=(c[0]+al-1)//al*al; o[v:v+ln+1]=y+b'\0'; c[0]=v+ln+1; seen[y]=v
                if al==1:
                    i=0
                    while i<ln: i+=2 if 0x81<=y[i]<=0x9f or y[i]>=0xe0 else 1; i<ln and seen.setdefault(y[i:],v+i)
            if v!=k: n+=1
            for q in p: struct.pack_into('<I',o,q,b+v)
        return o,(n,sum(r[1]-r[0] for r in L))
    for al in (4,2,1):
        r,i=run(al)
        if r is not None: break
    if r is None:
        dbg=debug()
        for v,e in dbg: allow[v:e+1]=b'\1'*(e+1-v)
        rep['dbg']=len(dbg); r,i=run(1)
        if r is None: r,i=run(-1)
    if r is None: rep['fail']=(hex(i[0]),T[i[0]][0].decode('cp932'),i[1]); return f,None,rep
    o=r; rep['move'],rep['free']=i; rep['al']=0 if dbg else al
    for k,s in M:
        if not mksrc.okl(s): continue
        t,e=ko.ko(s); x=s.encode('cp932')
        if t is None or s in KEEP or not s.strip(' ﾟ'): continue
        y=enc.enc(t)
        if d[k:k+len(x)]!=x or any(allow[k:k+len(x)]): rep['miss'].append(('자리',hex(k),s)); continue
        if len(y)>len(x): rep['miss'].append((len(y)-len(x),hex(k),s)); continue
        o[k:k+len(x)]=y+bytes(len(x)-len(y)); allow[k:k+len(x)]=b'\1'*len(x)
    bad=[i for i in range(len(d)) if o[i]!=d[i] and not allow[i]]; assert not bad,(f,bad[:5])
    # 되읽기
    for k,(x,y,p) in T.items():
        for q in p:
            v=struct.unpack_from('<I',o,q)[0]-b; assert o[v:o.find(b'\0',v)]==y,(f,hex(k))
    for k,(x,p) in G.items():
        if k not in T and any(allow[k:k+len(x)]): 
            if ko.ko(x.decode('cp932'))[0]: raise Exception(('덮임',f,hex(k)))
    return f,bytes(o),rep
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    R=pickle.load(open('work/ext.pkl','rb')); D=gd.Disc(); os.makedirs('build/files',exist_ok=True)
    A=[(f,R[f],D.file(f)) for f in R]; miss={}
    with ProcessPoolExecutor(10) as e: res=list(e.map(one,A,chunksize=2))
    F=[]; S=collections.Counter()
    for f,o,r in res:
        if o is None: F.append((f,r['fail'])); continue
        S['글']+=r['n']; S['옮김']+=r['move']; S['정렬%d'%r['al']]+=1
        for m in r['miss']: miss.setdefault(m[2],[m[0],f,0])[2]+=1
        p='build/files/'+f; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(o)
    print(dict(S),'실패',F); pointed={x.decode('cp932') for f in R for x,_ in R[f][1].values()}
    print('주소 없는 글 가운데 못 넣은 것',len(miss)); 
    for s,(n,f,c) in miss.items():
        if s not in pointed: print('  ',n,c,f[9:],s.replace('\n','/')[:60],'=>',ko.ko(s)[0].replace('\n','/'))
