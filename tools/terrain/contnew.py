import sys; sys.path.insert(0,__import__('os').environ.get('WHM_WORK','work')+'/ter')
from cont import *
if __name__=='__main__':
    K=open(__import__('os').environ.get('WHM_WORK','work')+'/ter/new.txt').read().split() if len(sys.argv)<2 else sys.argv[1:]
    with Pool(4) as p: R=p.map(run,K,chunksize=1)
    print(len(R),sum(r[3] for r in R)>>10,'MB?')
