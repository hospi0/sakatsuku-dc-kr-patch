"""응원가 견본 이름(GAME2/SS_SMP.BIN, 1,024B 간격, 이름 +6). 제자리, 길이 안"""
import sys,os; sys.path.insert(0,'tools'); import gd,enc
T={'AWW パンツァーリート':'AWW 판처리트','PS ダンジョン':'PS 던전','PS モタビア星':'PS 모타비아성','PS パルマ星':'PS 파르마성','Ｖゴール':'V골','セガ社歌':'세가 사가','標準応援歌':'표준 응원가','特大号 Domani':'특대호 Domani','特大号 Preghiera':'특대호 Preghiera','ｻﾝﾊﾞVamos a Carnaval':'삼바Vamos a Carnaval','ｻﾝﾊﾞQue es su nombre':'삼바Que es su nombre'}
o=gd.Disc().file('GAME2/SS_SMP.BIN'); d=bytearray(o); n=0
for k in range(6,len(o),1024):
    x=o[k:o.find(b'\0',k)]; t=x.decode('cp932').replace('！','！')
    if t in T:
        y=enc.enc(T[t]); assert len(y)<=20,t; d[k:k+max(len(x),len(y)+1)]=y+bytes(max(len(x)-len(y),1))   # 이름 칸은 20자 이름(MAGICAL SOUND SHOWER)이 들어가는 크기
        n+=1
assert n==len(T),n; os.makedirs('build/files/GAME2',exist_ok=True); open('build/files/GAME2/SS_SMP.BIN','wb').write(d); print('응원가',n)
