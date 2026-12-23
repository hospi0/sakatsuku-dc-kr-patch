"""빌드 결과에서 원문과 같은 채 남은 일본어 문자열"""
import sys,re,os,collections,glob; sys.path.insert(0,'tools'); import gd
D=gd.Disc(); C=collections.OrderedDict()
R=re.compile(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[ -~\n]|[\xa1-\xdf])+(?=\0)')
for n in D.F:
    if not re.match(r'(FLOW_PRG|ATFIRST)/.*\.BIN$|1ST_READ',n): continue
    d=D.file(n); p='build/files/'+n; b=open(p,'rb').read() if os.path.exists(p) else d
    for m in R.finditer(b):
        s=m.group()
        if d[m.start():m.end()]!=s: continue
        try: t=s.decode('cp932')
        except: continue
        if re.search('[ぁ-んァ-ヶ一-龥]',t) and (len(re.findall('[ぁ-んァ-ヶ]',t))>=1) and not re.search('[｡-ﾟ]',t): C.setdefault(t,[]).append((n.split('/')[-1][:-4],m.start()))
print(len(C)); open('work/remain.txt','w',encoding='utf-8').write('\n'.join(f'{t!r}\t{len(v)}\t{v[0][0]}:{v[0][1]}' for t,v in C.items()))
