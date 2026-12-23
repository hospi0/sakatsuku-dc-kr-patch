"""중계 글 가운데 이름·팀·경기장·숫자·유니폼 클립을 규칙으로 옮긴다. ko(파일 이름, 원문) → 번역"""
import re,sys,unicodedata; sys.path.insert(0,'tools'); import sdb,kana
import bc_nat
nf=lambda s:re.sub(' +',' ',unicodedata.normalize('NFKC',s)).strip()
AUTO=re.compile(r'^(yh_stadi_\d|yh_tm_|yh_num_|yh_gm_setu_|yh_gm_pre_|yh_time_min_|yh_uniform_)')
NAT={**bc_nat.N,'ヨーロッパ':'유럽','南米':'남미','中東':'중동','アジア':'아시아','日本':'일본','世界':'세계','セガ':'세가','謎のセガ':'수수께끼의 세가','謎の極東':'수수께끼의 극동','US':'US'}
CITY=dict(p.split('=') for p in '''鹿島=카시마 市原=이치하라 柏=카시와 浦和=우라와 川崎=카와사키 横浜=요코하마 平塚=히라츠카 清水=시미즈 磐田=이와타 名古屋=나고야 京都=쿄토 大阪=오사카 神戸=코베 広島=히로시마 福岡=후쿠오카 札幌=삿포로 仙台=센다이 山形=야마가타 大宮=오미야 東京=도쿄 甲府=코후 新潟=니가타 鳥栖=토스 大分=오이타 水戸=미토
ブダペスト=부다페스트 メキシコシティー=멕시코시티 リエカ=리예카 ゴイアス=고이아스 ボローニャ=볼로냐 クラスノボーツク=크라스노보츠크 ブエノスアイレス=부에노스아이레스 ロサンゼルス=로스앤젤레스 サンガ=상가 FC東京=FC도쿄 トポリーノ=토폴리노
Jウェスト=J웨스트 Jイースト=J이스트 ドリーム=드림 世界選抜=세계_선발 欧州選抜=유럽_선발 欧州スーパースターズ=유럽_슈퍼스타즈 南米スーパースターズ=남미_슈퍼스타즈 アジアスターズ=아시아_스타즈 ジャパンスターズ=재팬_스타즈 サカつくスターズ=사카츠쿠_스타즈 ワールドスターズ=월드_스타즈 ドリームスターズ=드림_스타즈 U.K.レジェンズ=UK_레전즈 ドイツレジェンズ=독일_레전즈 オランダレジェンズ=네덜란드_레전즈 イタリアレジェンズ=이탈리아_레전즈 ブラジルレジェンズ=브라질_레전즈 アルゼンチンレジェンズ=아르헨티나_레전즈 ウィングファームズ=윙팜즈 アフリカスターズ=아프리카_스타즈 日本学生選抜=일본_학생_선발 世界学生選抜=세계_학생_선발 アジアOB選抜=아시아_OB_선발 世界OB選抜=세계_OB_선발'''.split())
COL={'白':'흰색','赤':'빨간색','青':'파란색','緑':'초록색','黄色':'노란색','オレンジ':'주황색','水色':'하늘색','紺色':'남색','黒':'검은색','ピンク':'분홍색','紫':'보라색'}
UNI={'ホーム用ユニフォーム':'홈 유니폼','アウェー用ユニフォーム':'원정 유니폼','ビジター用のユニフォーム':'방문 팀 유니폼','ホーム用の':'홈','アウェー用の':'원정','身をつつみます、':'을 입고 있습니다,','身にまといます、':'을 입고 있습니다,'}
def team(s):
    s=s.strip('・ '); k=s.replace('・','').replace(' ','')
    r=NAT.get(k) or CITY.get(k) or sdb.KA.get(s) or sdb.KA.get(k)
    if r: return r.replace('_',' ')
    if re.search('[一-鿿]',k): raise KeyError(s)
    return sdb.kn(s)
def tm(s):
    s=nf(s); vs=''
    if s.endswith('対'): vs=' 대 '; s=s[:-1].strip()
    if s.endswith('代表'): return team(s[:-2])+' 대표'+vs
    if s.endswith('FC') and len(s)>2: return team(s[:-2])+'FC'+vs
    return team(s)+vs
def num(s):
    s=nf(s)
    for a,b in ((r'(\d+)分',r'\1분'),(r'勝ち点(\d+)',r'승점 \1'),(r'(\d+)(?:引き)?分け',r'\1무'),(r'引き分けなし','무승부 없음'),(r'(\d+)勝',r'\1승'),(r'(\d+)[敗負]',r'\1패'),(r'(\d+)対',r'\1대'),(r'背番号','등번호 '),(r'(\d+)番',r'\1번'),(r'(\d+)点目(!*)',r'\1번째 골\2'),(r'(\d+)(!*)',r'\1\2'),
        (r'(現在)?首位。?',r'\1선두.'),(r'(現在)?トップ。?',r'\1톱.'),(r'(現在)?第(\d+)位。?',r'\1\2위.'),(r'(現在)?最下位。?',r'\1최하위.'),(r'第(\d+)節',r'제\1절'),(r'(\d+)回戦',r'\1회전'),('開幕戦','개막전'),('最終節','최종절'),('最終戦','최종전'),
        (r'予選リーグ第?(\w)組',r'예선 리그 \1조'),(r'予選第?(\w)組',r'예선 \1조'),(r'予選グループ(\w)',r'예선 그룹 \1')):
        m=re.fullmatch(a,s)
        if m: return m.expand(b).replace('現在','현재 ') if m.re.groups else b
    raise KeyError(s)
NICK=dict(p.split('=') for p in '''ﾁｭｨﾙｼﾞ=튈르지 大砲=대포 日本の大砲=일본의_대포 ｱｼﾞｱの大砲=아시아의_대포 世界の大砲=세계의_대포 疾風=질풍 突風=돌풍 烈風=열풍 壁=벽 日本の壁=일본의_벽 ｱｼﾞｱの壁=아시아의_벽 世界の壁=세계의_벽 守護神=수호신 日本の守護神=일본의_수호신 ｱｼﾞｱの守護神=아시아의_수호신 世界の守護神=세계의_수호신 あばれん坊=난폭자 彗星=혜성 ﾘﾍﾞﾘｱの怪人=리베리아의_괴인 ｱｽﾞｰﾘの至宝=아주리의_보배 闘将=투장 ｱｼﾞｱの虎=아시아의_호랑이 天才=천재'''.split())
def name(ts):
    """이름: 첫 글(가나 읽기)로 한글을 만들고 표기 전부에 같은 글을 쓴다"""
    t=ts[0].strip().strip('・、')
    if t in NICK: return NICK[t].replace('_',' ')
    if sdb.nf(t) in sdb.FIX: return sdb.FIX[sdb.nf(t)]
    if re.search('[一-鿿]',t):
        r=sdb.tr(t)
        if r: return r
    return sdb.kn(t) if re.search('[ｦ-ﾟ]',t) else kana.conv(t) if not re.search('[一-鿿]',t) else None
def ko(f,s):
    x=nf(s)
    if f.startswith('yh_stadi_'):
        m=re.fullmatch('(.*?)(スタジアム)?',x); return team(m[1])+(' 스타디움' if m[2] else '')
    if f.startswith('yh_tm_'): return tm(s)
    if f.startswith('yh_uniform_'):
        if x in UNI: return UNI[x]
        m=re.fullmatch('(.+?)(?:と(.+?))?のユニフォーム',x); a=COL[m[1]]; return (a+'·'+COL[m[2]] if m[2] else a)+' 유니폼'
    return num(s)
