import sys,pickle,collections; sys.path.insert(0,'tools'); import ko,enc,units
R=pickle.load(open('work/ext.pkl','rb')); P=collections.defaultdict(dict); n=0; T={}
over=collections.Counter(); tot=collections.Counter(); sl=collections.Counter(); bad=set()
for f,(b,G,M) in R.items():
    for a,(x,p) in G.items():
        s=x.decode('cp932'); t,e=ko.ko(s)
        if e: P[e.split(' ')[0]+(' '+e.split(' ')[1] if e.startswith('줄') else '')][s]=(f,t,e)
        if t is None: continue
        try: y=enc.enc(t)
        except UnicodeEncodeError as z: bad.add((z.object[z.start],s[:20])); continue
        cap=(len(x)+4)//4*4-1; tot[f]+=1
        if len(y)>cap: over[f]+=len(y)+4-cap; 
        else: sl[f]+=cap-len(y)
print({k:len(v) for k,v in P.items()},'못 쓰는 글자',bad)
print('넘는 바이트/남는 바이트',[(f[9:],over[f],sl[f]) for f in sorted(over,key=lambda f:sl[f]-over[f])[:15]])
pickle.dump(dict(P),open('work/prob.pkl','wb'))
for k,v in P.items():
    print('##',k)
    for s,(f,t,e) in list(v.items())[:14]: print(f[9:],repr(s)[:110],'=>',repr(t)[:120],e[:60])
