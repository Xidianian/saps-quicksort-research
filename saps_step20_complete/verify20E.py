"""Audit the completed million-element dataset and joint inference.
Run with --inputs when the materialized text arrays are present.
"""
from pathlib import Path
import hashlib, json, sys
import numpy as np
import pandas as pd
P=Path(__file__).resolve().parent; F=P/'1000000'
for file,base in [('pre_run_sha256.txt',P),('continuation_sha256.txt',P),('manifest_sha256.txt',F)]:
 for line in (base/file).read_text().splitlines():
  expected,name=line.split(); assert hashlib.sha256((base/name).read_bytes()).hexdigest()==expected,(file,name)
m=pd.read_csv(F/'manifest.csv'); prep=pd.read_csv(F/'preparation.csv'); r=pd.read_csv(F/'raw.csv'); c=pd.read_csv(F/'counts.csv'); sch=json.loads((F/'schedule.json').read_text())
assert len(m)==186 and set(m.id)==set(range(186)) and m.root.nunique()==186 and (m.n==1000000).all()
assert m[m.deterministic==0].groupby('kind').seed.apply(lambda x: set(x)==set(range(30001,30031))).all()
assert len(m[m.deterministic==1])==6 and (m.historical_overlap==0).all()
assert len(prep)==186 and prep.id.tolist()==sch['order']; assert prep.sort_values('id').root.tolist()==m.sort_values('id').root.tolist()
expected=[(i,rep,j,a) for i in sch['order'] for rep,aa in zip(range(-1,10),sch['algorithms'][str(i)]) for j,a in enumerate(aa)]
assert list(r[['id','rep','order','algorithm']].itertuples(index=False,name=None))==expected
assert len(r)==8184 and r.correct.eq(1).all() and r.ns.gt(0).all() and r.cpu_before.eq(0).all() and r.cpu_after.eq(0).all()
assert list(c[['id','algorithm']].itertuples(index=False,name=None))==[(i,a) for i in sch['order'] for a in (0,1)]
assert len(c)==372 and c.correct.eq(1).all() and (c.writes>=2*c.swaps).all() and c.depth.le(40).all() and c.fallback.eq(0).all()
input_verified=None
if '--inputs' in sys.argv:
 for row in m.itertuples():
  b=(F/'inputs'/f'{row.id}.txt').read_bytes().rstrip(b'\n'); assert b.count(b' ')+1==row.n
  assert hashlib.sha256(b'['+b.replace(b' ',b',')+b']').hexdigest()==row.root,row.id
 input_verified=186
b=pd.read_csv(P/'seed_blocks.csv').set_index('seed'); assert b.shape==(30,4) and list(b.columns)==['1000','10000','100000','1000000']
idx=np.random.default_rng(32001).integers(0,30,(10000,30)); reps=b.to_numpy()[idx].mean(axis=1)
contrasts=[]
for i,j in [(0,1),(0,2),(0,3),(2,3)]:
 d=b.iloc[:,j]-b.iloc[:,i]; lo,hi=np.quantile(reps[:,j]-reps[:,i],[.025,.975]); contrasts.append(dict(size_from=int(b.columns[i]),size_to=int(b.columns[j]),difference_pp=d.mean(),ci_low=lo,ci_high=hi))
pd.DataFrame(contrasts).to_csv(P/'size_contrasts.csv',index=False)
out=dict(manifest_inputs=186,prepared_input_fingerprints_verified=input_verified,measured_sorts=int(r.rep.ge(0).sum()),warmups=int(r.rep.eq(-1).sum()),instrumented_sorts=len(c),correctness_failures=0,depth_violations=0,natural_fallbacks=int(c.fallback.sum()),cpu_migrations=0,involuntary_switch_timed_rows=int((r[r.rep>=0].involuntary_switches>0).sum()),counted_schedule_match=True,timing_schedule_match=True,contrasts=contrasts)
(P/'acceptance20E.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out,indent=2))
