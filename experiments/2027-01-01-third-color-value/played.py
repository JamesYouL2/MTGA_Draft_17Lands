"""How often a third-color card that was taken is then played: by players at a gap above the price, and by "priced". Run by hand after the verdict.
The paths are those of the machine it ran on."""
import sys,os,json,gzip,glob,collections,numpy as np
s=sys.argv[1]; X="/home/jjy/.cache/open-questions/wt/experiments/2027-01-01-third-color-value"; sys.path.insert(0,X)
import fit_value as f, value
by=json.load(open(f"{X}/values/{s}.json"))["by"]
f.DRAFTS=15000; got=[]; orig=f.choices
def wrap(P,K,half,k,t,third):
    rows=orig(P,K,half,k,t,third)
    for r in rows:
        r2=r[r[:,4]==1]
        if not len(r2): continue
        T=r2[:,7:]; rest=sum(by[n]*T[:,i] for i,n in enumerate(value.NAMES) if n!="gap"); pr=np.clip(-rest/by["gap"],0,25); ok=T[:,1]>pr
        q=r2[:,0].astype(int); got.append(np.column_stack([q,P[q,t],ok,third+0*q]))
    return rows
f.choices=wrap
class A: pass
a=A(); home=os.path.expanduser("~/.cache"); a.src="/tmp/claude-1000/s/805623805334/scratchpad/picks/app442"; a.npz=f"{home}/draft-strategy/npz/{s}/{s}.npz"; a.ratings=[f"{home}/three-colors/toward/prep/{s}/ratings_{x}.json.gz" for x in "ab"]; a.set=s; a.out=f"played/{s}.npz"
f.table(a)
z=np.load(a.npz,allow_pickle=True); idx=np.flatnonzero((z["games"]>0)&np.isfinite(z["skill"])); idx=np.sort(np.random.default_rng(0).choice(idx,f.DRAFTS,False)) if len(idx)>f.DRAFTS else idx
G=np.concatenate(got).astype(int); D=z["deck"][idx]; pl=D[G[:,0],G[:,1]]>0; w=G[:,2]==1
print(s,"players: took at a gap above the price, n",w.sum(),"played",pl[w].mean().round(3),"| below the price",(~w).sum(),pl[~w].mean().round(3))
# the app
import lab
from src.mana_cost import off_color_requirements as off
app=lab.App(a.ratings[0]); n=p=0; main=collections.Counter()
for path in glob.glob(f"graded/{s}/*.json.gz"):
    for u,x in json.load(gzip.open(path))["units"].items():
        old,new=x["builds"],x["priced"]
        cs=collections.Counter()
        for name,k in old["cards"].items():
            c=(app.cards([name]) or [None])[0]
            if c and "Land" not in c["types"]:
                for y in c["colors"]: cs[y]+=k
        two=[y for y,_ in cs.most_common(2)]
        for name,k in new["pool"].items():
            e=k-old["pool"].get(name,0)
            if e<=0: continue
            c=(app.cards([name]) or [None])[0]
            if not c or "Land" in c["types"] or not off(c,two) or not value.playable(float(c["deck_colors"]["All Decks"].get("gihwr") or 0),app.metrics): continue
            n+=e; p+=min(e,new["cards"].get(name,0))
print(s,"app: good off-color cards that priced took and builds didn't",n,"played",round(p/n,3))
