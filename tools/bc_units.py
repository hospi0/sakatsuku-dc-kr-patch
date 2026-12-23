"""중계 글 → 번역 단위. work/bcast.pkl → trans/bc_units.json {keys:[원문 대표], map:{클립 위치: 단위 번호}}
해설자 셋(kk·mm·mt)은 같은 대본을 말끝만 바꿔 읽으므로 거의 같은 문장은 한 번역을 같이 쓴다."""
import pickle,re,collections,unicodedata,json,difflib
B=pickle.load(open('work/bcast.pkl','rb'))
def norm(t):
    t=unicodedata.normalize('NFKC',t).replace('…','...'); t=re.sub('ねえ|ねぇ|ねー','ね',t); t=re.sub('わし|わたし|私|僕|ぼく','私',t)
    return re.sub(r'\s+','',t)
AUTO=re.compile(r'^(yh_stadi_\d|yh_tm_|yh_num_|yh_gm_setu_|yh_gm_pre_|yh_time_min_|yh_uniform_)')
soft=lambda t:re.sub(r'[、。,.!?！？ー~]|うーん|ええ|いやあ|いや|まあ|はい|やっぱり?|そうですね|です|ます|よね|よ|ね|でしょう|じゃない|か','',t)
U=[];IX={};M={};BY=collections.defaultdict(list);auto={}
for o,n,z,h,t in B:
    d,f=n.split('\\'); s=t.decode('cp932')
    if d=='name' or AUTO.match(f): auto[o]=(f,s); continue
    k=norm(s)
    if k not in IX:
        fam=re.sub(r'^(kk|mm|mt)_','',re.sub(r'_?\d+\..*','',f)).split('_')[0]; hit=None
        if f[:2]!='yh':
            a=soft(k); bs=0
            for b,j in BY[fam]:
                if abs(len(a)-len(b))>max(2,.25*max(len(a),len(b))): continue
                if a==b: r=1
                else:
                    q=difflib.SequenceMatcher(None,a,b,autojunk=False)
                    if q.real_quick_ratio()<.82 or q.quick_ratio()<.82: continue
                    r=q.ratio()
                # 숫자·부정이 다르면 다른 말
                if re.findall(r'\d+|[一二三四五六七八九十]',norm(s))!=re.findall(r'\d+|[一二三四五六七八九十]',norm(U[j])): continue
                if ('ない' in k or 'ませ' in k)!=('ない' in norm(U[j]) or 'ませ' in norm(U[j])): continue
                if r>bs: bs,hit=r,j
            if bs<.82: hit=None
        if hit is None: hit=len(U); U.append(s); BY[fam].append((soft(k),hit)) if f[:2]!='yh' else None
        IX[k]=hit
    M[o]=IX[k]
if __name__=='__main__':
    fam=collections.OrderedDict()
    N={x[0]:x[1] for x in B}; first={}
    for o,i in M.items(): first.setdefault(i,N[o].split('\\')[1])
    json.dump({'keys':U,'file':[first[i] for i in range(len(U))],'map':{str(o):i for o,i in M.items()}},open('trans/bc_units.json','w',encoding='utf-8'),ensure_ascii=False)
    print('단위',len(U),sum(map(len,U)),'자동',len(auto),len({s for f,s in auto.values()}))
    # 합쳐진 예
    G=collections.defaultdict(set)
    for k,i in IX.items(): G[i].add(k)
    import random; random.seed(1); L=[v for v in G.values() if len(v)>1]; print('합침',len(L))
    for v in random.sample(L,25): print(' / '.join(sorted(v)))
