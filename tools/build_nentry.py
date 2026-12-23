"""이름 입력: 읽기별 한자 목록 50칸 → 한글(자음 10묶음 × 모음 5묶음). build_text 다음에 돌린다"""
import sys,struct; sys.path.insert(0,'tools'); import enc,gd
CHO='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
COL=['ㄱㄲㅋ','ㄴ','ㄷㄸㅌ','ㄹ','ㅁ','ㅂㅃㅍ','ㅅㅆ','ㅇ','ㅈㅉㅊ','ㅎ']
ROW=[(0,1,2,3),(4,5,6,7),(8,9,10,11,12),(13,14,15,16,17),(18,19,20)]
KEY=[[chr(0xac00+(CHO.index(c[0])*21+r[0])*28) for c in COL] for r in ROW]
P='build/files/FLOW_PRG/N_ENTRY.BIN'; B=0x8c8d0000; T=0xc784; A=0xe6d8; E=0xfe76
# 히라가나 판(5줄×10칸) 자리: 첫째 쪽 = 줄마다 첫 모음, 둘째 쪽 = 같은 칸의 거센소리·된소리. 칸 번호(줄*10+칸)가 한글 목록 번호와 같다
SUB={0:'ㅋ',2:'ㅌ',5:'ㅍ',6:'ㅆ',8:'ㅊ'}
BOARD=['\n'.join(''.join(r) for r in KEY),'\n'.join(''.join(chr(0xac00+(CHO.index(SUB[i])*21+r[0])*28) if i in SUB else '  ' for i in range(10)) for r in ROW)]
def lists():
    ks=enc.ks(); o=[]
    for r in ROW:
        for c in COL:
            L=[x for x in ks if CHO[(ord(x)-0xac00)//588] in c and (ord(x)-0xac00)%588//28 in r]
            o.append(sorted(L,key=lambda x:(c.index(CHO[(ord(x)-0xac00)//588]),ord(x))))
    assert sum(map(len,o))==2350; return o
if __name__=='__main__':
    o=gd.Disc().file('FLOW_PRG/N_ENTRY.BIN'); d=bytearray(open(P,'rb').read()); assert d[T:T+416]==o[T:T+416] and d[A:E]==o[A:E]; p=A
    for i,L in enumerate(lists()):
        s=b''.join(struct.pack('<H',enc.code(x)) for x in L); struct.pack_into('<II',d,T+i*8,B+p,len(L)); d[p:p+len(s)]=s; p+=len(s)
    for k,t in zip((56312,56417),BOARD):
        e=enc.enc(t); assert o[k:o.find(b'\0',k)].count(b'\n')==4 and len(e)==104==o.find(b'\0',k)-k; d[k:k+104]=e
    assert p<=E; d[p:E]=bytes(E-p); open(P,'wb').write(d); print('글자판',hex(p),'최대',max(map(len,lists())),[''.join(r) for r in KEY])
