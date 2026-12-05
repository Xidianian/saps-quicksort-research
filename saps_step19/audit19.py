"""Verify retained benchmark inputs, fingerprints, execution schedules and correctness."""
import json,sys,hashlib
from pathlib import Path
import pandas as pd
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'frozen'))
from instrumented_sort import digest
from experiment import gen
checks={}
for name in ('pilot','main'):
 m=pd.read_csv(P/f'{name}_manifest.csv').set_index('id');raw=pd.read_csv(P/f'{name}_raw.csv');schedule=[];seen=set()
 with (P/f'{name}_input.txt').open() as f:
  while (line:=f.readline()):
   i,n=map(int,line.split());a=list(map(int,f.readline().split()));r=m.loc[i];assert n==len(a)==r.n and r.root==digest(a) and a==gen(r.kind,int(n),int(r.seed));assert i not in seen;seen.add(i)
   for rep in range(-1,10):
    alg=list(map(int,f.readline().split()));assert sorted(alg)==list(range(4));schedule.extend((i,rep,j,k) for j,k in enumerate(alg))
 assert len(seen)==len(m) and schedule==list(raw[['id','rep','order','algorithm']].itertuples(index=False,name=None));assert raw.correct.all() and (raw.ns>0).all();assert len(raw)==len(m)*44
 checks[name]={'inputs':len(m),'fingerprints_and_generator_match':len(seen),'rows_with_matching_schedule':len(schedule),'all_correct':True,'historical_overlap':int(m.historical_overlap.sum())}
 assert m.root.nunique()==len(m)
m=pd.read_csv(P/'main_manifest.csv');p=pd.read_csv(P/'pilot_manifest.csv');assert not set(m.root)&set(p.root);assert len(m)==186 and len(p)==6;assert not m.loc[m.deterministic==0,'historical_overlap'].any();assert m.loc[m.deterministic==1,'historical_overlap'].sum()==6
c=pd.read_csv(P/'operation_counts.csv');assert len(c)==372 and c.correct.all() and (c.writes>=2*c.swaps).all() and not c.duplicated(['id','algorithm']).any() and set(c.id)==set(m.id)
x=pd.read_csv(P/'paired_medians.csv');assert len(x)==186;checks['counts']={'rows':len(c),'correct':int(c.correct.sum())};checks['diagnostics']={'equal_family_comparison_saving_pct':float(x.groupby('kind').comparisons_saving_pct.mean().mean()),'zero_nondefault_actions_inputs':int((x.v4_changes==0).sum()),'median_runtime_savings_no_nondefault_actions_pct':float(x.loc[x.v4_changes==0,'saving_pct'].median()),'nonzero_nondefault_actions_inputs':int((x.v4_changes>0).sum()),'median_runtime_savings_with_nondefault_actions_pct':float(x.loc[x.v4_changes>0,'saving_pct'].median()),'relative_IQR_above_50pct_inputs':{a:int((x[a+'_rel_iqr_pct']>50).sum()) for a in ('BM','SAPS v4','std::sort','PDQsort')}}
(P/'audit.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks,indent=2))
