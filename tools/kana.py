# -*- coding: utf-8 -*-
"""가나 → 한글. 외래어(가타카나)는 ル→ㄹ받침, 일본 성(히라가나)은 장음 생략."""
import unicodedata,re
V={'a':0,'i':20,'u':18,'e':5,'o':8,'U':13,'ya':2,'yu':17,'yo':12,'ye':7,'wa':9,'wi':16,'we':15,'wo':14}
I='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
R={}
def row(ks,c,vs):
    for k,v in zip(ks,vs): R[k]=(c,v)
A=['a','i','U','e','o']; B=['a','i','u','e','o']
row('アイウエオ','ㅇ',A);row('カキクケコ','ㅋ',B);row('ガギグゲゴ','ㄱ',B);row('サシスセソ','ㅅ',B);row('ザジズゼゾ','ㅈ',B)
row('タチツテト','ㅌ',B);R['チ']=('ㅊ','i');R['ツ']=('ㅊ','u');row('ダヂヅデド','ㄷ',B);R['ヂ']=('ㅈ','i');R['ヅ']=('ㅈ','u')
row('ナニヌネノ','ㄴ',A);row('ハヒフヘホ','ㅎ',A);row('バビブベボ','ㅂ',B);row('パピプペポ','ㅍ',B);row('マミムメモ','ㅁ',A);row('ラリルレロ','ㄹ',A)
R.update({'ヤ':('ㅇ','ya'),'ユ':('ㅇ','yu'),'ヨ':('ㅇ','yo'),'ワ':('ㅇ','wa'),'ヲ':('ㅇ','o'),'ヴ':('ㅂ','u')})
SM={'ャ':'ya','ュ':'yu','ョ':'yo','ァ':'a','ィ':'i','ェ':'e','ォ':'o','ゥ':'U'}
R['ㇽ']=('ㄹ','u'); R['ㇳ']=('ㅌ','u'); R['ㇱ']=('ㄷ','u')   # 받침이 아닌 r · 끝소리 t/d
def syl(c,v,f=0): return chr(0xAC00+(I.index(c)*21+V[v])*28+f)
SP={'ﾆｯｸﾈｰﾑ':'별명','ﾛﾍﾞﾙﾄ':'로베르토','ﾛﾅｳﾄﾞ':'호나우두','ﾛﾅﾙﾄﾞ':'호나우두','ﾛﾏｰﾘｵ':'호마리우','なぜかｺﾞｰﾙ':'왠지 골','ｴｰｽｷﾗｰ':'에이스킬러','ｽﾌﾟﾘﾝﾀｰ':'스프린터','ｱｼｽﾄﾏｼﾝ':'도움 기계','ｱﾆﾏﾙ':'애니멀','ﾌｪｱﾘｰ':'페어리','ﾏｽﾀｰ':'마스터','ﾌｧﾝﾄﾑ':'팬텀','ﾏｴｽﾄﾛ':'마에스트로','ﾛｲﾔﾙ':'로열','パス':'패스','ﾃﾞｭｰｸ':'듀크','ｼﾞｮﾝｿﾝ':'존슨','ﾎﾞｽ':'보스'}
def conv(s):
    if s in SP: return SP[s]
    if s.startswith('ｷﾑ '): return '김 '+conv(s[3:])
    s=unicodedata.normalize('NFKC',s); jp=any('ぁ'<=c<='ん' for c in s)
    if jp and re.search('(?:[のつくぬふむるすほもよろ]|せと)う[えちら]',s): return ''.join(conv(x) for x in re.split('(?:(?<=[のつくぬふむるすほもよろ])|(?<=せと))(?=う[えちら])',s))   # 이노우에·마츠우라(上·内·浦)
    s=''.join(chr(ord(c)+0x60) if 'ぁ'<=c<='ゖ' else c for c in s)
    U=[]; i=0
    while i<len(s):
        c=s[i]
        if c in R:
            a,v=R[c]; n=s[i+1:i+2]
            if n in SM and n:
                w=SM[n]; i+=1
                if c in 'フヴ' and w!='ya': a='ㅎ' if c=='フ' and jp else 'ㅍ' if c=='フ' else 'ㅂ'; v={'yu':'yu'}.get(w,w)
                elif c=='ウ': v={'i':'wi','e':'we','o':'wo','a':'wa'}.get(w,v)
                elif c=='ユ' or c=='イ' and w=='e': v='ye'
                elif c in 'ジチヂ' : v={'ya':'a','yu':'U','yo':'o','e':'e'}.get(w,w)
                elif c=='シ' and w=='e': v='ye'
                elif c in 'テデ' and w in('i','yu'): v=w
                elif c in 'トド' and w=='U': v='U'
                elif c in 'クグ' and w in('a','i','e','o'): v={'a':'wa','i':'wi','e':'we','o':'wo'}[w]
                else: v=w
            elif not jp and c=='フ': a='ㅍ';v='u'
            elif c=='ル' and not jp and U and U[-1][2]==0 and U[-1][0] and s[i+1:i+2] not in('ー','ッ','ン'):
                # 받침 ㄹ
                U[-1][2]=8; i+=1; continue
            elif jp and c in 'クグブプ': v='U'
            elif not jp and c in 'トド' and (n and n in 'ラリルレロ' or not n and i and s[i-1] in 'ーン'): v='u'
            elif c=='ム' and not jp and U and U[-1][2]==0 and U[-1][0] and (i+1==len(s) or n not in 'ルアイウエオーンッァィェォャュョ'): U[-1][2]=16; i+=1; continue
            U.append([a,v,0])
            if jp:
                n=s[i+1:i+2]
                if n=='ウ' and v in('o','yo','U','yu','u') : i+=1
                elif n=='オ' and v=='o' and s[i:i+2] in('オオ','トオ','コオ','ソオ','ホオ','ノオ'): i+=1
        elif c=='ン' and U and U[-1][0] and U[-1][2]==0: U[-1][2]=4
        elif c=='ン': U.append(['ㅇ','u',4])
        elif c=='ッ' and not jp:
            n=s[i+1:i+2]; e=s[i+2:i+3]
            if n and n in 'クグトドプブ' and (not e or e not in 'ァィェォゥャュョ') and U and U[-1][0] and not U[-1][2] and (not e or e not in 'ー'):
                U[-1][2]={'ク':1,'グ':1,'ト':19,'ド':19,'プ':17,'ブ':17}[n]; i+=1
        elif c=='ッ' and U and U[-1][0] and U[-1][2]==0: U[-1][2]=19
        elif c in 'ーッ': pass
        elif c=='・': U.append([None,'·',0])
        else: U.append([None,c,0])
        i+=1
    return ''.join(syl(a,v,f) if a else v for a,v,f in U)
if __name__=='__main__':
    import sys; sys.path[:0]=['work']; import split
    o=[];rest=[]
    for s in split.G['name']:
        t=unicodedata.normalize('NFKC',s)
        if re.fullmatch('[ァ-ヶぁ-んー・ 　.]+',t): o.append(s+'='+conv(s))
        else: rest.append(s)
    print(len(o),len(rest)); print(' '.join(o[::3])[:9000]); print('----'); print('|'.join(rest))
