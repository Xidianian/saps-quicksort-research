"""Offline partition experiments. All outcome labels use actual executed partitions."""
import csv, random, math, json, statistics, hashlib, platform
from pathlib import Path
from instrumented_sort import Metrics, insertion, indices, generate, digest, DISTS, dnf
from baselines import hoare, split_end, sort_extended
P=Path(__file__).parent
SIZES=(128,512,2048); SAMPLES=(3,9,15,31,63)
TRAIN=tuple(DISTS); HOLD=('zipf','runs','mixed')
def gen(kind,n,seed):
    if kind in DISTS: return generate(kind,n,seed)
    r=random.Random(seed)
    if kind=='zipf': return r.choices(range(1,65),weights=[1/i for i in range(1,65)],k=n)
    if kind=='runs':
        a=list(range(n)); r.shuffle(a); return [v for i in range(0,n,32) for v in sorted(a[i:i+32])]
    return list(range(n//2))+[r.randrange(8) for _ in range(n-n//2)]
def pilot(a,ix):
    c=Metrics(); v=[a[i] for i in sorted(ix)]; s=len(v); c.sample_writes['pilot']+=s
    asc=desc=eq=0
    for x,y in zip(v,v[1:]):
        q=c.cmp(x,y,'pilot'); asc+=q<0; desc+=q>0; eq+=q==0
    insertion(v,0,s-1,c,'pilot',True)
    groups=[1]
    for x,y in zip(v,v[1:]):
        if c.cmp(x,y,'pilot')==0: groups[-1]+=1
        else: groups.append(1)
    return dict(collision=sum(k*(k-1) for k in groups)/(s*(s-1)),direction=abs(asc-desc)/(s-1),adj_equal=eq/(s-1),max_mass=max(groups)/s,distinct=len(groups),pilot_cmp=c.report()['total_comparisons'],pilot_writes=c.report()['total_sample_writes'])
def action(a,ix,part):
    b=a.copy(); m=len(b); c=Metrics(); ix=list(ix); s=len(ix); c.sample_writes['pivot']+=s
    # Sort indices by keys, not keys by numeric shortcuts.
    for i in range(1,s):
        x=ix[i]; j=i-1
        while j>=0 and c.cmp(b[ix[j]],b[x],'pivot')>0:
            ix[j+1]=ix[j]; c.sample_writes['pivot']+=1; j-=1
        ix[j+1]=x; c.sample_writes['pivot']+=1
    p=ix[s//2]; v=b[p]
    if part=='hoare':
        c.swap(b,0,p,'pivot'); j=hoare(b,0,m-1,0,c); L,R=j+1,m-j-1; E=0
        assert 0<L<m and max(b[:L])<=min(b[L:])
    else:
        x,y=dnf(b,0,m-1,v,c) if part=='dnf' else split_end(b,0,m-1,p,c)
        L,E,R=x,y-x+1,m-y-1
        assert all(z<v for z in b[:L]) and all(z==v for z in b[L:L+E]) and all(z>v for z in b[L+E:])
    assert sorted(b)==sorted(a) and L+E+R==m
    g=lambda x:x*math.log2(x) if x>1 else 0
    # Offline counterfactual: fixed common continuation, not SAPS v2.
    children=(b[:L],b[L+E:]); downstream=0
    for child in children:
        expected=sorted(child); cc=sort_extended(child,'bm_split_end'); assert child==expected
        downstream+=cc.report()['total_comparisons']
    return dict(actual_continuation_cmp=downstream,actual_total_cmp=c.report()['total_comparisons']+downstream,left=L,equal_removed=E,right=R,pivot_equal=a.count(v),imbalance=abs(L-R)/max(1,L+R),pivot_cmp=c.comparisons['pivot'],partition_cmp=c.comparisons['partition'],array_writes=c.report()['total_array_writes'],sample_writes=c.report()['total_sample_writes'],proxy=c.report()['total_comparisons']+g(L)+g(R))
def main():
    from collections import Counter
    rows=[]; pilots=[]; seen={}; cases=0
    for split,kinds,seeds in [('calibration',TRAIN,range(3101,3107)),('validation',TRAIN,range(4101,4104)),('shift',HOLD,range(5101,5104))]:
      for kind in kinds:
       for n in SIZES:
        for seed in seeds:
         a=gen(kind,n,seed); h=digest(a)
         if h in seen: continue # deterministic repeats and cross-split leakage
         seen[h]=split; cases+=1; case=dict(case_id=h,split=split,distribution=kind,n=n,seed=seed)
         freq=Counter(a); true=sum(k*(k-1) for k in freq.values())/(n*(n-1)); direction=abs(sum(x<y for x,y in zip(a,a[1:]))-sum(x>y for x,y in zip(a,a[1:])))/(n-1)
         for s in (9,17):
          for design in ('random','spaced'):
           ix=random.Random(seed*100+s).sample(range(n),s) if design=='random' else indices(0,n-1,s)
           pilots.append(dict(**case,size=s,design=design,true_collision=true,true_direction=direction,**pilot(a,ix)))
         for s in SAMPLES:
          for design in ('random','spaced'):
           ix=random.Random(seed*1000+s).sample(range(n),s) if design=='random' else indices(0,n-1,s)
           for part in ('hoare','dnf','split_end'):
            rows.append(dict(**case,size=s,design=design,partition=part,**action(a,ix,part)))
    for name,data in [('pilots',pilots),('actions',rows)]:
      with (P/(name+'.csv')).open('w',newline='') as f:
       w=csv.DictWriter(f,fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    summary={'cases':cases,'pilot_rows':len(pilots),'action_rows':len(rows),'python':platform.python_version(),'splits':dict(Counter(seen.values())),'pilot_errors':{},'oracle':{},'actual_oracle':{}}
    for split in ('calibration','validation','shift'):
     for s in (9,17):
      for d in ('random','spaced'):
       rr=[r for r in pilots if r['split']==split and r['size']==s and r['design']==d]
       summary['pilot_errors'][f'{split}/{s}/{d}']={k:statistics.mean(abs(r[k]-r['true_'+k]) for r in rr) for k in ('collision','direction')}|{'cmp':statistics.mean(r['pilot_cmp'] for r in rr)}
     rr=[r for r in rows if r['split']==split]; by={}
     for r in rr: by.setdefault(r['case_id'],[]).append(r)
     gains=[]; best=Counter()
     for group in by.values():
      b=min(group,key=lambda r:r['proxy']); ref=next(r for r in group if r['size']==9 and r['design']=='spaced' and r['partition']=='split_end'); gains.append((ref['proxy']-b['proxy'])/ref['proxy']); best[(b['size'],b['design'],b['partition'])]+=1
     summary['oracle'][split]={'mean_proxy_gain':statistics.mean(gains),'best_actions':{str(k):v for k,v in best.items()}}
     gains=[]; best=Counter(); proxy_regret=[]; fixed_regret=[]
     for group in by.values():
      b=min(group,key=lambda r:r['actual_total_cmp']); ref=next(r for r in group if r['size']==9 and r['design']=='spaced' and r['partition']=='split_end'); pred=min(group,key=lambda r:r['proxy']); gains.append((ref['actual_total_cmp']-b['actual_total_cmp'])/ref['actual_total_cmp']); best[(b['size'],b['design'],b['partition'])]+=1
      proxy_regret.append((pred['actual_total_cmp']-b['actual_total_cmp'])/b['actual_total_cmp']); fixed_regret.append((ref['actual_total_cmp']-b['actual_total_cmp'])/b['actual_total_cmp'])
     summary['actual_oracle'][split]={'mean_actual_gain':statistics.mean(gains),'mean_proxy_regret':statistics.mean(proxy_regret),'mean_fixed_regret':statistics.mean(fixed_regret),'best_actions':{str(k):v for k,v in best.items()}}
    (P/'summary.json').write_text(json.dumps(summary,indent=2)); print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
