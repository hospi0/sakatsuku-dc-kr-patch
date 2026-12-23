"""짧은 글(메뉴·용어·이름·지명) 통째 번역. tr(s) → 번역 | None(못 함) | False(개발용·찌꺼기라 원문 유지)"""
import os,sys,re,pickle,ast,unicodedata; sys.path.insert(0,'tools'); import kana,cls
nf=lambda s:unicodedata.normalize('NFKC',s)
rd=lambda p:open('trans/ko/'+p,encoding='utf-8').read()
UI=[ast.literal_eval(l.split('\t')[0]) for l in open('trans/ui.txt',encoding='utf-8').read().split('\n') if l]
C=pickle.load(open('trans/cls.pkl','rb'))
U={}
for l in rd('U.txt').split('\n'):
    if l:
        n,t=l.split(' ',1); U[UI[int(n)]]=t.replace('\\n','\n')
for l in rd('choice.txt').split('\n'):
    if l: a,b=l.split('=',1); U[a.replace('|','\n')]=b.replace('|','\n')
for l in rd('place.txt').split('\n'):
    if l: a,b=l.split('=',1); U[a]=b
for l in rd('person.txt').split('\n'):
    if l: a,b=l.split('=',1); U[a]=b
KA={}
for w in rd('kana.txt').split():
    a,b=w.split('=',1); a,b=a.replace('_',' '),b.replace('_',' '); KA[nf(a)]=b
    if re.fullmatch('[ァ-ヶー]+ [ァ-ヶー]+',nf(a)): KA.setdefault(nf(a).replace(' ',''),b.replace(' ',''))
_K=[s for s,f in C['kana']]; JPN=set(_K[271:409]+_K[_K.index('ｱｲｻﾞﾜ'):_K.index('ﾜﾄ')+1])   # 일본 이름 읽기 구간
HOME={'あ～':0}
W=lambda t:sum(1 if ord(c)<128 else 2 for c in t)
def pad(s,r):
    """앞뒤 반각 공백으로 맞춘 칸은 같은 폭 유지"""
    b=s.strip(' '); L=len(s)-len(s.lstrip(' ')); T=len(s)-len(s.rstrip(' ')); g=W2(s)-W(r)
    if g<=0: return r
    if L and T: return ' '*(g//2)+r+' '*(g-g//2)
    return ' '*g+r if L else r+' '*g if T else r
W2=lambda s:len(s.encode('cp932','replace'))
FIX=dict(p.split('=') for p in open('trans/ko/foreign.txt',encoding='utf-8').read().split('|') if '=' in p) if os.path.exists('trans/ko/foreign.txt') else {}
def foreign(t):
    """외국 이름: ル 이 r 인 자리(페르난데스·메르카도)·끝의 t/d 를 가른다"""
    NX='(?=[ァ-ヺ])(?![ラリルレロァィェォッー]|$)'
    t=re.sub('(?<=[メヘベペセテヴネ])ル(?!ヴ|ファ|ソ)'+NX,'ㇽ',t); t=re.sub('(?<=[フヴ]ェ)ル(?!ソ)'+NX,'ㇽ',t)
    t=re.sub('(?<=カ)ル(?=[ドボテバモロ])','ㇽ',t); t=re.sub('(?<=マ)ル(?!デ|ド|ヴ|ム)'+NX,'ㇽ',t); t=re.sub('(?<=[ガハホナ])ル'+NX,'ㇽ',t); t=re.sub('(?<=オ)ル(?=[タテトチデネケギ])','ㇽ',t); t=re.sub('(?<=[ボポコゴ])ル(?=[タチテトヘヒジゲガネ])','ㇽ',t)
    if not re.search('(ベル|ヴェル|ネス|デス|フェク)ト$',t): t=re.sub('(?<=[ンールㇽイスフクプ])ト(?= |$)','ㇳ',t)
    if not re.search('(フェルナ|オㇽラ|アㇽマ)ンド$',t): t=re.sub('(?<=[ンーイキシチニヒミリギジビィウ])ド(?= |$)','ㇱ',t)
    t=re.sub('(?<=ブ)ル(?=[ァ-ヺ])(?![ラリルレロァィェォッー])','ㇽ',t); t=re.sub('ド(?=ウ[ィェ]|ワー)','ㇱ',t)
    t=re.sub('ト(?=[ラリルレロ])','ㇳ',t); t=re.sub('ド(?=[ラリルレロ])','ㇱ',t)
    return t
def kn(s):
    t=nf(s)
    if t in KA: return KA[t]
    if t in FIX: return FIX[t]
    if s in JPN: return kana.conv(''.join(chr(ord(c)-0x60) if 'ァ'<=c<='ヶ' else c for c in t))
    if s in kana.SP: return kana.SP[s]
    return ng(kana.conv(foreign(t)).replace('카르로','카를로'),t)
def ng(o,s): return re.sub('[가-힣]그(?= |$)',lambda m:chr(ord(m[0][0])+17) if (ord(m[0][0])-0xAC00)%28==4 else m[0],o) if re.search('ング(?= |$)',s) else o
def rule(t):
    x=nf(t)
    m=re.fullmatch(r'(\d+)(位|回戦敗退|級|段|人|年|点|歳|試合)',x)
    if m: return m[1]+{'位':'위','回戦敗退':'회전 탈락','級':'급','段':'단','人':'명','年':'년','点':'점','歳':'세','試合':'경기'}[m[2]]
    return {'初段':'초단','免許皆伝':'오의 전수','完全制覇':'완전 제패'}.get(x)
KEEP=set()
for k in ('dbg','junk','ctl'): KEEP|={s for s,f in C[k]}
KEEP|={s for s,f in C['one']}
def tr(s):
    if s in U: return U[s]
    t=s.strip(' ')
    if not t: return s
    if t in U: return pad(s,U[t])
    r=rule(t)
    if r: return pad(s,r)
    x=nf(t)
    if x in KA: return pad(s,KA[x])
    if cls.KN.fullmatch(x) and re.search('[ァ-ヶ]',x):
        return pad(s,kn(t)) if re.search('[ｦ-ﾟ]',t) else None
    if cls.HN.fullmatch(x) and len(x)>1: return pad(s,kana.conv(t))
    if t in cls.TOWN: return pad(s,cls.TOWN[t])
    SUF={'市':'시','郡':'군','区':'구','町':'마치','島':'섬','県':'현','府':'부','都':'도','村':'무라'}
    if t[:-1] in cls.TOWN and t[-1] in SUF: return pad(s,cls.TOWN[t[:-1]]+SUF[t[-1]])
    if ' ' in t and t.count(' ')==1:
        a,b=t.split(' ')
        if a in cls.SUR and b in cls.GIV: return pad(s,cls.SUR[a]+' '+cls.GIV[b])
    if s in KEEP or s in UIS: return False
    return None
UIS=set(UI)
if __name__=='__main__':
    m=pickle.load(open('work/miss.pkl','rb')); o={None:[],False:[]}; n=0
    for s,f in m.items():
        r=tr(s)
        if r is None or r is False: o[r].append((s,sorted(f)[0]))
        else: n+=1
    print('됨',n,'못함',len(o[None]),'유지',len(o[False])); print(o[None][:80])
    Y=[(s,f) for s,f in o[False] if s in UIS and not re.search('[糟酔曙ﾀ-ﾟ]|維持費|ワーク|\\[\\d+\\]|\\(CM|\\(NM|今年\\)|去年\\)|SALESPOINT',s)]
    print(len(Y)); print(' ¦ '.join(s.replace('\n','\\n')+'['+f[:5]+']' for s,f in Y))
