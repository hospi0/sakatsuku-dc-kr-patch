import sys,pickle,struct,re,os; sys.path[:0]=['tools']; import gd
JPB=re.compile(rb'(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]|[\x88-\x97][\x40-\xfc]|\x81[\x41-\x5b\x63\x75-\x78])')
RUN=re.compile(rb'(?:=[a-zA-Z]/|@[A-Z]/|#\w+#)?(?:\x82[\x4f-\xf1]|\x83[\x40-\x96]|[\x88-\x97][\x40-\xfc]|\x81[\x40-\xac]|[\xa6-\xdf]|[\x20-\x7e\n])+$')
def job(a):
    f,b,d,B,K=a; out=[]
    refs=set(v-b for v in struct.unpack('<%dI'%(len(d)//4),d[:len(d)//4*4]) if 0<=v-b<len(d))
    e=0
    while (e:=d.find(b'\0',e+1))>0:
        if d[e-1]==0 or B[max(0,e-6):e]!=d[max(0,e-6):e]: continue
        a=d.rfind(b'\0',max(0,e-600),e)+1
        if a==0: a=e-600
        if e-a<7: continue
        hit=None
        for s in range(a+1,e-5):
            if d[s:e] in K: hit=s; break
        if hit is None:
            m=RUN.search(d,a,e)
            if not m or len(JPB.findall(m[0]))<8: continue
            if m.start()==a: continue
            hit=m.start(); new=1
        else: new=0
        out.append((f,hit,e-hit,[hit-r for r in range(max(0,hit-40),hit+1) if r in refs],d[a:hit][-12:],d[hit:e],new))
    return out
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    R=pickle.load(open('work/ext.pkl','rb')); D=gd.Disc(); P=dict(pickle.load(open('work/pairs.pkl','rb')))
    K={s.encode('cp932') for s,t in P.items() if t and t!=s and len(s.encode('cp932'))>=6}
    J=[]
    for f in R:
        d=D.file(f); p='build/files/'+f; J.append((f,R[f][0],d,open(p,'rb').read() if os.path.exists(p) else d,K))
    with ProcessPoolExecutor(6) as e: out=[x for r in e.map(job,J) for x in r]
    pickle.dump(out,open('work/suf.pkl','wb')); g={}
    for f,s,n,r,pre,t,new in out: g.setdefault((t,new),[]).append((f[9:-4],s,r,pre))
    print(len(out),len(g))
    for (t,new),v in g.items():
        t=t.decode('cp932','replace'); print(new,v[0][0],v[0][1],len(v),v[0][2][:4],v[0][3].hex(),repr(t)[:90],'=>',repr(P.get(t))[:60])
