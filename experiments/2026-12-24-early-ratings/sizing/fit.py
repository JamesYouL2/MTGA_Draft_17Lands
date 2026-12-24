import pickle,numpy as np,pandas as pd
PAIRS="WU WB WR WG UB UR UG BR BG RG".split(); DAYS=[1,2,3,7,14]
D={}
for s in ("HOB","SOS","DSK","FIN"):
    names,K,P=pickle.load(open(s+".pkl","rb"))
    g={}
    for (d,c),v in K.items(): g[d]=g.get(d,0)+v[2]
    st=pd.Timestamp(min(d for d in g if g[d]>=1000)); ix=lambda d:(pd.Timestamp(d)-st).days+1
    def cum(f,c=None):
        a=np.zeros(len(names));b=a.copy()
        for (d,cc),v in K.items():
            if f(ix(d)) and (c is None or cc==c): a+=v[0];b+=v[1]
        return a,b
    LS,LW=cum(lambda i:i>14); lp={p:cum(lambda i:i>14,p) for p in PAIRS}
    for N in DAYS:
        S,W=cum(lambda i:i<=N); sp={p:cum(lambda i:i<=N,p) for p in PAIRS}
        ata=np.full(len(names),np.nan); 
        for j,n in enumerate(names):
            t=[v[n] for d,v in P.items() if ix(d)<=N and n in v]
            if t: ata[j]=sum(x[1] for x in t)/sum(x[0] for x in t)
        D[s,N]=dict(names=names,S=S,W=W,sp=sp,LS=LS,LW=LW,lp=lp,ata=ata)
sets=("HOB","SOS","DSK","FIN")
def dev(s,N):
    d=D[s,N]; r=d["S"]>=500; out=[]
    o=100*d["W"]/np.maximum(d["S"],1); lo=100*d["LW"]/np.maximum(d["LS"],1)
    for p in PAIRS:
        a,b=d["sp"][p]; la,lb=d["lp"][p]
        q=r&(a>=500)&(la>=1000)&(d["LS"]>=2000)
        x=100*b[q]/a[q]-o[q]; y=100*lb[q]/la[q]-lo[q]
        lev=np.average(x,weights=a[q]) if q.sum()>2 else 0
        out+=list(zip(a[q],x,y,np.full(q.sum(),lev),100*b[q]/a[q]))
    return np.array(out) if out else np.zeros((0,5))
V={k:dev(*k) for k in D}
KS=[0,250,500,1000,1500,2000,3000,4000,6000]
print("RMSE to later pair deviation by K (n/(n+K)); K=0 is today's weight 1, last col weight 0")
for N in DAYS:
    v=np.vstack([V[s,N] for s in sets if len(V[s,N])])
    print(N,len(v)," ".join(f"{np.sqrt(np.mean((v[:,0]/(v[:,0]+k)*v[:,1]-v[:,2])**2)):.3f}" for k in KS),f"{np.sqrt(np.mean(v[:,2]**2)):.3f}")
def mse(k,v): return np.mean((v[:,0]/(v[:,0]+k)*v[:,1]-v[:,2])**2)
grid=np.arange(0,8001,50)
early=[1,2,3,7]
def best(ss,fn=mse): return grid[np.argmin([np.mean([fn(k,V[s,N]) for s in ss for N in early if len(V[s,N])>20]) for k in grid])]
print("K all sets",best(sets),{s:best([s]) for s in sets},"by day",{N:grid[np.argmin([np.mean([mse(k,V[s,N]) for s in sets if len(V[s,N])>20]) for k in grid])] for N in DAYS})
def m2(k,v): w=v[:,0]/(v[:,0]+k); return np.mean((v[:,3]+w*(v[:,1]-v[:,3])-v[:,2])**2)
print("toward pair level: K",best(sets,m2),"RMSE by day",{N:round(float(np.sqrt(np.mean([m2(best(sets,m2),V[s,N]) for s in sets if len(V[s,N])>20]))),3) for N in DAYS},"vs overall",{N:round(float(np.sqrt(np.mean([mse(best(sets),V[s,N]) for s in sets if len(V[s,N])>20]))),3) for N in DAYS})
print("\nunrated cards: later z (SD of set), n, corr with early ATA; and all-card slope z~ATA")
X=[]
for N in DAYS:
    for s in sets:
        d=D[s,N]; ok=d["LS"]>=500; lo=100*d["LW"]/np.maximum(d["LS"],1); m,sd=lo[ok&(d["LS"]>=2000)].mean(),lo[ok&(d["LS"]>=2000)].std()
        z=(lo-m)/sd; a=d["ata"]; h=ok&~np.isnan(a); u=h&(d["S"]<500)
        b=np.polyfit(a[h],z[h],1); 
        X+= [(N,s,a[j],z[j],d["S"][j]) for j in np.where(u)[0]]
        print(N,s,"unrated",u.sum(),"never enough later",int(((d["S"]<500)&~ok).sum()),f"mean z {z[u].mean() if u.sum() else 0:+.2f} max {z[u].max() if u.sum() else 0:+.1f} slope {b[0]:.3f} at ATA0 {-b[1]/b[0]:.2f} r {np.corrcoef(a[h],z[h])[0,1]:.2f}")
x=pd.DataFrame(X,columns="N s a z S".split())
for N in (1,2):
    q=x[x.N==N]; b=np.polyfit(q.a,q.z,1); print(N,len(q),"unrated fit z =",b.round(3),"RMSE mean0",round(float(np.sqrt((q.z**2).mean())),2),"own mean",round(float(q.z.std()),2),"ATA fit",round(float(np.sqrt(((q.z-np.polyval(b,q.a))**2).mean())),2))
