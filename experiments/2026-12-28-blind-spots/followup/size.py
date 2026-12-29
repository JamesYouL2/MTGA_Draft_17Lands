exec(open('loso.py').read().split("arms={")[0]); import itertools
def feats(s,kind):
    X,y,u=D[s]; g=y[:,1]-np.average(y[:,1],weights=1/(y[:,3]**2+.16)); c=[g]
    if 'q' in kind: c+=[g*g,np.maximum(g-3,0)]
    if 'c' in kind: c+=list(X[:,:6].T)
    if 'r' in kind: c+=list(X[:,6:8].T)
    if 'x' in kind: c+=[g*X[:,6],g*X[:,7]]
    return np.column_stack(c)
def fit(s,kind):
    A=[];Y=[];W=[]
    for t in SETS:
        if t==s: continue
        y=D[t][1]; w=1/(y[:,3]**2+.16); F=feats(t,kind); A.append(F-np.average(F,axis=0,weights=w)); Y.append(y[:,0]-np.average(y[:,0],weights=w)); W.append(w)
    A=np.vstack(A);Y=np.concatenate(Y);W=np.concatenate(W); return np.linalg.solve(A.T@(A*W[:,None])+1e-6*np.eye(A.shape[1]),A.T@(W*Y))
kinds=['','q','c','r','cr','crq','crx']; Q={k:{s:feats(s,k)@fit(s,k) for s in SETS} for k in kinds}
for k in kinds[1:]:
    d=[]
    for s in SETS:
        y=D[s][1]; w=1/(y[:,3]**2+.16)
        def E(q): r=y[:,0]-q; r=r-np.average(r,weights=w); return np.average(r*r-y[:,3]**2,weights=w)
        d.append(1-E(Q[k][s])/E(Q[''][s]))
    print(f"{k:4s} error cut {100*np.mean(d):+.1f}% better in {(np.array(d)>0).sum()}/19")
# rough size: picks 1-9 of three packs of random unpicked cards; pack 1 any color, packs 2-3 in the lane plus others counted 0
rng=np.random.default_rng(1); res={k:[] for k in kinds}
for s in SETS:
    X,y,u=D[s]; v=y[:,0]; n=len(v); com=np.flatnonzero((X[:,6]==0)&(X[:,7]==0)); unc=np.flatnonzero(X[:,6]==1); rare=np.flatnonzero(X[:,7]==1)
    m=json.load(gzip.open(glob.glob(B+f'dl/prep-{s}/**/ratings_a.json.gz',recursive=True)[0]))['card_ratings'].values(); m={c['name']:set(c['colors'] or []) for c in m}
    r=json.load(open(glob.glob(B+f'read/{s}/read/{s}.json')[0])); cols=[m[c['card']] for c in r['cards'] if c['card'] in m]
    inl={p:np.array([c<=set(p) for c in cols]) for p in itertools.combinations('WUBRG',2)}
    got={k:0. for k in kinds}; N=1500
    for i in range(N):
        lane=inl[list(inl)[rng.integers(10)]]
        for pk in range(3):
            for size in range(14,5,-1):
                k3=max(1,round(size*3/14)); ids=[rng.choice(com,min(len(com),size-k3-1),False),rng.choice(unc,min(len(unc),k3),False)]+([rng.choice(rare,1)] if len(rare) and rng.random()<size/14 else [])
                ids=np.concatenate(ids)
                if pk: ids=ids[lane[ids]]
                if len(ids)<1: continue
                for k in kinds: got[k]+=v[ids[np.argmax(Q[k][s][ids])]]
    for k in kinds: res[k].append(.77*got[k]/N)
for k in kinds[1:]:
    d=np.array(res[k])-np.array(res['']); print(f"{k:4s} rough gain a draft {d.mean():+.2f} (se {d.std(ddof=1)/19**.5:.2f}) up in {(d>0).sum()}/19")
