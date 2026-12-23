"""선수 이름표(30B = 한자 성명 14B + 반각 가나 읽기 16B) 찾기"""
import sys,re,collections; sys.path.insert(0,'tools'); import gd
KJ=rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[ -~]|[\xa1-\xdf])+'
def recs(d):
    """(자리, 이름, 읽기) — 읽기가 반각 가나이고 이름 칸 14B 안"""
    for m in re.finditer(rb'(?=\0([\xa6-\xdf][\xa6-\xdf .\xa5]{0,14})\0)',d):
        o=m.start(1)
        # 앞쪽 이름
        for p in (o-14,):
            s=d[p:o]; n=s.split(b'\0')[0]
            if n and not any(s[len(n):]) and len(n)<14 and re.fullmatch(KJ,n) and d[p-1]==0 and n[0]>=0x80:
                yield p,n,m.group(1)
if __name__=='__main__':
    D=gd.Disc(); C=collections.Counter(); F=collections.Counter(); ex={}
    for f in D.F:
        if not f.endswith(('.BIN','.DAT')) or f.startswith(('BCAST','SSONG','SOUND')): continue
        k=0
        for p,n,r in recs(D.file(f)): C[n,r]+=1; k+=1; ex.setdefault((n,r),(f,p))
        if k: F[f]=k
    print(len(C),sum(C.values())); print(F.most_common(60)); L=[(a.decode('cp932','replace'),b.decode('cp932'),c,ex[a,b]) for (a,b),c in C.items()]
    print(L[:10]); print(L[-60:]); print([x for x in L if x[2]<5][:60])
