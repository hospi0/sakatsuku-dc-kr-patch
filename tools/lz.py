# -*- coding: utf-8 -*-
"""16비트 LZ: 깃발 워드(LSB 먼저) 1=워드 그대로, 0=[-거리(워드) i8][길이] ; 0000 = 끝(추정)"""
import struct
def unlz(d,p=0,add=1,mx=1<<22):
    o=[];s=p
    while p+2<=len(d) and len(o)*2<mx:
        f=struct.unpack_from('>H',d,p)[0]; p+=2
        for i in range(16):
            if p+2>len(d): return b''.join(x.to_bytes(2,'big') for x in o),p,'끊김'
            v=struct.unpack_from('>H',d,p)[0]; p+=2
            if f>>i&1: o.append(v); continue
            if v==0: return b''.join(x.to_bytes(2,'big') for x in o),p,'끝%02x'%(v&255)
            q=256-(v>>8)
            if q>len(o): return b''.join(x.to_bytes(2,'big') for x in o),p,'오류'
            for _ in range((v&255)+add): o.append(o[-q])
    return b''.join(x.to_bytes(2,'big') for x in o),p,'한도'
if __name__=='__main__':
    import glob,os
    for f in ['PRACTICE.SPR','PRACTICE.CEL','CMDSTDM.SPR','ZMTOUSI.SPR','SUPPORT1.D2Z','KEKKA.AIF','TOUNA08.CG']:
        d=open('work/disc/'+f,'rb').read()
        for add in(0,1,2):
            p=0;r=[]
            while p<len(d) and len(r)<30:
                o,q,e=unlz(d,p,add); r.append((hex(p),len(o),e)); 
                if e[:1]!='끝' : break
                p=q
            print(f,len(d),add,r)
