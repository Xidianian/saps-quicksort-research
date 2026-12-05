import benchmark as b
import random, json, hashlib, math
from collections import Counter
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).resolve().parent
assert all(hashlib.sha256((P/f).read_bytes()).hexdigest()==h for f,h in json.loads((P/'SHA256SUMS.json').read_text()).items())
def gen(n,seed,kind):
 rng=random.Random(seed); ix=[i*(n-1)//8 for i in range(9)]
 if kind=='biased_distinct':
  a=list(range(9,n));rng.shuffle(a);it=iter(a);d=dict(zip(ix,range(9)));return [d[i] if i in d else next(it) for i in range(n)]
 frac,layout=kind.split('_'); e={'low':.05,'mid':.08,'high':.25}[frac]; z=round(n*e)-9; k=n-9-z; neg=list(range(-k//2,0))[:k//2];pos=list(range(1,k-len(neg)+1));rng.shuffle(neg);rng.shuffle(pos)
 if layout=='shuffle': vals=neg+pos+[0]*z;rng.shuffle(vals)
 else:
  vals=[]
  for i in range(max(len(neg),len(pos))):
   if i<len(pos):vals.append(pos[i])
   if i<len(neg):vals.append(neg[i])
  for j in range(z):vals.insert((j*len(vals))//max(1,z),0)
 it=iter(vals); s=set(ix);return [0 if i in s else next(it) for i in range(n)]
def job(t):
 n,seed,kind=t;a=gen(n,seed,kind);assert len(a)==n;expected=sorted(a);out=[]
 for name in ['bm','v4']:
  x=a.copy(); acts=Counter(); trace=[]; depths=[];caps=[]
  if name=='bm':c,_=b.run(x,'bm_split_end',seed);changes=0;depth=c.max_partition_depth
  else:
   def factory():c=b.Metrics();caps.append(c);return c
   def part(a,l,r,c,i):
    ch=b.R.part(a,l,r,c,i);acts[i]+=1
    if not trace:trace.append(ch[0][1])
    return ch
   def feat(m,d,budget,h):
    depths.append(d);assert d<2*(n.bit_length()-1)+2;return b.R.feat(m,d,budget,h)
   b.ns.update(Metrics=factory,part=part,feat=feat)
   try:cost,changes=b.ns['run'](x,*b.v4)
   finally:b.ns.update(Metrics=b.Metrics,part=b.R.part,feat=b.R.feat)
   c=caps[0]
   assert b.R.C(c)==cost and sum(acts.values())==c.partitions and sum(v for i,v in acts.items() if i!=0)==changes
   depth=max(depths,default=0)
  assert x==expected
  out.append(dict(n=n,seed=seed,kind=kind,root=b.digest(a),algorithm=name,comparisons=b.R.C(c),writes=sum(c.array_writes.values()),swaps=sum(c.swaps.values()),fallback=c.fallback_calls,depth=depth,changes=changes,root_e=trace[0][2] if trace else None,root_c=trace[0][4] if trace else None,**{f'action{i}':acts[i] if name=='v4' else None for i in range(6)}))
 return out
if __name__=='__main__':
 tasks=[(n,s,k) for n in (1000,10000) for s in range(24001,24006) for k in [f'{e}_{l}' for e in ('low','mid','high') for l in ('shuffle','alternate')]+['biased_distinct']]
 with ProcessPoolExecutor(max_workers=4) as ex: rows=[r for rs in ex.map(job,tasks) for r in rs]
 assert len(rows)==140;b.write('stress_runs.csv',rows);print('stress runs',len(rows))
