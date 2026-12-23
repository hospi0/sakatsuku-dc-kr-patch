"""번역 묶음 검사: python tools/chk.py P01 [P02…]"""
import sys,json,re
P=json.load(open('trans/p.json',encoding='utf-8'))
JP=re.compile('[぀-ヺー-ヿ㐀-鿿]'); TK=re.compile(r'@[A-Za-z]+/|=[A-Za-z]/|\{[^}]*\}|#[A-Za-z_0-9]+#|\$\d|%[-+0-9.]*[A-Za-z]|<\w+>|@')
def load(k):
    d={}
    for i,l in enumerate(open(f'trans/ko/{k}.txt',encoding='utf-8')):
        l=l.rstrip('\n')
        if not l: continue
        m=re.match(r'(\d+) (.*)$',l)
        if not m: print(k,'형식?',i+1,l); continue
        n=int(m[1]); assert n not in d,(k,'겹침',n); d[n]=m[2]
    return d
def main(ks):
    bad=0
    for k in ks:
        d=load(k); o=P[k]
        miss=[i+1 for i,u in enumerate(o) if not u.startswith('## ') and i+1 not in d]
        print(k,len(d),'/',sum(not u.startswith('## ') for u in o),'빠짐',miss[:40])
        for n,t in d.items():
            u=o[n-1]
            if u.startswith('## '): print('  머리에 번역',n)
            if sorted(TK.findall(u))!=sorted(TK.findall(t)): print('  토큰',n,u,'→',t); bad+=1
            if JP.search(t): print('  일본어',n,t); bad+=1
            if len(t)>len(u)*1.9+6 or len(t)<len(u)*.35-2: print('  길이',n,u,'→',t)
    return bad
if __name__=='__main__': main(sys.argv[1:])
