"""FONT.BIN 두 사본: 한글(trans/charmap.txt)을 1수준 한자 칸에 24×24 4bpp 로. 바탕=15, 글자=0. 반각 글꼴·파일 크기는 그대로."""
import sys,os,struct; sys.path.insert(0,'tools'); import numpy as np,gd,bz,pack,enc,font
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('C:/claude/utils/font/nanum-gothic/NanumGothicBold.ttf',23)
def no(v): h,l=v>>8,v&255; return 0x196+l if h==0x88 else (h-0x89)*188+0x293+l-64-(l>0x7f) if h>=0x89 else (h-0x81)*188+l-64-(l>0x7f)
def glyph(c):
    im=Image.new('L',(24,24)); ImageDraw.Draw(im).text((12,21),c,font=F,fill=255,anchor='ms'); return 15-(np.array(im).astype(int)*15+127)//255
def one(c): g=glyph(c); return c,pack.bz(((g[:,::2]<<4)|g[:,1::2]).astype(np.uint8).tobytes())
def build(d):
    from concurrent.futures import ProcessPoolExecutor
    n,a,b,h=struct.unpack_from('<4I',d); o=struct.unpack_from(f'<{n}I',d,a); Z=[]
    for i in range(n): q=bz.unbz(d,b+o[i]); Z.append(d[b+o[i]:q[1]])
    ix=[no(enc.code(c)) for c in enc.M]; assert len(set(ix))==len(ix) and min(ix)==565 and max(ix)<0xDCA
    with ProcessPoolExecutor(10) as e:
        for (c,z),i in zip(e.map(one,enc.M,chunksize=64),ix): Z[i]=z
    O=bytearray(); T=[]
    for z in Z: T.append(len(O)); O+=z
    print('글자',len(ix),'자료',len(O),'자리',h-b); assert b+len(O)<=h
    r=bytearray(d); struct.pack_into(f'<{n}I',r,a,*T); r[b:h]=O.ljust(h-b,b'\0'); assert r[h:]==d[h:] and len(r)==len(d)
    G=font.load(r); G0=font.load(d); S=set(ix)
    for i in range(n): assert i in S or (G[i]==G0[i]).all()
    for c,i in zip(enc.M,ix): assert (G[i]==glyph(c)).all(),c
    return bytes(r),G
if __name__=='__main__':
    D=gd.Disc(); d=D.file('FONT.BIN'); assert d==D.file('ATFIRST/FONT.BIN'); r,G=build(d)
    for f in('FONT.BIN','ATFIRST/FONT.BIN'): os.makedirs(os.path.dirname('build/files/'+f),exist_ok=True); open('build/files/'+f,'wb').write(r)
    print('바탕 값',int(font.load(d)[600].max()),int(font.load(d)[600].min()))
    L=['선수를 영입하시겠습니까?힘찬 퀘스트','클럽하우스 스타디움 하스피 감독님']
    def cell(c): 
        b=enc.enc(c); 
        if len(b)==1:
            q=struct.unpack_from('<I',r,12)[0]+(b[0]-32)*144; x=np.frombuffer(r[q:q+144],np.uint8); return np.stack([x>>4,x&15],-1).reshape(24,12)
        return G[no(b[0]<<8|b[1])]
    R=[np.concatenate([cell(c) for c in l],1) for l in L]; w=max(x.shape[1] for x in R)
    I=np.concatenate([np.pad(x,((3,3),(0,w-x.shape[1])),constant_values=15) for x in R]); Image.fromarray(((15-I)*17).astype(np.uint8)).resize((w*2,I.shape[0]*2),0).save('work/pv/font.png')
