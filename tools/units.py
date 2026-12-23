"""원문 문자열 ↔ 문장 단위. 표기: {20}=@Y/#tk20#@ {s}=@Y/%s@ {P$3}=@P/$3@ 처럼 줄임. 줄바꿈 없앰, 반각 가나 → 전각"""
import re,unicodedata
HK=re.compile('[｡-ﾟ]+')
def fw(s): return HK.sub(lambda m:unicodedata.normalize('NFKC',m[0]),s)
SPL=re.compile(r'(?<=[。！？])(?![。！？」』）])(?!@(?![A-Z]/))|(?<=[。！？][」』）])|(?<=[。！？]@)(?![A-Z]/)')
def short(t):
    t=re.sub(r'@Y/#tk(\w+)#@',r'{\1}',t); t=re.sub(r'@Y/(%-?\d*\w)@',r'{\1}',t); return t
def full(t):
    t=re.sub(r'\{(%-?\d*\w)\}',r'@Y/\1@',t); return re.sub(r'\{(\w+)\}',r'@Y/#tk\1#@',t)
JP=re.compile('[ぁ-んァ-ヶー一-龥々]')
def prep(s):
    """앞 들여쓰기·빈 줄로 짜인 글은 줄마다, 나머지는 문장마다"""
    s=fw(s)
    if structured(s): return [x for x in s.split('\n')]
    return [short(x) for x in SPL.split(s.replace('\n','')) if x]
def structured(s): return bool(re.search(r'\n[ \u3000]|\n\n|^[\u3000・]',s)) or s.count('\n')>=5
