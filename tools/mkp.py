"""아직 번역 안 된 문장 → work/src/P??.txt (줄 번호가 곧 번호). trans/p.json = {묶음:[문장…]}"""
import sys,json,os; sys.path.insert(0,'tools'); import units,mksrc
D=json.load(open('trans/ko/done0.json',encoding='utf-8')); L=mksrc.longs(); U={}
for f,a,s in L:
    for u in units.prep(s):
        if units.JP.search(u) and u not in D and len(units.JP.findall(u))>1: U.setdefault(u,f.split('/')[-1])
P={}; n=1; o=[]; z=0; fl=''
for u,f in U.items():
    if f!=fl and o: o.append('## '+f)
    fl=f; o.append(u); z+=len(u)+2
    if z>17500: P[f'P{n:02d}']=o; n+=1; o=[]; z=0
P[f'P{n:02d}']=o
assert not os.path.exists('trans/p.json'),'이미 있음'
json.dump(P,open('trans/p.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
for k,o in P.items(): open(f'work/src/{k}.txt','w',encoding='utf-8').write('\n'.join(o))
print(len(U),sum(map(len,U)),len(P),[len(o) for o in P.values()])
