import numpy as np,pandas as pd,hashlib,subprocess,random,json,pathlib,os
from sklearn.datasets import load_digits
from statsmodels.datasets import co2,sunspots
os.chdir(pathlib.Path(__file__).resolve().parent)
inputs=[]; meta=[]
def add(group,fam,a,seed=-1):
 a=np.asarray(a,dtype='<i8').ravel(); i=len(inputs);inputs.append(a);meta.append(dict(id=i,group=group,family=fam,n=len(a),seed=seed,sha256=hashlib.sha256(a.tobytes()).hexdigest(),unique=int(len(np.unique(a)))))
for n in [1000,10000]:
 for seed in range(34001,34011):
  for fam in ['organ_spikes','sawtooth_17','rotated_sorted','alternating_extremes','clustered_zeros','nested_duplicate_blocks','sparse_inversions','sample_bias']:
   rng=np.random.default_rng(seed);x=np.arange(n,dtype=np.int64)
   if fam=='organ_spikes': a=np.minimum(x,n-1-x);a[rng.choice(n,n//20,False)]=n+np.arange(n//20)
   elif fam=='sawtooth_17': a=(x+seed)%17; rng.shuffle(a[:n//10])
   elif fam=='rotated_sorted': a=np.roll(x,int(rng.integers(1,n)))
   elif fam=='alternating_extremes': a=np.where(x%2==0,x//2,n-1-x//2); k=rng.choice(n,2,False);a[k]=a[k[::-1]]
   elif fam=='clustered_zeros': a=rng.integers(-n,n,n); start=int(rng.integers(0,n-n//4));a[start:start+n//4]=0
   elif fam=='nested_duplicate_blocks': a=np.repeat(rng.integers(-8,9,(n+63)//64),64)[:n]
   elif fam=='sparse_inversions': a=x.copy(); k=rng.choice(n,2*(n//100),False);a[k]=a[k[::-1]]
   else:
    a=rng.permutation(x);ix=np.arange(9)*(n-1)//8
    for j,t in zip(ix,range(9)):
     k=np.flatnonzero(a==t)[0];a[j],a[k]=a[k],a[j]
   add('static',fam,a,seed)
d=load_digits();pix=d.data.astype(np.int64)
for j in range(0,pix.size,10000):add('real','digits_block_'+str(j//10000),pix.ravel()[j:j+10000])
add('real','digits_column_major',pix.T.ravel());add('real','digits_row_major',pix.ravel());add('real','digits_labels',d.target);add('real','digits_image_sums',pix.sum(axis=1));add('real','co2',np.rint(co2.load_pandas().data.co2.dropna().values*10));add('real','sunspots',np.rint(sunspots.load_pandas().data.SUNACTIVITY.values*10))
r=subprocess.run(['./adversary21'],input=''.join(f'{a} {n}\n' for a in [0,1] for n in [1000,10000]),text=True,capture_output=True,check=True).stdout.splitlines();diag=[]
for h,v in zip(r[::2],r[1::2]):
 vals=list(map(int,h.split()));a,n,ok,bad,*rest=vals;ranks=np.array(list(map(int,v.split())));assert ok and not bad and np.array_equal(np.sort(ranks),np.arange(n));diag.append(vals);add('adaptive_replay',f'generated_for_{a}',ranks)
pd.DataFrame(diag,columns='algorithm n correct inconsistent_signs cmp writes swaps parts fallback changes depth observed_comparisons'.split()).to_csv('adversary_diagnostic.csv',index=False)
m=pd.DataFrame(meta);m.to_csv('manifest.csv',index=False);np.savez_compressed('inputs.npz',**{str(i):a for i,a in enumerate(inputs)})
rng=random.Random(34101);ids=list(range(len(inputs)));rng.shuffle(ids);schedule={i:[rng.sample(range(4),4) for _ in range(11)] for i in ids};json.dump({'ids':ids,'orders':schedule},open('schedule.json','w'))
with open('timing_input.txt','w') as f:
 for i in ids:f.write(f'{i} {len(inputs[i])}\n'+ ' '.join(map(str,inputs[i]))+'\n'+' '.join(str(a) for row in schedule[i] for a in row)+'\n')
with open('raw.csv','w') as out:subprocess.run(['taskset','-c','0','./timing20'],stdin=open('timing_input.txt'),stdout=out,check=True)
rows=[];coverage=[]
with open('counts_input.txt','w') as f:
 for i,a in enumerate(inputs):
  for alg in [0,1]:f.write(f'{alg} {len(a)} -1 1\n'+' '.join(map(str,a))+'\n')
with open('traces.txt','w') as out:subprocess.run(['./counted20'],stdin=open('counts_input.txt'),stdout=out,check=True)
with open('traces.txt') as f:
 for i,a in enumerate(inputs):
  for alg in [0,1]:
   h=list(map(int,f.readline().split()));rows.append([i,alg,*h]);parents={}
   for _ in range(h[-1]):
    l,r,x,y,action,pc,pw=map(int,f.readline().split());m=r-l+1
    if (l,r) in parents and m>=128:
     pm,pe,pr,depth=parents[l,r];branch='A0' if pe<=.055710306406685235 else 'A1' if pe<=.2396694214876033 and pr<=1.00374531835206 else 'A4';coverage.append([i,alg,l,r,depth,pm,pe,pr,branch,action]);assert alg==0 or int(branch[1])==action
    depth=parents.get((l,r),(0,0,0,0))[3]+1;e=(y-x+1)/m
    if x>l:parents[l,x-1]=(m,e,pc/m,depth)
    if r>y:parents[y+1,r]=(m,e,pc/m,depth)
pd.DataFrame(rows,columns='id algorithm correct cmp writes swaps sample parts fallback changes depth trace_count'.split()).to_csv('counts.csv',index=False)
pd.DataFrame(coverage,columns='id algorithm l r depth parent_n e c expected actual'.split()).to_csv('coverage.csv',index=False)
print(pd.DataFrame(meta).groupby('group').size())
