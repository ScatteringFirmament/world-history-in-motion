ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
import math,os,sys,urllib.request,time
from concurrent.futures import ThreadPoolExecutor
D=(ROOT+'ter/t/')
def get(j):
    z,x,y=j; p=f'{D}{z}_{x}_{y}.png'
    if os.path.exists(p): return 0
    for k in range(4):
        try: d=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',timeout=30).read(); open(p+'.p','wb').write(d); os.rename(p+'.p',p); return len(d)
        except Exception as e:
            if k==3: return -1
            time.sleep(.5+k)
X=lambda lo,z:min(2**z-1,max(0,int((lo+180)/360*2**z))); Y=lambda la,z:min(2**z-1,max(0,int((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*2**z)))
def box(z,w,s,e,n): return [(z,x,y) for x in range(X(w,z),X(e,z)+1) for y in range(Y(n,z),Y(s,z)+1)]
def run(J,n=48,lim=100):
    t=time.time(); J=[j for j in dict.fromkeys(J) if not os.path.exists(f'{D}{j[0]}_{j[1]}_{j[2]}.png')]; print('need',len(J)); b=0; bad=0
    with ThreadPoolExecutor(n) as p:
        for i in range(0,len(J),400):
            for r in p.map(get,J[i:i+400]): b+=max(r,0); bad+=r<0
            if time.time()-t>lim: print('stopped at',i+400); break
    print('MB',b>>20,'bad',bad,round(time.time()-t),'s')
if __name__=='__main__': run([(z,x,y) for z in range(0,6) for x in range(2**z) for y in range(2**z)])
