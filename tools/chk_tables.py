"""일정 간격으로 놓인, 빌드에 원문 그대로 남은 글 표 찾기(반각 가나 포함)"""
import sys,re,os,collections,bisect; sys.path[:0]=['tools']; import gd
C=rb'(?:\x82[\x60-\xf1]|\x83[\x40-\x96]|[\x88-\x97\x98-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|\x81[\x40-\x5b\x60]|[\xa6-\xdf])'
RX=re.compile(rb'(?:'+C+rb'|[\x20-\x7e])*'+C+rb'(?:'+C+rb'|[\x20-\x7e])*\0')
OK=re.compile('^[一-鿿々〆ヶぁ-んァ-ヴーｦ-ﾟA-Za-z0-9.・･（）() \'～-]{2,}$')
def job(f):
    D=gd.Disc(); d=D.file(f); p='build/files/'+f; b=open(p,'rb').read() if os.path.exists(p) else d; E={}
    for m in RX.finditer(d):
        if m.end()-m.start()<4 or b[m.start():m.end()]!=m[0]: continue
        try: t=m[0][:-1].decode('cp932')
        except: continue
        if OK.match(t): E[m.end()]=(m.start(),t)
    P={s:t for s,t in E.values()}; K=sorted(P); o=[]; done=set()
    for i,k in enumerate(K):
        if k in done: continue
        for q in K[i+1:i+12]:
            g=q-k
            if not 8<=g<=400: continue
            n=2
            while k+g*n in P: n+=1
            if n>=8:
                o.append((k,g,n,[P[k+g*j] for j in range(n)][:6])); done|={k+g*j for j in range(n)}; break
    return f,o
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    D=gd.Disc(); F=[f for f,(l,z) in D.F.items() if z<4<<20 and not f.startswith('BCAST') and f.endswith(('.BIN','.DAT','.ARC'))]
    G=collections.defaultdict(list)
    with ProcessPoolExecutor(8) as e:
        for f,o in e.map(job,F,chunksize=4):
            for k,g,n,s in o: G[(g,tuple(s))].append((f.split('/')[-1],k,n))
    for (g,s),v in sorted(G.items(),key=lambda x:-x[1][0][2]): print(g,v[0],'+%d'%(len(v)-1),' / '.join(s)[:150])
