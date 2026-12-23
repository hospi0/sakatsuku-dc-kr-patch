"""묶음 항목 = <머리 크기 u16, -nc-/-bz-, 1B, 압축 크기 u32, 원래 크기 u32 …, 이름> + 자료. 파일 안 어디에 있든 훑는다."""
import sys,re,struct,hashlib,pickle,collections; sys.path.insert(0,'tools'); import gd,bz
def items(d,base=0,path=()):
    p=0
    while (m:=re.compile(rb'-(nc|bz)-').search(d,p)):
        q=m.start()-2; p=m.end()
        if q<0: continue
        h,=struct.unpack_from('<H',d,q); 
        if not 24<h<200 or q+h>len(d): continue
        cs,os_=struct.unpack_from('<II',d,q+7)
        if q+h+cs>len(d)+8 or os_>1<<24: continue
        nm=re.search(rb'\x01([ -~]{3,20})',d[q+20:q+h]); nm=nm.group(1).decode() if nm else '?'
        b=d[q+h:q+h+cs]; ok=True
        if m.group(1)==b'bz': b=bz.unbz(b)[0]; ok=len(b)==os_
        yield path+((q,nm,m.group(1).decode(),cs,os_),),b,ok
        if m.group(1)==b'bz' and ok and re.search(rb'-(nc|bz)-',b): yield from items(b,0,path+((q,nm,'bz',cs,os_),))
def one(f):
    D=gd.Disc(); r=[]; d=D.file(f)
    for pth,b,ok in items(d):
        for m in re.finditer(rb'PVRT',b if pth[-1][2]=='bz' else b''):
            n,t,w,h=struct.unpack_from('<IIHH',b,m.start()+4); r.append((f,pth,m.start(),t&0xffff,w,h,hashlib.md5(b[m.start():m.start()+8+n]).hexdigest(),b[m.start():m.start()+8+n]))
        r.append((f,pth,None,ok))
    if not any(True for _ in items(d)) or 1:
        for m in re.finditer(rb'PVRT',d):
            n,t,w,h=struct.unpack_from('<IIHH',d,m.start()+4)
            if w in(8,16,32,64,128,256,512,1024) and h in(8,16,32,64,128,256,512,1024): r.append((f,(),m.start(),t&0xffff,w,h,hashlib.md5(d[m.start():m.start()+8+n]).hexdigest(),d[m.start():m.start()+8+n]))
    return r
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    D=gd.Disc(); fs=sorted([f for f,(l,z) in D.F.items() if not f.startswith(('BCAST','SSONG','SOUND','DP','GAME/BINDUNIF'))],key=lambda f:-D.F[f][1])
    with ProcessPoolExecutor(10) as e: R=[x for r in e.map(one,fs) for x in r]
    T=[x for x in R if x[2] is not None]; print('묶음',sum(x[2] is None for x in R),'못 풂',sum(x[2] is None and not x[3] for x in R)); U={}
    for x in T: U.setdefault(x[6],[]).append(x)
    print('PVR',len(T),'고유',len(U)); print(collections.Counter(hex(v[0][3]) for v in U.values()).most_common(20)); print(collections.Counter(v[0][4:6] for v in U.values()).most_common(15))
    print(collections.Counter(v[0][0].split('/')[0] for v in U.values()).most_common()); pickle.dump(U,open('work/tex.pkl','wb'))
