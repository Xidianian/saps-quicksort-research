import numpy as np,subprocess,pandas as pd,hashlib
# Separate exploratory search, not part of frozen static benchmark. Target small parent with skewed split.
arrays=[];meta=[]
for n in [160,200,240,260,1000]:
 for seed in range(35001,35101):
  rng=np.random.default_rng(seed)
  if n<300:
   a=np.r_[np.arange(-int(n*.1),0),np.zeros(int(n*.1),dtype=int),np.arange(1,n-2*int(n*.1)+1)];rng.shuffle(a)
   # force ninther to zero without changing multiset
   for j in np.arange(9)*(n-1)//8:
    if a[j]!=0:
     k=next(k for k in np.flatnonzero(a==0) if k not in set(np.arange(9)*(n-1)//8));a[j],a[k]=a[k],a[j]
  else:
   a=rng.choice(np.r_[np.arange(-100,0),np.repeat(0,20),np.arange(1,800)],n,replace=True)
  arrays.append(a);meta.append((n,seed))
q=''.join(f'1 {len(a)} -1 1\n'+ ' '.join(map(str,a))+'\n' for a in arrays)
r=subprocess.run(['./counted20'],input=q,text=True,capture_output=True,check=True).stdout.splitlines();i=0;rows=[];hits=[]
for a,(n,seed) in zip(arrays,meta):
 h=list(map(int,r[i].split()));i+=1;assert h[0]==1;parents={};hit=0;deep=0
 for _ in range(h[-1]):
  l,r_,x,y,act,pc,pw=map(int,r[i].split());i+=1;m=r_-l+1;d=parents.get((l,r_),(0,0,0,0))[3]
  if (l,r_) in parents and m>=128:
   pm,e,c,d=parents[l,r_]
   if .055710306406685235<e<=.2396694214876033 and c>1.00374531835206:
    assert act==4;hits.append((n,seed,d,pm,m,e,c));hit+=1;deep+=d>=2
  if x>l:parents[l,x-1]=(m,(y-x+1)/m,pc/m,d+1)
  if r_>y:parents[y+1,r_]=(m,(y-x+1)/m,pc/m,d+1)
 rows.append((n,seed,hashlib.sha256(np.asarray(a,dtype='<i8').tobytes()).hexdigest(),hit,deep))
pd.DataFrame(rows,columns=['n','seed','sha256','branch_hits','deep_hits']).to_csv('target_search.csv',index=False);pd.DataFrame(hits,columns=['n','seed','depth','parent_n','child_n','e','c']).to_csv('target_hits.csv',index=False);print('hits',len(hits),'deep',sum(x[2]>=2 for x in hits));print(pd.DataFrame(hits).head())
