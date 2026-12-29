import numpy as np,glob,os,collections
S=collections.defaultdict(list)
for p in sorted(glob.glob(os.path.expanduser('~/.cache/land-value/*.npz'))):
    d=np.load(p); m,sk,w,t=d['main'],d['skill'],d['won'],d['turns']; ok=(sk>0)&(np.char.str_len(m)==2)
    m,sk,w,t=m[ok],sk[ok],w[ok],t[ok]
    for c in 'WUBRG':
        h=np.char.find(m,c)>=0
        # win rate at equal skill: residual on skill
        r=w-np.polyval(np.polyfit(sk,w,2),sk)
        S[c].append((sk[h].mean()-sk[~h].mean(),100*(w[h].mean()-w[~h].mean()),100*(r[h].mean()-r[~h].mean()),t[h].mean()-t[~h].mean()))
for c in 'WUBRG':
    a=np.array(S[c]); print(c,'player skill %+.2f (%.2f)  win rate %+.2f  at equal skill %+.2f (%.2f)  turns %+.2f'%(a[:,0].mean(),a[:,0].std(ddof=1)/19**.5,a[:,1].mean(),a[:,2].mean(),a[:,2].std(ddof=1)/19**.5,a[:,3].mean()))
