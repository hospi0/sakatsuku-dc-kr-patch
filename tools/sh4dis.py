"""python tools/sh4dis.py 주소(16진) [개수] [파일 적재주소] — capstone SH-4, 상수 풀 값 표시"""
import capstone as c,struct,sys,re
_m=c.Cs(c.CS_ARCH_SH,c.CS_MODE_SH4|c.CS_MODE_SHFPU)
def dis(b,B,a,n=80):
    o=[]
    for i in range(n):
        p=a-B+i*2; w=b[p:p+2]; x=next(_m.disasm(w,a+i*2),None); s=f'{x.mnemonic} {x.op_str}' if x else '.word'; v=w[0]|w[1]<<8
        if v>>12==0xd: q=((p+B)&~3)+4+(v&255)*4-B; s+=f' ={struct.unpack_from("<I",b,q)[0]:x}'
        if v>>12==9: q=(p+B)+4+(v&255)*2-B; s+=f' ={struct.unpack_from("<h",b,q)[0]:x}'
        o.append(f'{a+i*2:x} {s}')
    return o
if __name__=='__main__':
    f,B=(sys.argv[3],int(sys.argv[4],16)) if len(sys.argv)>4 else ('work/1st.bin',0x8c010000)
    print('\n'.join(dis(open(f,'rb').read(),B,int(sys.argv[1],16),int(sys.argv[2]) if len(sys.argv)>2 else 80)))
