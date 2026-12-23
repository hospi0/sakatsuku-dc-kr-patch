"""중계 클립 머리 글 → 한글. 결과 = build/sectors.pkl {(파일, 섹터 번호): 2048B}(build_disc 가 트랙에 쓴다)
조각은 화면에서 그대로 이어 찍히므로 앞에 공백을 하나 넣는다(줄 첫머리·부호 뒤 공백은 GAME.BIN 훅이 건너뛴다)."""
import sys,json,pickle,re,struct,collections; sys.path.insert(0,'tools'); import enc,bc_auto
GLUE=re.compile(r'^(이라는|을 입고|일까요\?$)')
def main():
    U=json.load(open('trans/bc_units.json',encoding='utf-8')); K={}
    for i in range(15):
        for l in open(f'trans/bc/{i:02d}.txt',encoding='utf-8'):
            a,b=l.rstrip('\n').split(' ',1); assert int(a) not in K; K[int(a)]=b
    assert sorted(K)==list(range(len(U['keys'])))
    B=pickle.load(open('work/bcast.pkl','rb')); H=pickle.load(open('work/bchead.pkl','rb')); O={}; bad=collections.Counter(); mx=0; T=set(); rows=[]
    for p,n,z,h,t in B:
        b=H[p]; X=[x for x in struct.unpack_from('<8I',b,0x60) if x]; ts=[b[x:b.index(b'\0',x)].decode('cp932') for x in X]
        end=max(b.index(b'\0',x) for x in X); assert not any(b[end:]) and X[0]==0x80
        if not any(ts): continue
        d,f=n.split('\\'); i=U['map'].get(str(p))
        s=K[i] if i is not None else bc_auto.name(ts) if d=='name' else bc_auto.ko(f,ts[0])
        s=enc.norm(s.strip()); assert s,(n,ts)
        if re.search(r'[ぁ-ゖァ-ヺ一-鿿ｦ-ﾟ]|  |[0-9A-Za-z]{0}\t',s): bad[(n,s)]+=1
        y=(b'' if GLUE.match(s) else b' ')+enc.enc(s); assert b'%' not in y or i is not None
        if b'%' in y: bad[('%',s)]+=1
        mx=max(mx,len(y)); rows.append((n,ts[0],s)); T|=set(s)
        c=bytearray(b); c[0x80:end]=bytes(end-0x80); c[0x80:0x80+len(y)+1]=y+b'\0'
        for k in range(len(X)): struct.pack_into('<I',c,0x60+4*k,0x80)
        O[('BCAST/BCAST.BIN',p//2048)]=bytes(c)
    enc.save(); pickle.dump(O,open('build/sectors.pkl','wb')); pickle.dump(rows,open('work/bc_rows.pkl','wb'))
    print('클립',len(B),'바꿈',len(O),'최대 바이트',mx,'글자 배정',len(enc.M),'글자 종류',len(T)); print('의심',len(bad),list(bad)[:40])
    print('한글 아닌 글자',''.join(sorted(c for c in T if not '가'<=c<='힣')))
if __name__=='__main__': main()
