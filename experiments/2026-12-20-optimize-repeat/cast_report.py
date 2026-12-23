"""Casting by arm minus one press, from the graded artifacts in ./graded (descriptive, PROTOCOL.md).
The kit report leaves it out. Pools where the decks do not differ count as zero; sets weigh equally."""
import gzip,json,glob,collections,math
from concurrent.futures import ProcessPoolExecutor
A=("no press","three presses","until no swap"); M=("cast_t2","cast_t3","cast_t4","color_screw_t3")
def one(f):
    d=json.load(gzip.open(f)); r=collections.defaultdict(list)
    for u in d["units"].values():
        b=u["one press"]["grades"]
        for a in A:
            g=u[a]["grades"]
            for m in M: r[a,m].append(g[m]-b[m] if m in g and m in b else 0.0)
    return d["set"], "drafters" if "drafters" in f else "suggested", dict(r)
if __name__=="__main__":
    fs=glob.glob("graded/**/*.json.gz",recursive=True); t=collections.defaultdict(list)
    with ProcessPoolExecutor(2) as p:
        for s,k,r in p.map(one,fs):
            for (a,m),v in r.items(): t[k,a,m,s]+=v
    print(len(fs),"files")
    for k in("drafters","suggested"):
        for a in A:
            out=[]
            for m in M:
                xs=[v for (kk,aa,mm,s),v in t.items() if (kk,aa,mm)==(k,a,m)]
                ms=[sum(v)/len(v) for v in xs]; se=[sum((x-q)**2 for x in v)/len(v)**2 for v,q in zip(xs,ms)]
                out.append(f"{m} {sum(ms)/len(ms):+.2f} ({math.sqrt(sum(se))/len(ms):.3f})")
            print(k,a,len(ms),"; ".join(out))
