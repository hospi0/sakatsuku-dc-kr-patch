# -*- coding: utf-8 -*-
"""8비트 LZ: 깃발 바이트(LSB 먼저) 1=그대로 · 0: 1ddddlll=거리 1~16·길이 2~9 / 0ddddddd nn = 거리 1~128·길이 nn+1"""
def unbz(d,p=0,n=1<<30):
    o=bytearray()
    while p<len(d) and len(o)<n:
        f=d[p]; p+=1
        for i in range(8):
            if p>=len(d): return bytes(o),p,'끊김'
            v=d[p]; p+=1
            if f>>i&1: o.append(v); continue
            if v&0x80: q=32-(v>>3); L=(v&7)+2
            else:
                if p>=len(d): return bytes(o),p,'끊김'
                q=128-v; L=d[p]+1; p+=1
                if L==1: return bytes(o),p,'끝%02x'%v
            if q>len(o): return bytes(o),p,'오류'
            for _ in range(L): o.append(o[-q])
    return bytes(o),p,'한도'
if __name__=='__main__':
    import sys; sys.path[:0]=['tools']
    import st
    d=open('work/disc/NAME.BIN','rb').read(); V=st.load('work/st/1.state')['VDP1_VRAM']
    o,p,e=unbz(d,0x90ec); t=V[384896:384896+len(o)]; k=next((i for i in range(len(o)) if o[i]!=t[i]),None)
    print(len(o),hex(p),e,'처음 다름',k)
    for f in('KEKKA.AIF','TOUNA08.CG'):
        z=open('work/disc/'+f,'rb').read(); o,p,e=unbz(z); print(f,len(z),len(o),hex(p),e)
