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
caps=[None,12,13,14,15,16,17,18]
for rem in (False,True):
    print('removal in the fit' if rem else 'no removal'); 
    for cap in ['none']+caps:
        A=[]
        for d in S:
            cols=[d['sc'],d['pl']]
            if cap!='none': cols.append(d['cr'] if cap is None else np.minimum(d['cr'],cap))
            if rem: cols.append(d['re'])
            A.append(stats(d,cols)[:3])
        XX=sum(a[0] for a in A);Xy=sum(a[1] for a in A)
        b=np.linalg.solve(XX,Xy); W=sum(d['w'].sum() for d in S)
        out=0;rat=[]
        for a in A:
            bb=np.linalg.solve(XX-a[0],Xy-a[1]); out+=a[2]-2*bb@a[1]+bb@a[0]@bb
            if cap!='none':
                k=np.linalg.solve(a[0],a[1]); rat.append(k[2]*100)
        print(cap,'held-out SSE per game x1e6 %.2f'%(1e6*out/W), 'score %.4f'%(100*b[0]), ('creature %.3f pts, = %.3f score points; sets min %.2f max %.2f, >0 in %d'%(100*b[2],b[2]/b[0],min(rat),max(rat),sum(r>0 for r in rat))) if cap!='none' else '')
