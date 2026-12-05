import json,csv,statistics as st
from collections import defaultdict
from research import *
summary=json.loads((P/'summary.json').read_text());trees=json.loads((P/'trees.json').read_text());rank=summary['calibration']['ranking'];active=next(k for k,v in rank if k.startswith('feedback') and v['changed']>0);threshold=int(active.split('_')[-2]);margin=float(active.split('_')[-1]);rows=[];groups=defaultdict(list)
for r in csv.DictReader((P/'calibration_roots.csv').open()):
 if r['split']!='development':continue
 a=gen(r['kind'],int(r['n']),int(r['seed']));assert digest(a)==r['root'];b=a.copy();ref=sort_extended(b,'bm_split_end');b=a.copy();c,s=sort_v3(b,trees['feedback'],threshold,margin);assert b==sorted(a);g=100*(1-C(c)/C(ref));groups[(r['kind'],r['n'])].append(g);rows.append(dict(**r,policy=active,comparisons=C(c),reference=C(ref),gain=g,changed=s['changed']))
write('active_check.csv',rows)
checks=0
for t in trees.values():
 for k in TRAIN+HOLD:
  for n in (0,1,25,127,512):
   a=gen(k,n,16101) if n else [];b=a.copy();c,s=sort_v3(b,t,64,0.,depth_budget=0);assert b==sorted(a);assert c.partitions==0 and c.fallback_calls==int(n>24);checks+=1
# Cross-split fingerprints, count action labels, verify metadata
ss=list(csv.DictReader((P/'snapshots.csv').open()));aa=list(csv.DictReader((P/'actions.csv').open()));assert len({r['case'] for r in ss})==len(ss);assert set(Counter(r['case'] for r in aa).values())=={6};assert {r['case'] for r in ss}=={r['case'] for r in aa};group=defaultdict(set)
for r in ss:group[r['root']].add(r['split'])
assert all(len(v)==1 for v in group.values())
res=dict(active=active,calibration=next(v for k,v in rank if k==active),development=dict(gain=st.mean(st.mean(v) for v in groups.values()),n=len(rows),changed=sum(r['changed'] for r in rows),wins=sum(r['gain']>0 for r in rows),ties=sum(r['gain']==0 for r in rows),losses=sum(r['gain']<0 for r in rows),families={k:st.mean(r['gain'] for r in rows if r['kind']==k) for k in sorted({r['kind'] for r in rows})}),forced_budget_checks=checks,integrity='pass')
(P/'audit.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
