"""사카츠쿠 특대호(DC JP Rev A) GD-ROM 읽기 전용 판독. 트랙 시작 LBA 는 섹터 머리(MSF)로 실측."""
import os,struct
G='Saka Tsuku Tokudai-gou - J.League Pro Soccer Club o Tsukurou'
DIR=f'D:/hospi/My Documents/한글패치/DC/dc/{G} (Japan) (Rev A)/'
def tp(n,d=DIR): return f'{d}{G}! (Japan) (Rev A) (Track {n}).bin'
bcd=lambda b:(b>>4)*10+(b&15)
class T:
    def __init__(s,n,d=DIR):
        s.n=n; s.p=tp(n,d); s.f=open(s.p,'rb'); s.ns=os.path.getsize(s.p)//2352; s.skip=0
        while True:
            s.f.seek(s.skip*2352); r=s.f.read(16)
            if r[:12]==b'\0'+b'\xff'*10+b'\0' and r[15]==1: break
            s.skip+=1
        s.lba=(bcd(r[12])*60+bcd(r[13]))*75+bcd(r[14])-150
    def has(s,l): return s.lba<=l<s.lba+s.ns-s.skip
    def raw(s,l,n=1): s.f.seek((l-s.lba+s.skip)*2352); return s.f.read(2352*n)
class Disc:
    def __init__(s,d=DIR):
        s.t=[T(3,d),T(5,d)]; s.F={}
        pv=s.rd(s.t[0].lba+16,2048); assert pv[1:6]==b'CD001'
        todo=[(struct.unpack_from('<I',pv,158)[0],struct.unpack_from('<I',pv,166)[0],'')]
        while todo:
            l,z,p=todo.pop(); b=s.rd(l,z)
            for i in range(0,z,2048):
                q=i
                while q<i+2048 and b[q]:
                    a,n=struct.unpack_from('<I',b,q+2)[0],struct.unpack_from('<I',b,q+10)[0]; m=b[q+33:q+33+b[q+32]]
                    if b[q+25]&2:
                        if m not in(b'\0',b'\1'): todo.append((a,n,p+m.decode()+'/'))
                    else: s.F[p+m.decode().split(';')[0]]=(a,n)
                    q+=b[q]
    def rd(s,l,z):
        t=next(t for t in s.t if t.has(l)); n=(z+2047)//2048; r=t.raw(l,n); return b''.join(r[i*2352+16:i*2352+2064] for i in range(n))[:z]
    def file(s,f): return s.rd(*s.F[f])
if __name__=='__main__':
    D=Disc(); print([(t.n,t.lba,t.skip,t.ns) for t in D.t],len(D.F)); os.makedirs('work/disc',exist_ok=True)
    for f,(l,z) in sorted(D.F.items(),key=lambda x:x[1]): print(l,z,f)
