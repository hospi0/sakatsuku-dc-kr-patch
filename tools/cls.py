import pickle,re,sys,unicodedata,collections,json; sys.path.insert(0,'tools'); import kana
D=lambda p:dict(x.split('=',1) for x in open('trans/ko/'+p,encoding='utf-8').read().split())
SUR=D('surnames.txt'); GIV=D('given.txt'); TOWN=D('towns.txt')
nf=lambda s:unicodedata.normalize('NFKC',s)
KN=re.compile('[ァ-ヶー・ .A-Za-z-]+'); HN=re.compile('[ぁ-んー ]+'); KJ=re.compile('[一-龥々ヶノ]')
def rare(s): return sum(c.encode('cp932')[0]>=0x99 for c in s if '一'<=c<='龥')
DBG=re.compile(r'%f|%x|%0\dd|num|team|match|abil|eval|\[%|\(%|:%|: %|=|>>|TREE|PWK|Nl|不正|初期化|バッファ|デバッグ|テクスチャ|ロードし|メモリ|文字列ワーク|フラグ|反映|番号|DAT|カウンタ|データセット|[a-z]{4}|開始$|終了$|エラー|ダミー|失敗|変動')
if __name__=='__main__':
    m=pickle.load(open('work/miss.pkl','rb')); o=collections.defaultdict(list)
    for s,fs in m.items():
        t=nf(s).strip()
        hk=bool(re.search('[ｦ-ﾟ]',s))
        if re.search(r'[\x01-\x09\x0b-\x1f]',s): k='ctl'
        elif len(t)<2 : k='one'
        elif rare(s)>0 and len(s)>3 and not re.fullmatch('[一-龥々 ]+',s) and not re.search('[ぁ-ん]{2}',s): k='junk'
        elif DBG.search(s) and '@' not in s: k='dbg'
        elif hk and KN.fullmatch(t): k='kana'
        elif HN.fullmatch(t): k='hira'
        elif re.fullmatch('[一-龥々ヶノぁ-んァ-ヶー]{1,5} [一-龥々ヶノぁ-んァ-ヶー]{1,5}',t) and KJ.search(t): k='person'
        else: k='ui'
        o[k].append((s,sorted(fs)))
    pickle.dump(dict(o),open('work/cls.pkl','wb'))
    for k,v in o.items(): print(k,len(v),sum(len(s) for s,_ in v))
