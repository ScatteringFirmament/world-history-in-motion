ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
import sys; sys.path.insert(0,(ROOT+'ter'))
from cont import *
if __name__=='__main__':
    K=open((ROOT+'ter/new.txt')).read().split() if len(sys.argv)<2 else sys.argv[1:]
    with Pool(4) as p: R=p.map(run,K,chunksize=1)
    print(len(R),sum(r[3] for r in R)>>10,'MB?')
