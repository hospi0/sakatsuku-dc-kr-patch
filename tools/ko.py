"""원문 문자열 → 게임에 넣을 번역(줄바꿈까지). ko(s,파일) → (글|None, 문제|None)"""
import sys,re,functools; sys.path.insert(0,'tools'); import tdb,sdb,units,enc,kana,tight
FM=re.compile(r'%-?\d*[a-zA-Z]|%%'); TOK=re.compile(r'%-?\d*[a-zA-Z]|#\w+#|@[A-Z0]/|@|=[A-Za-z]/|\$\w')
HAN=re.compile('[가-힣]')
def fix(s,t):
    """원문에 없는 % 는 전각으로"""
    n=len(FM.findall(s)); k=0; o='';i=0
    while i<len(t):
        m=FM.match(t,i)
        if m and k<n and m[0] in s: o+=m[0]; i=m.end(); k+=1; continue
        o+='％' if t[i]=='%' else t[i]; i+=1
    return enc.norm(o)
def paras(s):
    p,st=tdb.parts(s)
    if any(t is None for _,t in p): return None,st
    return [units.full(t) for _,t in p],st
JO=re.compile('^(은|는|이|가|을|를|의|에|에서|에게|로|으로|와|과|도|만|까지|부터|이나|처럼|보다|이라고|라고|입니다|이며|이고|인|며|하는|할|해|하면|하거나|하지|하고|합니다|하기|하게|했을|하며|된|될|되는|되어|됩니다|되지|되면|되고|집니다|습니다|들의|씩의|앗아|추고|보를|별로|컬|미터로?|해서|니|니다|도록|라고도|로서의|에게서|에게는|에는|에도|에서는|이지만|하도록|시킵니다|시킬지|하므로|하지만|합시다|할지)$')
def join(L):
    """줄마다 옮긴 도움말 → 한 문단"""
    t=''
    for l in L:
        l=l.strip()
        if not t: t=l; continue
        w=re.split('[ ,.。、」』@]',l)[0]; e=re.sub('@$','',t)[-1:]
        T=re.sub('@$','',t); g=T.endswith(('게','도록','다고','라고','려고','하고','을','를','로','주로')) or (T.endswith(('이','가','도','고')) and w[0] in '되된될됩')
        ns=(JO.match(w) and not (g and re.match('하|해|할|되|된|될|됩|했|합',w))) or (l[:2]=='다.' and t.endswith('니')) or e in '.!?…」』' 
        t+=('' if ns else ' ')+l
    for a,b in (('되어니다','됩니다'),('하고니다','합니다'),('져니다','집니다'),('어니다','습니다')): t=t.replace(a,b)
    return t
def helpk(p,s,wid=36,mx=None):
    """제목줄 + 문단들(빈 줄로 나뉨)"""
    mx=mx or max(9,s.count('\n')+1); o=[]; q=[]; bad=None; heads=0
    seg=[]
    for x in p+['']:
        if not x.strip():
            if q: seg.append(q); q=[]
            seg.append(None)
        elif not seg and not q and re.search('＞@$',x): seg.append(x)
        else: q.append(x)
    seg.pop()
    while seg and seg[-1] is None: seg.pop()
    room=mx-sum(1 for g in seg if g is None or isinstance(g,str)); P=[join(g) for g in seg if isinstance(g,list)]
    T=[fix(s,t) for t in P]; mn=[]
    for t in T:
        for k in range(1,mx+1):
            if enc.flow(t,wid,k): break
        mn.append(k)
    if sum(mn)>room: bad='줄 수 %d>%d'%(sum(mn)+mx-room,mx)
    it=iter(zip(T,mn))
    for g in seg:
        if g is None: o.append('')
        elif isinstance(g,str): o.append(fix(s,g))
        else: t,k=next(it); o+=enc.flow(t,wid,k) or [t]
    return '\n'.join(o),bad
OV={'''@K/＜ｽﾀﾐﾅ''':''}; OV.clear()
OV.update(__import__('json').load(open('trans/ko/ov.json',encoding='utf-8')))   # 통째로 다시 쓴 글 {원문: 번역(줄바꿈 포함)}
@functools.lru_cache(None)
def ko(s,wid=40,last=38,mx=3):
    if s in OV:
        t=fix(s,OV[s]); bad=[l for l in t.split("\n") if enc.W(l)>wid]
        return t,("구조 글 폭 "+bad[0] if bad and "－－" not in t else None)
    r=sdb.tr(s)
    if r: return fix(s,r),None
    if r is False: return None,None
    p,st=paras(s)
    if p is None: return None,'번역 없음'
    if st and '。' in s and not re.search(r'\n[ \u3000・]|^[\u3000・]',s): 
        r=helpk(p,s)
        for w in (38,40):
            if r[1]: r=helpk(p,s,w)
        return r
    if st:
        L=[fix(s,x).rstrip(' ') if x.strip() else x for x in p]; bad=[x for x in L if enc.W(x)>wid]
        return '\n'.join(L),('구조 글 폭 '+repr(bad[0]) if bad else None)
    t=''.join((' ' if i and not re.search(r'[.!?…」』:,]@?=?$',p[i-1]) else '')+x for i,x in enumerate(p)); t=fix(s,t)
    tail='\n'*(len(s)-len(s.rstrip('\n'))); n=len(s.rstrip('\n').split('\n'))
    M=max(n,mx)
    def f(u):
        for m,l in ((M if n>1 else 1,last),(M,last),(M,wid)):
            r=enc.flow(u,wid,m,l if m>=3 else wid)
            if r: return r
    r,u=tight.fit(t,f)
    if r: return '\n'.join(r)+tail,('한 줄→%d줄'%len(r) if n==1 and len(r)>1 else None)
    r=enc.flow(t,wid,M+1); return ('\n'.join(r) if r else t)+tail,'줄 수 '+str(M)
    return t+tail,'넘침'
