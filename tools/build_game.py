"""GAME.BIN 뒤처리: 스크립트에 박힌 「、。」 → 반각, 자막 줄바꿈 훅. build_text 다음에 돌린다"""
import sys,re; sys.path.insert(0,'tools'); import gd,hook_bc
P='build/files/FLOW_PRG/GAME.BIN'; o=gd.Disc().file('FLOW_PRG/GAME.BIN'); g=bytearray(open(P,'rb').read()); n=0
for a,b in ((b'\x15\x02\x81\x41\x00\x09',b'\x15\x02,\0\x00\x09'),(b'\x15\x02\x81\x42\x00\x09',b'\x15\x02.\0\x00\x09'),(b'\x15\x01\xa1\x00',b'\x15\x01.\0'),(b'\x15\x01\xa4\x00',b'\x15\x01,\0')):
    for m in re.finditer(re.escape(a),o):
        if m.start()%2: continue
        x=bytes(g[m.start():m.end()]); assert x in(a,b),hex(m.start()); g[m.start():m.end()]=b; n+=1
if g[0x8c31effa-0x8c2d0000:][:2]!=o[0x8c31effa-0x8c2d0000:][:2]: print('훅 이미 있음')
else: g=hook_bc.apply(g)
assert len(g)==len(o); open(P,'wb').write(g); print('부호',n)
