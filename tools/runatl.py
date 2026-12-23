import sys,importlib; sys.path.insert(0,'tools'); import atl,rgba
sys.path.insert(0,'work'); import mont
atl.SRC[0]=lambda i:rgba.load(f'work/tx/{i}.png')
for m in sys.argv[1].split(','): importlib.import_module(m).run()
for i,I in atl.OUT.items(): rgba.save(I,f'work/tk/{i}.png')
ids=list(atl.OUT) if len(sys.argv)<6 else mont.gfxsel.R(sys.argv[5])
mont.mont(ids,sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),d='work/tk')
