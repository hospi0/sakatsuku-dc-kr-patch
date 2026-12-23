"""빌드에 원문 그대로 남은 «한자·가나 2자 이상 + NUL» 을 디스크 모든 파일에서 센다"""
import sys,re,os,collections; sys.path[:0]=['tools']; import gd
C=rb'(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]|[\x88-\x97][\x40-\x7e\x80-\xfc]|\x81[\x58\x5b])'
RX=re.compile(C+rb'{2,}(?:[\x20-\x7e]|\x81[\x40-\xac]|'+C+rb')*\0')
def job(f):
    D=gd.Disc(); d=D.file(f); p='build/files/'+f; b=open(p,'rb').read() if os.path.exists(p) else d; o=[]
    for m in RX.finditer(d):
        if b[m.start():m.end()]==m[0]:
            try: t=m[0][:-1].decode('cp932')
            except: continue
            if re.search('[ぁ-んァ-ヶ]{2}|^[一-鿿々ぁ-んァ-ヶー]{2,8}$',t): o.append((m.start(),t))
    return f,o
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    D=gd.Disc(); F=[f for f,(l,z) in D.F.items() if z<20<<20 and not f.startswith('BCAST')]; T=0
    with ProcessPoolExecutor(8) as e: R=list(e.map(job,F,chunksize=4))
    import pickle; pickle.dump(R,open('work/scan2.pkl','wb'))
    S=collections.Counter(t for f,o in R for _,t in o)
    print(len(F),sorted(((len(o),f) for f,o in R if o),reverse=True)[:60])
