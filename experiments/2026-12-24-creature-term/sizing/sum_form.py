"""Shape and size of a creature term beside the deck score, on the judges' training decks.
Demeaned within set x player group x play share; choice of cap by leave-one-set-out."""
import glob,numpy as np
S=[]
for f in sorted(glob.glob('feat-*/**/*.npz',recursive=True)):
    z=np.load(f,allow_pickle=True); n=list(z['comp_names']); c=z['comp'].astype(float)
    ce=z['cells'].astype(float); w=ce[:,1]+ce[:,3]; ok=w>0
    sk=np.array([float(q) if q else 1.98 for q in z['skill']]); g=np.unique(np.char.add(np.char.add(np.floor(sk*50).astype(int).astype(str),'|'+z['rank'].astype(str)),np.char.add('|',z['experience'].astype(str))),return_inverse=True)[1]
    y=(ce[:,0]+ce[:,2])/np.maximum(w,1)
    S.append(dict(s=str(z['set']),y=y[ok],w=w[ok],g=g[ok],sc=z['score'].astype(float)[ok],cr=c[ok,n.index('creatures')],re=c[ok,n.index('removal')],pl=(ce[:,1]/np.maximum(w,1))[ok]))
def dm(d,x): 
    W=np.bincount(d['g'],d['w']); return x-(np.bincount(d['g'],d['w']*x)/np.where(W>0,W,1))[d['g']]
def stats(d,cols):
    X=np.column_stack([dm(d,c) for c in cols]); y=dm(d,d['y']); Xw=X*d['w'][:,None]
    return Xw.T@X,Xw.T@y,(d['w']*y*y).sum(),X,y

def run(name,f):
    A=[stats(d,[d['sc'],d['pl']]+f(d))[:3] for d in S]
    XX=sum(a[0] for a in A);Xy=sum(a[1] for a in A); b=np.linalg.solve(XX,Xy); W=sum(d['w'].sum() for d in S)
    out=0;R=[]
    for a in A:
        bb=np.linalg.solve(XX-a[0],Xy-a[1]); out+=a[2]-2*bb@a[1]+bb@a[0]@bb; R.append(np.linalg.solve(a[0],a[1])[2:]*100)
    R=np.array(R); print('%-28s held-out %.2f  score %.3f  terms (deck score points) %s  >0 in %s'%(name,1e6*out/W,100*b[0],np.round(b[2:]/b[0],3),(R>0).sum(0)))
C=lambda d:d['cr']; M=lambda d:d['re']
run('creatures',lambda d:[C(d)]); run('removal',lambda d:[M(d)]); run('both, own weights',lambda d:[C(d),M(d)]); run('sum',lambda d:[C(d)+M(d)])
for k in (18,20,22,24): run('sum capped %d'%k,lambda d:[np.minimum(C(d)+M(d),k)])
m=np.concatenate([d['cr']+d['re'] for d in S]); print('sum: mean',m.mean().round(1),'pct',np.percentile(m,[1,5,25,50,75,95,99]))
E=1
for lo,hi in ((0,13),(14,15),(16,17),(18,19),(22,23),(24,25),(26,40)): pass
edges=[13.5,15.5,17.5,19.5,21.5,23.5,25.5]
def bins(d):
    b=np.digitize(d['cr']+d['re'],edges); return [(b==k).astype(float) for k in range(8) if k!=4]
A=[stats(d,[d['sc'],d['pl']]+bins(d))[:3] for d in S]; b=np.linalg.solve(sum(a[0] for a in A),sum(a[1] for a in A))
print('win points vs a sum of 20-21:',dict(zip(['<=13','14-15','16-17','18-19','22-23','24-25','26+'],(100*b[2:]).round(2))))
