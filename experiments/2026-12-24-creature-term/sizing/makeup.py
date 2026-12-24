import json,glob,gzip,sys,numpy as np
s=sys.argv[1]
z=np.load(glob.glob(f'feat-{s}/**/*.npz',recursive=True)[0],allow_pickle=True)
c=z['comp']; n=list(z['comp_names'])
R=json.load(gzip.open(glob.glob(f'prep-{s}/**/ratings_a.json.gz',recursive=True)[0],'rt'))['card_ratings']
by={}
for v in R.values(): by[v['name']]=v
cre=[];rem=[];miss=0;sp=[]
for f in glob.glob(f'nc-{s}/**/{s}-no-composition-*.json',recursive=True):
    for d in json.load(open(f))['drafts']:
        if not d['sim']: continue
        a=b=k=0
        for x in d['sim']['cards']:
            nm,ct=(x['name'],x.get('count',1)) if isinstance(x,dict) else x
            v=by.get(nm)
            if v is None: miss+=ct if not isinstance(x,dict) else 0; continue
            t=v.get('types',[])
            if 'Land' in t: continue
            k+=ct; a+=ct*('Creature' in t); b+=ct*('removal' in (v.get('tags') or []))
        cre.append(a);rem.append(b);sp.append(k)
i=n.index('creatures');j=n.index('removal'); cre=np.array(cre)
sk=np.array([float(q) if q else np.nan for q in z['skill']]); top=sk>=np.nanquantile(sk,.75)
print(s,'advisor n',len(cre),'spells %.1f creat %.1f removal %.1f <10: %.0f%% miss %d'%(np.mean(sp),cre.mean(),np.mean(rem),100*(cre<10).mean(),miss),
 '| drafters creat %.1f removal %.1f <10: %.0f%%'%(c[:,i].mean(),c[:,j].mean(),100*(c[:,i]<10).mean()),'| top quarter creat %.1f rem %.1f <10: %.0f%%'%(c[top,i].mean(),c[top,j].mean(),100*(c[top,i]<10).mean()))
