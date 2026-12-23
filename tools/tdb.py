"""번역 사전: 원문 문장 → 번역. tdb.D (문장), tdb.S (짧은 글·통째)"""
import json,re,glob,os,sys; sys.path.insert(0,'tools'); import units,chk
P=json.load(open('trans/p.json',encoding='utf-8')); D=json.load(open('trans/ko/done0.json',encoding='utf-8'))
for k in P:
    for n,t in chk.load(k).items(): D[P[k][n-1]]=t
def parts(s):
    """[(원문 조각, 번역|None)] , 구조 글 여부"""
    st=units.structured(units.fw(s)); return [(u,D.get(u) if units.JP.search(u) else u) for u in units.prep(s)],st
