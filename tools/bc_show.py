import json,sys,re,unicodedata
d=json.load(open('trans/bc_units.json',encoding='utf-8')); a,b=int(sys.argv[1]),int(sys.argv[2]); p=None
for i in range(a,min(b,len(d['keys']))):
    f=re.sub(r'_?\d+\..*','',d['file'][i])
    if f!=p: print('#',f); p=f
    print(i,re.sub(r'\0+','|',unicodedata.normalize('NFKC',d['keys'][i])))
