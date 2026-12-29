import json,glob,gzip,os,numpy as np
B=os.path.expanduser('~/.cache/blind-spots/'); D={}
for p in sorted(glob.glob(B+'read/*/read/*.json')):
    r=json.load(open(p)); s=r['set']
    m={c['name']:c for c in json.load(gzip.open(glob.glob(B+f'dl/prep-{s}/**/ratings_a.json.gz',recursive=True)[0]))['card_ratings'].values()}
    X=[];y=[];w=[];use=[]
    for c in r['cards']:
        k=m.get(c['card'])
        if not k: continue
        col=k['colors'] or []
        X.append([col==[a] for a in 'WUBRG']+[len(col)>1,k['rarity']=='uncommon',k['rarity'] in('rare','mythic'),'card_advantage' in (k['tags'] or [])])
        y.append((c['value'],c['gihwr'],c['gap'],c['se'])); use.append(c['app']+c['players'])
    D[s]=(np.array(X,float),np.array(y),np.array(use))
SETS=list(D)
arms={'GIHWR only':[], 'color':[0,1,2,3,4,5],'blue only':[1],'rarity':[6,7],'color+rarity':list(range(8)),'color+rarity+draw':list(range(9))}
def dm(a,w): return a-np.average(a,axis=0,weights=w)
def prep(s):
    X,y,u=D[s]; w=1/(y[:,3]**2+.4**2)
    return dm(X,w),dm(y[:,0],w),dm(y[:,1],w),w,u,y[:,3]
P={s:prep(s) for s in SETS}; base=None
for a,ix in arms.items():
    e=[];e2=[];sd=[];cf=[]
    for s in SETS:
        A=[];Y=[];W=[]
        for t in SETS:
            if t==s: continue
            X,v,g,w,u,se=P[t]; A.append(np.column_stack([g,X[:,ix]])); Y.append(v); W.append(w)
        A=np.vstack(A);Y=np.concatenate(Y);W=np.concatenate(W); b=np.linalg.solve(A.T@(A*W[:,None])+1e-6*np.eye(A.shape[1]),A.T@(W*Y)); cf.append(b)
        X,v,g,w,u,se=P[s]; q=np.column_stack([g,X[:,ix]])@b
        # error beyond noise; weighted by precision, then by how often taken
        for W2,L in((w,e),(u*w,e2)): r=v-q; r=r-np.average(r,weights=W2); L.append(np.average(r*r-se**2,weights=W2))
        adj=X[:,ix]@b[1:] if ix else 0*g; sd.append(np.sqrt(np.average((adj-np.average(adj,weights=u))**2,weights=u)))
    e=np.array(e);e2=np.array(e2)
    if base is None: base=(e,e2)
    d=[1-x/y for x,y in zip((e,e2),base)]
    print(f"{a:18s} true error cut {100*np.mean(d[0]):+.1f}% (se {100*np.std(d[0],ddof=1)/19**.5:.1f}) better in {(d[0]>0).sum()}/19 | by use {100*np.mean(d[1]):+.1f}% (se {100*np.std(d[1],ddof=1)/19**.5:.1f}) {(d[1]>0).sum()}/19 | rms error {np.sqrt(e2.mean()):.2f} adj sd {np.mean(sd):.2f}")
    if ix: print('    coefs',np.round(np.mean(cf,0),2))
