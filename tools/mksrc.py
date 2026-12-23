"""ext.pkl → 번역 원문. trans/unit.json(문장 목록), work/src/L??.txt"""
import sys,pickle,re,collections,json,os,glob; sys.path.insert(0,'tools'); import units
R=pickle.load(open('work/ext.pkl','rb')); H=re.compile('[ぁ-ん]')
DB=re.compile(r'%-?\d*[dxf]|\[|\]|:|=|\*\*')
PRI=['1ST','TITLE','OPTION','S_SELECT','CLUBEDIT','HOMETOWN','TOWN','N_ENTRY','LOCAL','ESTABLIS','SPONSOR.','INVEST','SUPPORT','OFFICE','HELP','TRAINING','YOUTH','ABROAD','GAME.','G_','DRAFT','NEWCON','RECON','FIRE','SCDRF','EVENT','DR','DATAROOM','SCHE','NEWS_OP','NEWS_ED','NEWS.','MEETING']
def key(f):
    n=f.split('/')[-1]; return next((i for i,p in enumerate(PRI) if n.startswith(p)),12.5),f
def okl(s):
    if len(s)<9 or not H.search(s): return False
    if DB.search(re.sub(r'@[A-Z]/|\{.*?\}','',s)) and '。' not in s: return False
    b=[c for c in s if '一'<=c<='龥']; return len(H.findall(s))>=max(1,len(s)//12) and not re.search(r'[\x01-\x08\x0b\x0c]',s)
def longs():
    o=[]; seen=set()
    for f in sorted(R,key=key):
        b,G,M=R[f]; L=sorted([(a,x.decode('cp932')) for a,(x,p) in G.items()]+([(a,s) for a,s in M] if 'TRAINING' in f else []))
        for a,s in L:
            if s not in seen and okl(s): seen.add(s); o.append((f,a,s))
    return o
if __name__=='__main__':
    L=longs(); U={}; 
    for f,a,s in L:
        for u in units.prep(s):
            if units.JP.search(u): U.setdefault(u,(f,s))
    K=list(U); print('문자열',len(L),'문장',len(K),sum(map(len,K)))
    if os.path.exists('trans/unit.json'): print('이미 있음 — 덮지 않음'); sys.exit()
    json.dump(K,open('trans/unit.json','w',encoding='utf-8'),ensure_ascii=False,indent=0); os.makedirs('work/src',exist_ok=True)
    n=0;z=0;o=[];fl=None;ls=None
    def out():
        global n,o,z
        open(f'work/src/L{n:02d}.txt','w',encoding='utf-8').write('\n'.join(o)); n+=1;o=[];z=0
    for i,u in enumerate(K):
        f,s=U[u]
        if f!=fl: o.append('## '+f.split('/')[-1]); fl=f
        o.append(f'{i} {u}'); z+=len(u)
        if z>17000: out()
    out(); print('묶음',n); c=collections.Counter(U[u][0].split('/')[-1] for u in K); print(c.most_common(40))
