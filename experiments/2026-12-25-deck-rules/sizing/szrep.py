import json,glob,os,collections
sets=sorted({os.path.basename(p).split('-')[0] for p in glob.glob('sz/*.json')})
heads=[h for h in os.listdir('copies') if h!='base']
L=lambda s,h:json.load(open(f'sz/{s}-{h}.json'))['rows']
base={s:L(s,'base') for s in sets}
b=[r for s in sets for r in base[s] if r]
print('pools',len(b),'spells',collections.Counter(r['spells'] for r in b).most_common(8),'colors',collections.Counter(r['colors'] for r in b))
print('soup first', sum('Soup' in r['label'] for r in b)/len(b),'splash first',sum('Splash' in r['label'] for r in b)/len(b),'greedy mana note',sum('Greedy' in r['notes'] for r in b)/len(b),'incomplete',sum('Incomplete' in r['notes'] for r in b)/len(b))
for h in sorted(heads):
    ch=[];diff=[]
    for s in sets:
        x=L(s,h); c=[(p,q) for p,q in zip(base[s],x) if (p or q)]
        k=[(p,q) for p,q in c if (p is None)!=(q is None) or p['cards']!=q['cards']]
        ch.append(len(k)/len(c))
        for p,q in k:
            if p and q:
                A,B=dict(map(tuple,p['cards'])),dict(map(tuple,q['cards'])); diff.append(sum(max(0,n-B.get(m,0)) for m,n in A.items()))
    top=sorted(zip(ch,sets),reverse=True)[:3]
    print(f"{h:20s} changed {sum(ch)/len(ch):6.2%}  cards moved {sum(diff)/max(1,len(diff)):4.1f}  most: "+', '.join(f'{s} {c:.0%}' for c,s in top))
