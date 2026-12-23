"""포인터가 가리키는 SJIS 문자열 전수 → work/ext.pkl {파일:(적재 주소,{위치:(바이트,[포인터 위치])},[포인터 없는 글])}"""
import sys,re,struct,collections,pickle; sys.path.insert(0,'tools'); import gd,survey,numpy as np
OK=re.compile(rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\xa1-\xdf\x0a-\x0d\x01-\x08\x1b])+\Z')
JP=re.compile(rb'[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\xa6-\xdf]{2}')
def isj(b):
    if not b or len(b)<2 or not OK.match(b) or not JP.search(b): return False
    try: s=b.decode('cp932')
    except UnicodeDecodeError: return False
    j=[c for c in s if '\u3000'<=c<'\uff00']; r=sum(c.encode('cp932')[0]>=0x99 for c in j if '\u4e00'<=c<='\u9fff'); ctl=sum(c<' ' and c!='\n' for c in s)
    return r*3<=max(1,len(j)) and ctl*3<=len(s)
def base(d):
    v=np.frombuffer(d[:len(d)//4*4],'<u4').astype(np.int64); best=(0,None)
    for b in range(0x8c010000,0x8d000000,0x10000):
        k=v[(v>=b)&(v<b+len(d))]-b
        if len(k)<2: continue
        n=sum(1 for o in np.unique(k) if (o==0 or d[o-1]==0) and isj(d[o:d.find(b'\0',o)]))
        if n>best[0]: best=(n,b)
    return best[1]
def one(f):
    D=gd.Disc(); d=D.file(f); b=0x8c010000 if f.startswith('1ST') else base(d)
    if b is None: return f,None
    v=np.frombuffer(d[:len(d)//4*4],'<u4').astype(np.int64); G={}
    for i in np.nonzero((v>=b)&(v<b+len(d)))[0]:
        o=int(v[i]-b); e=d.find(b'\0',o)
        if e<=o or e-o>3000: continue
        x=d[o:e]
        if o in G: G[o][1].append(int(i)*4)
        elif isj(x) and (o==0 or d[o-1]==0 or o%4==0): G[o]=(x,[int(i)*4])
    cov=bytearray(len(d))
    for o,(x,_) in G.items(): cov[o:o+len(x)]=b'\1'*len(x)
    M=[(m.start(),s) for m in survey.R.finditer(d) if (s:=survey.ok(m.group())) and not any(cov[m.start():m.end()-1])]
    return f,(b,G,M)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    D=gd.Disc(); fs=[f for f in D.F if f.endswith('.BIN') and f.startswith(('FLOW_PRG','ATFIRST','1ST')) and not f.endswith('FONT.BIN')]
    with ProcessPoolExecutor(10) as e: R=dict(e.map(one,fs))
    print('글 없는 파일',[f for f,v in R.items() if not v]); R={k:v for k,v in R.items() if v}; pickle.dump(R,open('work/ext.pkl','wb')); U={}
    for f,(b,G,M) in R.items():
        for o,(x,p) in G.items(): U.setdefault(x.decode('cp932'),set()).add(f)
    print('고유',len(U),sum(map(len,U))); L=collections.Counter()
    m=[(f,o,s) for f,(b,G,M) in R.items() for o,s in M]; print('포인터 없음',len(m)); c=collections.Counter(x[0] for x in m); print(c.most_common(30))
    for f,_ in c.most_common(14): print(f,[ (hex(o),s[:22]) for ff,o,s in m if ff==f][:400:12][:14])
