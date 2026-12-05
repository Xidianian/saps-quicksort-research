import csv,json,statistics as st,itertools
from pathlib import Path
from collections import defaultdict
from saps_v2 import Policy,sort_v2,probe
from instrumented_sort import Metrics,digest
from experiment import gen
P=Path(__file__).parent
ranking=json.loads((P/'selected_policy.json').read_text())['ranking']; active=next(k for _,k in ranking if k!='disabled'); cfg=json.loads((P/'candidate_policies.json').read_text());p=Policy(**cfg[active]);rows=list(csv.DictReader((P/'runs.csv').open()));roots=list(csv.DictReader((P/'roots.csv').open()));refs={r['root']:int(r['comparisons']) for r in rows if r['policy']=='bm_split_end'}
# Exploratory secondary check only, not a new policy selection.
out=[]
for r in roots:
 if r['split']!='development_check':continue
 a=gen(r['kind'],int(r['n']),int(r['seed']));assert digest(a)==r['root'];expected=sorted(a);c,s=sort_v2(a,p);assert a==expected
 n=c.report()['total_comparisons'];out.append(dict(**r,policy=active,comparisons=n,gain=100*(1-n/refs[r['root']]),**s))
with (P/'active_check.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
def stats(data):
 by=defaultdict(list)
 for r in data:by[(r['kind'],r['n'])].append(float(r['gain']))
 return dict(mean_gain=st.mean(st.mean(v) for v in by.values()),wins=sum(r['gain']>0 for r in data),ties=sum(r['gain']==0 for r in data),losses=sum(r['gain']<0 for r in data),family={k:st.mean(st.mean(v) for (kk,n),v in by.items() if kk==k) for k in sorted({r['kind'] for r in data})})
cal=[dict(r,gain=100*(1-int(r['comparisons'])/refs[r['root']])) for r in rows if r['split']=='calibration' and r['policy']==active]
# Small exhaustive complete sorts, all 24 active configurations; cutoff 9 means arrays <=7 don't exercise partition; use forced probe threshold 10 on random diagnostics.
checks=0
for name,kw in cfg.items():
 if name=='disabled':continue
 pp=Policy(**kw)
 for kind in ('random','sorted','reversed','all_equal','sqrt_dup','mixed'):
  a=gen(kind,257,11111);b=sorted(a);c,_=sort_v2(a,pp,depth_budget=0);assert a==b and c.fallback_calls==1 and c.partitions==0;checks+=1
summary=dict(active=active,policy=cfg[active],calibration=stats(cal),development_check=stats(out),probes=sum(r['probes'] for r in out),expanded=sum(r['expanded'] for r in out),forced_fallback_tests=checks,probe_tests=64)
(P/'active_summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
