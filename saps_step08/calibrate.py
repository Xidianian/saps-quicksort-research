import csv,json,statistics as st,itertools,platform,time
from pathlib import Path
from collections import defaultdict
from dataclasses import asdict
from experiment import gen,TRAIN,HOLD
from instrumented_sort import digest,Metrics
from baselines import sort_extended
from saps_v2 import Policy,sort_v2,probe
P=Path(__file__).parent

def write(name,rows):
 with (P/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
 with (P/'prior_actions.csv').open() as f: ar=list(csv.DictReader(f))
 with (P/'prior_snapshots.csv').open() as f: sn={r['case']:r for r in csv.DictReader(f)}
 groups=defaultdict(list)
 for r in ar:groups[r['case']].append(r)
 budgets=[]
 for h,rs in groups.items():
  r=sn[h];ref=int(next(x for x in rs if x['size']=='9' and x['design']=='spaced' and x['partition']=='split_end')['actual_total_cmp']);best=min(int(x['actual_total_cmp']) for x in rs);overhead=int(r['p9_pilot_cmp'])+int(r['local9_cmp']);m=int(r['n'])
  budgets.append(dict(case=h,root=r['root'],split=r['split'],n=m,bin='64-127' if m<128 else '128-255' if m<256 else '256-511' if m<512 else '512+',reference=ref,oracle=best,gross=ref-best,pilot=overhead,remaining=ref-best-overhead))
 write('budgets.csv',budgets)
 for t in itertools.product(range(4),repeat=3):
  a=[-99,*t,99];c=Metrics();p,*_=probe(a,1,3,c);assert a[p]==sorted(t)[1],t
 policies={f'p{i:02}':Policy(*v) for i,v in enumerate(itertools.product((128,512,2048),('dnf','split_end'),('hoare','split_end'),(True,False)))};policies['disabled']=Policy(10**12)
 (P/'candidate_policies.json').write_text(json.dumps({k:asdict(v) for k,v in policies.items()},indent=2))
 rows=[];roots=[];seen=set();bases=['bm_split_end','hoare_median3','dnf_ninther']
 for split,seeds in [('calibration',(9101,9102)),('development_check',(10101,10102))]:
  for n in (512,2048,8192):
   for kind in TRAIN+HOLD:
    for seed in seeds:
     a=gen(kind,n,seed);h=digest(a)
     if h in seen:continue
     seen.add(h);expected=sorted(a);roots.append(dict(root=h,split=split,kind=kind,n=n,seed=seed))
     for name in bases+(list(policies) if split=='calibration' else ['selected','disabled']):
      b=a.copy();t=time.perf_counter_ns()
      if name in bases:c=sort_extended(b,name);stats={}
      else:c,stats=sort_v2(b,chosen if name=='selected' else policies[name])
      elapsed=time.perf_counter_ns()-t;assert b==expected
      rep=c.report();rows.append(dict(root=h,split=split,kind=kind,n=n,seed=seed,policy=name,comparisons=rep['total_comparisons'],pivot_cmp=c.comparisons['pivot'],partition_cmp=c.comparisons['partition'],array_writes=rep['total_array_writes'],sample_writes=rep['total_sample_writes'],fallback=c.fallback_calls,partitions=c.partitions,probes=stats.get('probes',0),expanded=stats.get('expanded',0),adapted=stats.get('adapted',0),elapsed_ns=elapsed))
   print(split,n,len(rows),flush=True)
  if split=='calibration':
   refs={r['root']:r['comparisons'] for r in rows if r['policy']=='bm_split_end'}
   def score(name):
    by=defaultdict(list)
    for r in rows:
     if r['policy']==name:by[(r['kind'],r['n'])].append((r['comparisons']/refs[r['root']]-1)*100)
    return st.mean(st.mean(v) for v in by.values())
   ranking=sorted((score(k),k) for k in policies);choice=ranking[0][1];chosen=policies[choice]
   (P/'selected_policy.json').write_text(json.dumps(dict(name=choice,policy=asdict(chosen),ranking=ranking),indent=2));print('selected',choice,ranking[:4],flush=True)
 write('runs.csv',rows);write('roots.csv',roots)
 summary={'python':platform.python_version(),'n_runs':len(rows),'n_roots':len(roots),'selected':choice,'budget':{},'scores':{},'families':{}}
 for label in ('64-127','128-255','256-511','512+'):
  g=[x for x in budgets if x['bin']==label];summary['budget'][label]=dict(n=len(g),mean_gross=st.mean(x['gross'] for x in g),mean_pilot=st.mean(x['pilot'] for x in g),positive=sum(x['remaining']>0 for x in g)/len(g))
 for split in ('calibration','development_check'):
  rr=[r for r in rows if r['split']==split];ref={r['root']:r['comparisons'] for r in rr if r['policy']=='bm_split_end'};sel=choice if split=='calibration' else 'selected'
  for name in (sel,'disabled',*bases):
   g=[r for r in rr if r['policy']==name];by=defaultdict(list)
   for r in g:by[(r['kind'],r['n'])].append(100*(1-r['comparisons']/ref[r['root']]))
   summary['scores'][split+'/'+name]=dict(n=len(g),mean_gain=st.mean(st.mean(v) for v in by.values()),wins=sum(r['comparisons']<ref[r['root']] for r in g),ties=sum(r['comparisons']==ref[r['root']] for r in g),losses=sum(r['comparisons']>ref[r['root']] for r in g),probes=sum(r['probes'] for r in g),adapted=sum(r['adapted'] for r in g),expanded=sum(r['expanded'] for r in g),partitions=sum(r['partitions'] for r in g))
   if name==sel:
    for kind in sorted(set(r['kind'] for r in g)):summary['families'][split+'/'+kind]=st.mean(st.mean(v) for (k,n),v in by.items() if k==kind)
  assert all(r['comparisons']==ref[r['root']] for r in rr if r['policy']=='disabled')
 (P/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
