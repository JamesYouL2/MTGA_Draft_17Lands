"""No judge: does a shrunk pair rate predict the same card's pair rate in OTHER games better?
Even days predict odd days and the reverse, whole format; truth noise is removed from the errors."""
import pickle, datetime as dt, numpy as np
P="WU WB WR WG UB UR UG BR BG RG".split(); KS=[0,250,500,1000,2000,4000]
rows={}
for s in ("HOB","SOS","DSK","FIN"):
    names,K,_=pickle.load(open(s+".pkl","rb"))
    def cum(par,c=None):
        a=np.zeros(len(names)); b=a.copy()
        for (d,cc),v in K.items():
            if dt.date.fromisoformat(d).toordinal()%2==par and (c is None or c==cc): a+=v[0]; b+=v[1]
        return a,b
    out=[]
    for par in (0,1):
        N,W=cum(par); M,V=cum(1-par)
        for p in P:
            n,w=cum(par,p); m,v=cum(1-par,p); q=(n>=500)&(m>=500)&(N>=2000)&(M>=2000)
            if not q.any(): continue
            x=100*w[q]/n[q]-100*W[q]/N[q]; y=100*v[q]/m[q]-100*V[q]/M[q]; noise=2475/m[q]
            out.append(np.c_[n[q],x,y,noise])
    rows[s]=np.vstack(out)
def e(k,v): return np.average((v[:,0]/(v[:,0]+k)*v[:,1]-v[:,2])**2-v[:,3])
grid=np.arange(0,4001,50)
for name,f in (("all",lambda n:n>0),("n 500-2000",lambda n:n<2000),("2000-8000",lambda n:(n>=2000)&(n<8000)),("8000+",lambda n:n>=8000)):
    vs=[rows[s][f(rows[s][:,0])] for s in rows]; vs=[v for v in vs if len(v)>20]
    print(f"{name:11} cards {sum(map(len,vs)):5}  true-error RMSE by K:"," ".join(f"{k}:{max(0,np.mean([e(k,v) for v in vs]))**.5:.3f}" for k in KS)," best K",grid[np.argmin([np.mean([e(k,v) for v in vs]) for k in grid])], "| overall rate only %.3f"%np.mean([np.mean(v[:,2]**2-v[:,3]) for v in vs])**.5)
print({s:int(grid[np.argmin([e(k,rows[s]) for k in grid])]) for s in rows})
