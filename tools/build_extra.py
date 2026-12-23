"""추출기가 못 잡는 글: 앞에 표 자료가 붙은 글, 가나 행·글자 고르기 목록. 제자리에만 넣는다(build_text 다음)"""
import sys,re,pickle; sys.path.insert(0,'tools'); import gd,enc,ko
G=dict(zip('あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん','아이우에오카키쿠케코사시스세소타치츠테토나니누네노하히후헤호마미무메모야유요라리루레로와오응'))
FIX=[('SEARCH',167942,None),('TRAINING',431032,None)]+[('HOMETOWN',k,None) for k in (89082,90720,113400,131166,153090,172620,179802,184212,207648,228816)]
def main():
    D=gd.Disc(); n=0
    def rd(f): return D.file(f'FLOW_PRG/{f}.BIN'),bytearray(open(f'build/files/FLOW_PRG/{f}.BIN','rb').read())
    J={}
    for f,k,_ in FIX: J.setdefault(f,[]).append(k)
    for f in ('PLNUMSET','PL_EDIT','HOMETOWN'): J.setdefault(f,[])
    for f,L in J.items():
        o,d=rd(f); W=[]
        for k in L: s=o[k:o.find(b'\0',k)].decode('cp932'); W.append((k,s,ko.ko(s)[0]))
        if f=='HOMETOWN':
            a=o.find('あ～'.encode('cp932')+bytes(4))
            for i in range(60):
                s=o[a+8*i:a+8*i+4].decode('cp932')
                if s[1:]!='～': break
                W.append((a+8*i,s,G[s[0]]+'～'))
        elif f in ('PLNUMSET','PL_EDIT'):
            a=o.find('あ'.encode('cp932')+b'\0\0'+'い'.encode('cp932')+b'\0\0'); i=0
            while (c:=o[a+4*i:a+4*i+4])[2:]==b'\0\0' and c[:1]==b'\x82': s=c[:2].decode('cp932'); W.append((a+4*i,s,G[s])); i+=1
        for k,s,t in W:
            x=s.encode('cp932'); y=enc.enc(t); assert o[k:k+len(x)+1]==x+b'\0' and (d[k:k+len(x)]==x or d[k:k+len(y)]==y),(f,k,s,t); c=34 if f=='HOMETOWN' and k in L else len(x)   # 지명 기록의 이름 칸 35B
            assert len(y)<=c and not any(o[k+len(x):k+c+1]),(f,s,t,len(y)-len(x)); d[k:k+c]=y+bytes(c-len(y)); n+=1
        open(f'build/files/FLOW_PRG/{f}.BIN','wb').write(d); print(f,len(W),[t for _,_,t in W][:12])
    print('덧붙임',n)
if __name__=='__main__': main()
