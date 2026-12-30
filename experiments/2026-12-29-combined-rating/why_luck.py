"""Why luck says less for color and rarity than it did in ../2026-12-29-lean-and-rarity (RESULTS.md). Written after the run.

    python why_luck.py SET OUT.json --new DIR --old DIR     (each DIR holds a run's prep-SET and graded-SET-* artifacts)

Grades both runs' drafts with both luck fits: luck.npz, a card's worth where people play it, and luck_two.npz, its worth apart
from its fit to the deck's pair. "home" is a card's mean fit over the decks people played it in.
"""
import argparse, glob, gzip, json, os, sys  # noqa: E401
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '2026-12-29-one-rating'))
import one_read as o
lean,pr,pf=o.lean_read,o.pair_read,o.pair_fit
ap=argparse.ArgumentParser(); ap.add_argument('set'); ap.add_argument('out'); ap.add_argument('--new',required=True); ap.add_argument('--old',required=True)
a=ap.parse_args(); s,OUT,NEW,OLD=a.set,a.out,a.new,a.old
prep=f'{NEW}/prep-{s}/{s}'; oldp=f'{OLD}/prep-{s}/{s}'
rd=lambda p:{h:list(json.load(gzip.open(f'{p}/ratings_{x}.json.gz','rt'))['card_ratings'].values()) for h,x in ((1,'a'),(2,'b'))}
R=rd(prep); Ro=rd(oldp)
same=all({c['name']:pf.stat(c,'All Decks')[0] for c in R[h]}=={c['name']:pf.stat(c,'All Decks')[0] for c in Ro[h]} for h in (1,2))
def units(d):
    u=[]
    for p in sorted(glob.glob(f'{d}/graded-{s}-*/*.json.gz')): u+=list(json.load(gzip.open(p,'rt'))['units'].items())
    return u
z0,z2=np.load(oldp+'/luck.npz'),np.load(prep+'/luck_two.npz')
jobs={'old':(units(OLD),(('correct','shipped'),)),'new':(units(NEW),(('fit','shipped'),('fit-kinds','fit'),('fit-kinds','shipped'),('fit-kinds-gaps','fit-kinds')))}
out={'same':same}
for h in (1,2):
    pick={c['name']:c for c in R[h] if 'Land' not in c['types']}; other={c['name']:c for c in R[3-h]}
    ov={n:pf.stat(c,'All Decks')[0] or float((c['deck_colors'].get('All Decks') or {}).get('gihwr_estimate') or 0) for n,c in pick.items()}
    mean=np.mean([r for r in ov.values() if r]); spells=[n for n,r in ov.items() if r]; row={n:i for i,n in enumerate(spells)}
    X=np.array([[1,ov[n]-mean]+lean.kinds(pick[n]) for n in spells],float)
    K=X[:,2:]
    colors=np.array([[c in (pick[n].get('colors') or []) for c in 'WUBRG'] for n in spells])
    fits=[pf.table(f(R[h]),spells) for f in o.one_fit.FITS]
    n_=np.array([[pf.stat(other.get(n,{'deck_colors':{}}),p)[1] or 0 for p in pf.PAIRS] for n in spells],float)
    home=[(t[:,:10]*n_).sum(1)/np.maximum(1,n_.sum(1)) for t in fits]   # each card's mean fit where people play it
    def prior(z,m2):
        names=[str(n) for n in z[f'names{3-h}']]; keep=np.array([n in row for n in names]); at=np.array([row[n] for n in names if n in row])
        v,C=z[f'v{3-h}_0'],z[f'C{3-h}_0'].astype(float); J=len(names)
        w,V,g,H=pr.predicted(v[:J][keep],C[:J,:J][np.ix_(keep,keep)],X,at); return w,g,v[J:],at,v[:J][keep]
    w0,g0,_,at0,r0=prior(z0,0); w2,g2,b,at2,r2=prior(z2,2)
    # is v_old - v_new the fit at home?
    com={i:k for k,i in enumerate(at2)}; ii=[(k,com[i]) for k,i in enumerate(at0) if i in com]
    dv=np.array([r0[a]-r2[c] for a,c in ii]); hf=sum(b[j]*home[j] for j in range(2)); hx=hf[[at0[a] for a,_ in ii]]
    out.setdefault('r_home',[]).append(float(np.corrcoef(dv,hx)[0,1])); out.setdefault('slope_home',[]).append(float(np.polyfit(hx,dv,1)[0]))
    out.setdefault('homefit',[]).append([float(np.average(hf[K[:,j]>0],weights=n_.sum(1)[K[:,j]>0]+1)-np.average(hf,weights=n_.sum(1)+1)) for j in range(K.shape[1])])
    out.setdefault('g0',[]).append(g0.tolist()); out.setdefault('g2',[]).append(g2.tolist())
    for job,(us_,pairs) in jobs.items():
        us=[a for u,a in us_ if o.set_read.half(u)==h]
        def M(arm):
            m=np.zeros((len(us),len(spells)))
            for i,a in enumerate(us):
                for n,k in a[arm]['cards'].items():
                    if n in row: m[i,row[n]]+=k
            return m
        for p in pairs:
            A,B=M(p[0]),M(p[1]); d=(A-B).mean(0)
            F=sum(b[j]*((A*t.T[pf.deck_pairs(A,colors)]).sum(1)-(B*t.T[pf.deck_pairs(B,colors)]).sum(1)).mean() for j,t in enumerate(fits))
            Fa,Fb=(sum(b[j]*(m*t.T[pf.deck_pairs(m,colors)]).sum(1).mean() for j,t in enumerate(fits)) for m in (A,B))
            out.setdefault(job+': '+' - '.join(p),[]).append(dict(n=len(us),no_fit=float(d@w0),cards=float(d@w2),fit=float(F),total=float(d@w2+F),home=float(d@hf),
               total_if_home=float(d@w2+d@hf),fitA=float(Fa),homeA=float(A.mean(0)@hf),fitB=float(Fb),homeB=float(B.mean(0)@hf)))
json.dump(out,open(OUT,'w'))
