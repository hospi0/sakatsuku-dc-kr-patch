"""한글 ↔ SJIS 1수준 한자 자리(새턴판과 같은 배정 순서). trans/charmap.txt 는 첫 배포 뒤 고정(뒤에만 추가)."""
import re,os,functools
SL=[c for a in range(0x88,0x99) for b in range(0x41,0xfd) if b not in(0x5c,0x7f) and 0x889f<=(c:=a<<8|b)<=0x9872]
P='trans/charmap.txt'
def ks(): return [bytes([a,b]).decode('euc-kr') for a in range(0xb0,0xc9) for b in range(0xa1,0xff)]
M=list(open(P,encoding='utf-8').read().strip()) if os.path.exists(P) else ks()
IX={c:i for i,c in enumerate(M)}
def code(c):
    if c not in IX: IX[c]=len(M); M.append(c)
    return SL[IX[c]]
def save(): assert len(M)<=len(SL); open(P,'w',encoding='utf-8').write(''.join(M))
T={'。':'.','、':',','！':'!','？':'?','·':'・','‘':"'",'’':"'",'“':'「','”':'」','—':'―','–':'-','~':'～','：':':','（':'(','）':')'}
FMT=re.compile(r'%-?\d*[a-zA-Z]')
def norm(t):
    t=''.join(T.get(c,c) for c in t); return re.sub(r'([.,!?…」』:])[ \u3000]+(?=[^\s])',r'\1',t)
def enc(t): return b''.join(code(c).to_bytes(2,'big') if '가'<=c<='힣' else c.encode('cp932') for c in t)
R=None
def dec(b):
    R={SL[i]:c for c,i in IX.items()}; o='';i=0
    while i<len(b):
        if 0x81<=b[i]<=0x9f or b[i]>=0xe0: x=b[i]<<8|b[i+1]; o+=R.get(x) or b[i:i+2].decode('cp932','replace'); i+=2
        else: o+=bytes([b[i]]).decode('cp932'); i+=1
    return o
MAC={'sname':8,'name':8,'hname':8}
def W(t):
    t=re.sub(r'@[A-Z0]/|@','',t); t=re.sub(r'=[A-Za-z]/|=$','',t)
    t=re.sub(r'%-?(\d*)([a-zA-Z])',lambda m:'x'*(int(m[1]) if m[1] else {'s':10,'d':2,'m':10,'c':2}.get(m[2],4)),t)
    t=re.sub(r'#(\w+)#',lambda m:'x'*MAC.get(m[1],10),t)
    return sum(0 if c<' ' else 1 if c<'\x7f' or '\uff61'<=c<='\uff9f' else 2 for c in t)
END='.!?…」』'
def words(t):
    """토막: (글, 앞 공백, 앞에서 끊어도 되는가=문장 끝 뒤)"""
    o=[]
    for w in t.split(' '):
        k=[x for x in re.sub(r'([.!?…][」』]?@?|,)(?=[^.!?…」』,)\d=@/a-z]|@[A-Z]/)',lambda m:m[1]+('\1' if not re.match('[A-Z]/',m.string[m.end():]) or m[1][-1]!='@' else ''),w).split('\1')]
        for i,x in enumerate(k): o.append((x,i==0 and bool(o),bool(i and re.sub('@$','',k[i-1])[-1:] in END)))
    return o
def flow(t,width,maxl,last=None):
    A=words(t); n=len(A); w=[W(a[0]) for a in A]; last=last or width
    @functools.lru_cache(None)
    def f(i,left):
        if i==n: return (0,())
        if left==0: return None
        best=None; s=0
        for j in range(i,n):
            s+=w[j]+(1 if j>i and A[j][1] else 0)
            if s>(last if left==1 else width): break
            if s==40 and W(re.sub('[@=]+$','',A[j][0])[-1:])==1: continue
            r=f(j+1,left-1)
            if r is None: continue
            sl=(width-s)/width; c=sl*sl
            if j+1<n:
                c+=0 if A[j+1][2] else .25 if A[j][0][-1:]==',' else .4
                if W(A[j][0])==2 and j>i and A[j][2] or (j>i and A[j-1][0][-1:] in END and W(A[j][0])<=2): c+=.3
                if len(A[j][0])==1 and A[j][0][-1:] not in END: c+=.05
            else: c=c*.5+(.6 if j==i and n>1 and not (i and A[i][2]) and s<14 else 0)
            c+=.02+r[0]
            if best is None or c<best[0]: best=(c,((i,j),)+r[1])
        return best
    r=f(0,maxl)
    return r and [''.join((' ' if k>i and A[k][1] else '')+A[k][0] for k in range(i,j+1)) for i,j in r[1]]
