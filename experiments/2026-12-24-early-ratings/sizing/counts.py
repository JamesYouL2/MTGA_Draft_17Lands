"""Counts by day bucket for one set: games in hand (All, pairs) and average pick.

Ran locally on 17Lands dumps of DSK, FIN, HOB and SOS; fit.py reads its output (fit.txt).
"""
import sys,gzip,pickle
import numpy as np, pandas as pd
code=sys.argv[1]; path=f"{code}.csv.gz"
head=pd.read_csv(path,nrows=0).columns
t="game_time" if "game_time" in head else "draft_time"
names=[c[5:] for c in head if c.startswith("deck_") and c[5:] not in("Plains","Island","Swamp","Mountain","Forest")]
oh=[f"opening_hand_{n}" for n in names]; dr=[f"drawn_{n}" for n in names]
K={}
for ch in pd.read_csv(path,usecols=[t,"main_colors","won"]+oh+dr,dtype={c:"float32" for c in oh+dr},chunksize=15000):
    x=np.nan_to_num(ch[oh].to_numpy())+np.nan_to_num(ch[dr].to_numpy()); w=(ch.won.astype(str)=="True").to_numpy()
    lab=(ch[t].astype(str).str[:10]+"|"+ch.main_colors.fillna("").astype(str)).to_numpy()
    for u in np.unique(lab):
        m=lab==u; s=K.setdefault(tuple(u.split("|")),[np.zeros(len(names)),np.zeros(len(names)),0])
        s[0]+=x[m].sum(0); s[1]+=x[m&w].sum(0); s[2]+=int(m.sum())
P={}
with gzip.open(f"{code}.draft.csv.gz","rt") as f:
    h=f.readline().split(",")[:12]; i={n:k for k,n in enumerate(h)}
    import csv
    for line in f:
        a=line.split(",",12)
        d=a[i["draft_time"]][:10]; c=a[i["pick"]]
        if c.startswith('"'): a=next(csv.reader([line])); c=a[i["pick"]]
        p=P.setdefault(d,{}).setdefault(c,[0,0]); p[0]+=1; p[1]+=int(a[i["pick_number"]])+1
pickle.dump((names,K,P),open(f"{code}.pkl","wb"))
