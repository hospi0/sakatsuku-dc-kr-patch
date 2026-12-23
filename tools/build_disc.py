"""build/files → build/트랙 사본(크기 같음), EDC·ECC 다시 계산, 되읽기·범위 밖 검산"""
import sys,os,shutil,hashlib,pickle; sys.path.insert(0,'tools'); import gd,cdmode1; import multiprocessing as mp
def fx(t): return t[0],bytes(cdmode1.fix(bytearray(t[1])))
def main():
    D=gd.Disc(); N={}
    for r,_,fs in os.walk('build/files'):
        for f in fs: p=os.path.join(r,f); k=os.path.relpath(p,'build/files').replace('\\','/'); N[k]=open(p,'rb').read(); assert len(N[k])==D.F[k][1],k
    X=pickle.load(open('build/sectors.pkl','rb')) if os.path.exists('build/sectors.pkl') else {}
    for t in D.t:
        J=[]; own=set()
        for (f,i),c in X.items():
            l=D.F[f][0]
            if not t.has(l): continue
            x=bytearray(t.raw(l+i)); assert len(c)==2048 and x[15]==1
            if x[16:2064]!=c: x[16:2064]=c; J.append((l+i,bytes(x))); own.add(l+i-t.lba+t.skip)
        for f,b in N.items():
            l,z=D.F[f]
            if not t.has(l) or D.file(f)==b: continue
            for i in range((z+2047)//2048):
                x=bytearray(t.raw(l+i)); c=b[i*2048:i*2048+2048]; assert x[15]==1
                if x[16:16+len(c)]!=c: x[16:16+len(c)]=c; J.append((l+i,bytes(x))); own.add(l+i-t.lba+t.skip)
        print('트랙',t.n,'바뀐 섹터',len(J))
        if not J: continue
        s=bytearray(t.raw(J[0][0])); assert bytes(cdmode1.fix(bytearray(s)))==bytes(s)   # 원본 규약 검산
        out='build/track%d.bin'%t.n; shutil.copyfile(t.p,out)
        with mp.Pool(12) as pool,open(out,'r+b') as f:
            for l,s in pool.imap_unordered(fx,J,64): f.seek((l-t.lba+t.skip)*2352); f.write(s)
        h=[hashlib.md5(),hashlib.md5()]; bad=0; i=0
        with open(t.p,'rb') as a,open(out,'rb') as b:
            while x:=a.read(2352*1024):
                y=b.read(2352*1024); h[0].update(x); h[1].update(y)
                if x!=y: bad+=sum(x[k:k+2352]!=y[k:k+2352] and i+k//2352 not in own for k in range(0,len(x),2352))
                i+=1024
        o=type(t).__new__(type(t)); o.__dict__.update(t.__dict__); o.f=open(out,'rb'); D2=gd.Disc.__new__(gd.Disc); D2.t=[o]
        dif=[f for f,b in N.items() if t.has(D.F[f][0]) and D2.rd(*D.F[f])!=b]+[k for k,c in X.items() if t.has(D.F[k[0]][0]) and D2.rd(D.F[k[0]][0]+k[1],2048)!=c]
        print('범위 밖',bad,'되읽기 다름',dif,'크기 같음',os.path.getsize(t.p)==os.path.getsize(out),'원본',h[0].hexdigest(),'패치',h[1].hexdigest()); assert not bad and not dif
if __name__=='__main__': main()
