"""FONT.BIN = <개수, 위치표 0x10, 자료 0x3910, 자료 크기> · 칸마다 bz 압축된 24x24 4bpp(288 B)"""
import sys,struct,numpy as np; sys.path.insert(0,'tools'); import gd,bz
def load(d):
    n,a,b,z=struct.unpack_from('<4I',d); o=struct.unpack_from(f'<{n}I',d,a); G=[]
    for i in range(n):
        g=bz.unbz(d,b+o[i])[0]; assert len(g)==288,(i,len(g)); x=np.frombuffer(g,np.uint8); G.append(np.stack([x>>4,x&15],-1).reshape(24,24))
    return G
