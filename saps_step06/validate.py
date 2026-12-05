from baselines import *
from itertools import product
from pathlib import Path
P=Path(__file__).parent; counts=Counter(); rows=[]
for n in range(1,8):
 for t in product(range(3),repeat=n):
  for p in range(n):
   a=list(t); c=Metrics(); x,y=split_end(a,0,n-1,p,c); v=t[p]
   assert sorted(a)==sorted(t) and all(z<v for z in a[:x]) and all(z==v for z in a[x:y+1]) and all(z>v for z in a[y+1:]); counts['split_end']+=1
   if n>1:
    a=list(t); c=Metrics(); c.swap(a,0,p,'pivot'); j=hoare(a,0,n-1,0,c)
    assert 0<=j<n-1 and sorted(a)==sorted(t) and max(a[:j+1])<=min(a[j+1:]); counts['hoare']+=1
  if n>=2:
   a=list(t); c=Metrics(); children,equal=dual(a,0,n-1,c); assert sorted(a)==sorted(t)
   if not equal:
    i=children[0][1]+1; j=children[2][0]-1
    assert i<j and all(z<a[i] for z in a[:i]) and all(a[i]<=z<=a[j] for z in a[i+1:j]) and all(z>a[j] for z in a[j+1:])
   else:
    x=children[0][1]+1; y=children[1][0]-1; assert all(z<a[x] for z in a[:x]) and all(z==a[x] for z in a[x:y+1]) and all(z>a[x] for z in a[y+1:])
   counts['dual']+=1
for kind in DISTS:
 for n in (0,1,24,25,40,41,127,257,1024):
  for seed in (2101,2102,2103):
   original=generate(kind,n,seed); expected=sorted(original); h=digest(original)
   for name in ALL:
    a=original.copy(); t=time.perf_counter_ns(); c=sort_extended(a,name,seed=seed+100000); elapsed=time.perf_counter_ns()-t
    assert a==expected; d=c.report(); assert d['total_array_writes']>=2*d['total_swaps']; counts['full_sort']+=1
    if name=='native_python_ordering':
     for key in ('array_writes','sample_writes','swaps','total_array_writes','total_sample_writes','total_swaps','partitions','ternary_partitions','fallback_calls','max_partition_depth','max_stack_depth','expansions'): d[key]=None
    rows.append(dict(variant=name,distribution=kind,n_actual=n,seed=seed,pivot_seed=seed+100000,input_sha256=h,elapsed_ns=elapsed,timing_mode='diagnostic',**d))
for name in EXTRA:
 for kind in DISTS:
  a=generate(kind,127,2101); e=sorted(a); c=sort_extended(a,name,depth_budget=0); assert a==e and c.fallback_calls==1 and c.partitions==0; counts['forced_fallback']+=1
(P/'diagnostics.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows)); report=dict(status='PASS',counts=dict(counts),total=sum(counts.values()),python=sys.version,platform=platform.platform()); (P/'validation.json').write_text(json.dumps(report,indent=2)); print(report)
