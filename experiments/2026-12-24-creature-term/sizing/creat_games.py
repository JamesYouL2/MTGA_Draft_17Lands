import glob,numpy as np
rows=[]
for f in sorted(glob.glob('feat-*/**/*.npz',recursive=True)):
    z=np.load(f,allow_pickle=True); s=str(z['set']); c=z['comp'].astype(float); n=list(z['comp_names'])
    sk=np.array([float(q) if q else np.nan for q in z['skill']]); 
    rows.append((s,c[:,n.index('creatures')],c[:,n.index('removal')],z['score'].astype(float),sk,z['cells'].astype(float),z['rank'].astype(str),z['experience'].astype(str)))
print('cells sample',rows[0][5][:3])
edges=[-1,7,9,11,13,15,17,99]; lab=['0-7','8-9','10-11','12-13','14-15','16-17','18+']
def fit(rs,cre_bins=True):
    XtX=0;Xty=0;blocks=[]
    for s,cr,re,sc,sk,ce,rk,ex in rs:
        pw,pg,dw,dg=ce.T   # wins, games on the play and draw
        w=pg+dg; y=(pw+dw)/np.maximum(w,1); ok=(w>0)
        skb=np.where(np.isnan(sk),99,np.floor(np.nan_to_num(sk)*50))
        grp=np.array([f'{a}|{b}|{c}' for a,b,c in zip(skb,rk,ex)]); _,g=np.unique(grp,return_inverse=True)
        b=np.digitize(cr,edges[1:-1],right=True); D=[(b==k).astype(float) for k in range(7) if k!=4]
        X=np.column_stack(D+[sc,re,pg/np.maximum(w,1)]); X,y,w,g=X[ok],y[ok],w[ok],g[ok]
        W=np.bincount(g,w); Xd=np.column_stack([X[:,j]-(np.bincount(g,w*X[:,j])/W)[g] for j in range(X.shape[1])]); yd=y-(np.bincount(g,w*y)/W)[g]
        blocks.append((Xd,yd,w)); XtX=XtX+(Xd*w[:,None]).T@Xd; Xty=Xty+(Xd*w[:,None]).T@yd
    be=np.linalg.solve(XtX,Xty); M=0
    for Xd,yd,w in blocks:
        u=Xd*(w*(yd-Xd@be))[:,None]; M=M+u.T@u
    V=np.linalg.inv(XtX); return be,np.sqrt(np.diag(V@M@V))
be,se=fit(rows)
nb=[l for k,l in enumerate(lab) if k!=4]
tot=np.concatenate([np.digitize(r[1],edges[1:-1],right=True) for r in rows]); sh=np.bincount(tot,minlength=7)/len(tot)
print('decks',len(tot)); print('share',dict(zip(lab,(100*sh).round(1))))
print('vs 14-15 creatures, same deck score, removal, player:'); 
for l,b,e in zip(nb,be,se): print(f'{l:6s} {100*b:+.2f} ({100*e:.2f})')
print('score pt %.3f removal %.3f'%(100*be[6],100*be[7]))
for r in rows:
    b,e=fit([r]); print(r[0],' '.join(f'{l}:{100*x:+.1f}({100*q:.1f})' for l,x,q in list(zip(nb,b,e))[:4]))
