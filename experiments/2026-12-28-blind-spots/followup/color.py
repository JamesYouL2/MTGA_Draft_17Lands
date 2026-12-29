# gaps by color and by tag within color, from the saved per-card gaps of all 19 sets
import json,glob,gzip,os,collections,numpy as np
B=os.path.expanduser('~/.cache/blind-spots/'); W=collections.defaultdict(dict)
for p in glob.glob(B+'read/*/read/*.json'):
    r=json.load(open(p)); s=r['set']
    m={c['name']:c for c in json.load(gzip.open(glob.glob(B+f'dl/prep-{s}/**/ratings_a.json.gz',recursive=True)[0]))['card_ratings'].values()}
    G=collections.defaultdict(list)
    for c in r['cards']:
        k=m.get(c['card'])
        if not k: continue
        col=k['colors'] or []; key=col[0] if len(col)==1 else ('gold' if col else 'none')
        ca='card_advantage' in (k['tags'] or []); w=1/(c['se']**2+.4**2)
        for g in (key,key+(' draw' if ca else ' other'),k['rarity'],k['rarity'][:4]+' '+key): G[g].append((c['gap'],w,c['app'],c['players']))
    for g,x in G.items():
        x=np.array(x); W[g][s]=(np.average(x[:,0],weights=x[:,1]),x[:,2].sum(),x[:,3].sum(),len(x))
for g in sorted(W):
    v=np.array([a[0] for a in W[g].values()]); 
    if len(v)>=10: print(f"{g:16s} sets {len(v):2d} gap {v.mean():+.3f} ({v.std(ddof=1)/len(v)**.5:.3f}) app {np.mean([a[1] for a in W[g].values()]):.2f} players {np.mean([a[2] for a in W[g].values()]):.2f}")
