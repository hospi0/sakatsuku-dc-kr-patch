"""손 다듬기 목록 → trans/ko/tight.json {다듬기 전 글: 짧은 글}"""
import sys,json,pickle; sys.path.insert(0,'tools'); import enc,tight,ko,re
o=pickle.load(open('work/ov1.pkl','rb')); J={}; left=[]
tight.HAND={}
ed={}
for l in open('trans/ko/tight1.txt',encoding='utf-8'):
    i,e=l.rstrip('\n').split('|',1); ed[int(i)]=[x.split('>',1) for x in re.split(r';(?=[^;>]*>)',e)]
def raw(s):
    p,_=ko.paras(s); t=''.join((' ' if i and not re.search(r'[.!?…」』:,]@?=?$',p[i-1]) else '')+x for i,x in enumerate(p)); return ko.fix(s,t)
for i,(s,f,w,u) in enumerate(o):
    v=u
    for a,b in ed.get(i,[]):
        if a not in v: print('못 찾음',i,a,'|',v)
        v=v.replace(a,b)
    k=raw(s) if ko.paras(s)[0] else None
    v=v.strip()
    if i in ed: J[k.strip()]=v
json.dump(J,open('trans/ko/tight.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(J))
