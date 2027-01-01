"""Does counting stranded spells at the end of a game give the right cost? Simulated races with a known answer. python stop.py SEED"""
import sys,numpy as np
rng=np.random.default_rng(int(sys.argv[1])); N=150000
# each turn: one card; every castable spell held adds one play a turn at most; margin moves by plays less the opponent's; first to +-B wins
def game(src,offs,N,B=5.0,tempo=1.0,noise=1.3):
    """src: lands by color (3), offs: one-pip spells by color (3), 17+23"""
    kinds=np.r_[np.repeat([0,1,2],src),np.repeat([3,4,5],offs)]; o=np.argsort(rng.random((N,40)),1); deck=kinds[o]
    cum=np.cumsum(deck[:,:,None]==np.arange(6)[None,None],1).astype(np.int16)   # N,40,6
    L=cum[:,:,:3]; S=cum[:,:,3:]; have=L>0; strand=(S*~have).sum(2)*(L.sum(2)>0); m=np.zeros(N); done=np.zeros(N,int); used=np.zeros(N); win=np.zeros(N,bool)
    play=rng.random(N)<.5
    for t in range(1,18):
        i=np.minimum(39,6+t); cast=(S[:,i]*have[:,i]).sum(1)-used; c=np.clip(np.minimum(cast,np.minimum(L[:,i].sum(1)/3.,1.5)),0,None); used+=c
        m+=np.where(done==0,tempo*(c-.72)+noise*rng.normal(size=N)*.8,0); e=(done==0)&((np.abs(m)>=B)|(t==17)); win[e]=m[e]>0; done[e]=i+1
    return dict(hand=strand[:,6],seen=strand[np.arange(N),done-1],Lh=L[:,6].sum(1),Sh=S[:,6].sum(1),La=L[np.arange(N),done-1].sum(1),Sa=S[np.arange(N),done-1].sum(1),win=win,all=(strand,L.sum(2),S.sum(2)),n=done)
decks={'2c':((9,8,0),(12,11,0)),'3c':((7,6,4),(9,9,5)),'3c bad':((7,6,4),(8,8,7))}
res={k:game(*v,N) for k,v in decks.items()}
X,Y,E={},{},{}
for k,r in res.items():
    st,L,S=r['all']
    def ex(Lq,Sq):  # expected stranded by lands seen (per spell), from this deck's own shuffles
        T=np.zeros(19)
        for l in range(1,19): q=(L==l)&(S>0); T[l]=(st[q]/S[q]).mean() if q.any() else 0
        return T
    T=ex(0,0); r['T']=T; r['eh']=r['Sh']*T[np.minimum(18,r['Lh'])]; r['ea']=r['Sa']*T[np.minimum(18,r['La'])]
def reg(keys,after=True):
    x,y=[],[]
    for k in keys:
        r=res[k]; one=lambda v,n:np.eye(n)[np.minimum(n-1,v)]; x.append(np.column_stack([r['hand']-r['eh'],r['seen']-r['ea'],one(r['Lh'],8),one(r['La'],15),one(r['Sa'],20),*[np.full(N,k==j) for j in keys[1:]]])); y.append(r['win'])
    x=np.vstack(x).astype(float); y=np.concatenate(y).astype(float); return 100*(np.linalg.pinv(x.T@x,rcond=1e-10,hermitian=True)@(x.T@y))[:2]
b=reg(list(decks))
for k in ('3c','3c bad'):
    true=100*(res[k]['win'].mean()-res['2c']['win'].mean()); est=b[0]*(res[k]['eh'].mean()-res['2c']['eh'].mean())+b[1]*(res[k]['ea'].mean()-res['2c']['ea'].mean())
    print(f"seed {sys.argv[1]} {k}: won {100*res['2c']['win'].mean():.1f} -> {100*res[k]['win'].mean():.1f}; true cost {true:+.2f}, read {est:+.2f}, ratio {est/true:.2f}; per stranded: hand {b[0]:+.2f} seen {b[1]:+.2f}; length {res[k]['n'].mean():.1f}")
