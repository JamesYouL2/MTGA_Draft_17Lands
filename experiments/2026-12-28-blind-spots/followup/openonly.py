# value from opening hands alone, and what else predicts a card's worth: GIH WR, IWD, cost
import sys,os,json,gzip,numpy as np
W=os.path.expanduser('~/.cache/blind-spots/wt'); sys.path[:0]=[W+'/Tools/BlindSpots',W+'/Tools/Experiments']
import luck; from ratings import half; from groups import is_land
s=sys.argv[1]; R=os.path.expanduser('~/.cache/blind-spots/raw/')
cards={c['name']:c for c in json.load(gzip.open(R+s+'.ds.gz'))['card_ratings'].values()}
front={}
for n in cards: front.setdefault(n.split(' // ')[0],n); front.setdefault(n,n)
d=luck.read_games(R+s+'.g.gz',{f for f,n in front.items() if not is_land(cards[n])}); d['names']=[front[n] for n in d['names']]
ids,at=np.unique(d['draft'],return_inverse=True); H=np.array([half(i) for i in ids])[at]; ok=luck.usable(d)
def gih(h):
    m=H==h; seen=d['opening_hand'][m].astype(np.float32)+d['drawn'][m]; w=d['won'][m][:,None]; uns=d['deck'][m]-seen
    return 100*(seen*w).sum(0)/np.maximum(1,seen.sum(0)),100*(uns*w).sum(0)/np.maximum(1,uns.sum(0))
orig=np.hstack
rows=[]
for h in (1,2):
    g,gns=gih(3-h); ix={n:j for j,n in enumerate(d['names'])}
    names,v,C=luck.values(d,ok&(H==h))
    # opening hands only: zero out what is drawn later
    d2={**d,'drawn':np.zeros_like(d['drawn'])}; n2,o,Co=luck.values(d2,ok&(H==h)); o=dict(zip(n2,o)); so=dict(zip(n2,np.sqrt(np.diag(Co))))
    for j,n in enumerate(names):
        c=cards[n]; k=ix[n]; col=c['colors'] or []
        rows.append((n,v[j],np.sqrt(C[j,j]),o[n],so[n],g[k],g[k]-gns[k],c['cmc'],'card_advantage' in (c['tags'] or []),col==['U'],c['rarity'] in('rare','mythic')))
A=[np.array([r[i] for r in rows],float) for i in range(1,11)]
v,se,o,so,g,iwd,cmc,ca,blue,rare=A
def wls(y,s,cols,names):
    X=np.column_stack([np.ones(len(y))]+cols); t=0.3; w=1/(s**2+(t if s is se else .15)**2); I=np.linalg.inv(X.T@(X*w[:,None])); b=I@(X.T@(w*y)); r=y-X@b; V=I@(X.T*(w*r)**2@X)@I
    R=1-(w*r*r).sum()/(w*(y-np.average(y,weights=w))**2).sum()
    print('  ',' '.join(f'{n} {b[i+1]:+.3f}({V[i+1,i+1]**.5:.3f})' for i,n in enumerate(names)),'R2 %.2f'%R)
dc=[(np.clip(cmc,1,6)==k).astype(float) for k in(1,3,4,5,6)]
print(s,len(rows)//2,'cards; noise share of value',round(float((se**2).mean()/v.var()),2))
wls(v,se,[g],['GIHWR']); wls(v,se,[g,ca,blue,rare],['GIHWR','draw','blue','rare']); wls(v,se,[g,iwd],['GIHWR','IWD']); wls(v,se,[g,iwd,ca,blue,rare],['GIHWR','IWD','draw','blue','rare'])
print('  opening hands only, costs held equal'); wls(o,so,[g,ca,blue,rare]+dc,['GIHWR','draw','blue','rare']+['c%d'%k for k in(1,3,4,5,6)])
