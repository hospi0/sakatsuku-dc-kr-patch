#!/usr/bin/env python3
"""중계 자막 낱말 줄바꿈 훅 (GAME.BIN, 적재 0x8c2d0000, 리틀 엔디언 SH-4)

자막 글자를 하나 꺼내기 직전(0x8c31effa)에 끼어든다.
 - 줄 첫머리·부호(, . ! ?) 뒤의 공백은 건너뛴다(조각마다 앞에 공백을 하나 넣어 두므로)
 - 다음 낱말이 37칸을 넘으면 줄을 바꾼다
코드 자리 = 개발용 멈춤 검사 두 곳(디버그 값이 5가 아니면 무한 반복하던 곳)."""
import struct,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sh2asm
B=0x8c2d0000; SITE=0x8c31effa; A=0x8c31eec8; AEND=0x8c31ef70; C=0x8c31ed64; CEND=0x8c31edf4
BUF=0x8c4c136c; MOD=0x8c013460; VAR=0x8c31edf4

ISP="""
isp:
 cmp/eq #0x2c,r0
 bt ispe
 cmp/eq #0x2e,r0
 bt ispe
 cmp/eq #0x21,r0
 bt ispe
 cmp/eq #0x3f,r0
ispe:
 rts
 nop
done:
 mov.l @(12,r14),r3
 mov.w @(6,r14),r0
 mov.b @(r0,r3),r0
 bsr isp
 nop
 mov #0,r0
 bf dz
 mov #1,r0
dz:
 mov.l #%d,r6
 mov.b r0,@r6
 mov.l @(12,r14),r3
 bra BACK
 mov r11,r6
wrap:
 mov #1,r0
 mov.b r0,@r7
 mov.l @(12,r14),r3
 mov.w @(6,r14),r0
 mov.b @(r0,r3),r0
 cmp/eq #32,r0
 bf done
 mov.w @(6,r14),r0
 add #1,r0
 bra done
 mov.w r0,@(6,r14)
"""%VAR
MAIN="""
 mov.l @(12,r14),r3
 mov.w @(6,r14),r0
 add r0,r3
 mov.l #%d,r7
 mov.w @(2,r7),r0
 mov r0,r1
 mov.l #%d,r2
 jsr @r2
 mov #3,r0
 mov #82,r1
 mul.l r1,r0
 sts macl,r2
 add r7,r2
 mov.b @(13,r2),r0
 mov r0,r2
 mov.b @r7,r0
 tst r0,r0
 bt a0
 mov #0,r2
a0:
 mov.l #%d,r6
 mov.b @r6,r1
 mov #0,r5
 mov.b @r3,r0
 cmp/eq #32,r0
 bf notsp
 tst r2,r2
 bt skip
 tst r1,r1
 bf skip
 mov #1,r5
 bra meas
 add #1,r3
skip:
 mov.w @(6,r14),r0
 add #1,r0
 mov.w r0,@(6,r14)
 bra meas
 add #1,r3
notsp:
 tst r1,r1
 bt go
 bsr isp
 nop
 bt go
meas:
 mov r3,r4
 add r2,r5
loop:
 mov.b @r4+,r0
 tst r0,r0
 bt endw
 cmp/eq #32,r0
 bt endw
 cmp/eq #37,r0
 bt endw
 cmp/pz r0
 bt one
 add #1,r4
 bra loop
 add #2,r5
one:
 bsr isp
 add #1,r5
 bf loop
 mov.b @r4,r0
 bsr isp
 nop
 bt loop
endw:
 tst r2,r2
 bt go
 mov #37,r0
 cmp/gt r0,r5
 bf go
 bra wrap
 nop
go:
 bra done
 nop
"""%(BUF,MOD,VAR)
import re
def asm_le(src,base,ext):
    """외부 이름(ext: 이름→주소)은 라벨 줄을 가짜로 못 넣으니 sh2asm 의 라벨 표에 끼운다"""
    lab,n={},0
    for l in src.split('\n'):
        l=l.split(';')[0].strip()
        if not l: continue
        if l.endswith(':'): lab[l[:-1]]=base+n*2
        else: n+=1
    # 바깥 분기는 자리만 잡고 직접 부호화
    L=[];fix=[];k=0
    for l in src.split('\n'):
        s=l.split(';')[0].strip()
        if not s: continue
        if s.endswith(':'): L.append(s); continue
        m=re.match(r'(bra|bsr)\s+(\w+)$',s)
        if m and m.group(2) in ext:
            d=(ext[m.group(2)]-(base+k*2+4))//2; assert -2048<=d<2048
            fix.append((k,(0xa000 if m.group(1)=='bra' else 0xb000)|(d&0xfff))); s='nop'
        L.append(s); k+=1
    b=bytearray(sh2asm.assemble('\n'.join(L),base))
    for i,w in fix: struct.pack_into('>H',b,i*2,w)
    p=((base+k*2+3)&~3)-base; out=bytearray()
    for i in range(0,min(p,len(b)),2): out+=b[i:i+2][::-1]
    for i in range(p,len(b),4): out+=b[i:i+4][::-1]
    return bytes(out),lab
def apply(g):
    g=bytearray(g)
    def put(a,b,old=None):
        o=a-B
        if old is not None: assert g[o:o+len(old)]==old,(hex(a),g[o:o+len(old)].hex())
        g[o:o+len(b)]=b
    H=lambda *w:struct.pack('<%dH'%len(w),*w)
    bra=lambda f,t:0xa000|(((t-f-4)//2)&0xfff)
    # 멈춤 검사 두 곳 건너뛰기
    put(0x8c31ed5e,H(bra(0x8c31ed5e,0x8c31ee0c),9),H(0x8955,0x904e))
    put(0x8c31eec4,H(bra(0x8c31eec4,0x8c31ef70),9),H(0x8954,0x904f))
    c,lc=asm_le(ISP,C,{'BACK':SITE+4}); assert C+len(c)<=CEND,len(c)
    m,_=asm_le(MAIN,A,{k:lc[k] for k in('isp','done','wrap')}); assert A+len(m)<=AEND,len(m)
    put(C,c); put(A,m); put(VAR,b'\0\0\0\0')
    put(SITE,H(bra(SITE,A),0x66b3),H(0x53e3,0x66b3))
    return bytes(g)
if __name__=='__main__':
    import gd
    g=open('work/game.bin','rb').read(); n=apply(g)
    print('바뀐 바이트',sum(a!=b for a,b in zip(g,n)))
