"""파일별 SJIS 글 양과 머리 모양 (읽기 전용)"""
import sys,re; sys.path.insert(0,'tools'); import gd
from concurrent.futures import ProcessPoolExecutor
R=re.compile(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\xa1-\xdf\n]){4,}\0')
KA=re.compile(r'[ぁ-んァ-ヶ]')
def ok(b):
    try: s=b[:-1].decode('cp932')
    except UnicodeDecodeError: return None
    n=sum(1 for c in s if 'ぁ'<=c<='ん' or 'ァ'<=c<='ー' or '一'<=c<='龥' or c in '、。　「」『』！？'); return s if n>=2 and n*2>=len(s) and KA.search(s) else None
def one(f):
    D=gd.Disc(); d=D.file(f) if D.F[f][1]<2e8 else D.rd(D.F[f][0],40<<20); L=[x for m in R.finditer(d) if (x:=ok(m.group()))]; return f,len(d),d[:16].hex(' ',4),len(L),sum(map(len,L)),L[:3]
if __name__=='__main__':
    D=gd.Disc(); fs=[f for f in D.F if not f.endswith(('.MSB','.GIF','.MPB'))]
    with ProcessPoolExecutor(6) as e: r=list(e.map(one,fs,chunksize=8))
    for x in sorted(r,key=lambda x:-x[4])[:45]: print(*x[:5],[s[:24] for s in x[5]])
    print('합',sum(x[3] for x in r),sum(x[4] for x in r))
    import collections; g=collections.defaultdict(list)
    for x in r: g[(x[0].rsplit('.',1)[1],x[2][:8])].append(x[0])
    for k,v in sorted(g.items(),key=lambda x:-len(x[1]))[:45]: print(k,len(v),v[:3])
