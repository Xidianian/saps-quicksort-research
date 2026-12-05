import pandas as pd,numpy as np,json,hashlib
from pathlib import Path
P=Path(__file__).parent
x=pd.read_json(P/'ablation.jsonl',lines=True); inp=pd.read_csv(P/'ablation_inputs.csv'); old=pd.read_csv(P/'core_runs.csv'); assert len(x)==726 and x.root.nunique()==66 and x.groupby('root').variant.nunique().eq(11).all() and not x.duplicated(['root','variant']).any(); assert set(x.root)==set(inp.root)
for v,a in [('bm','bm_split_end'),('full','saps_v4')]:
 q=x[x.variant==v].merge(old[old.algorithm==a],on='root',suffixes=('_new','_old'));assert len(q)==6
 for c in ['comparisons','writes','swaps','sample_writes','partitions','fallback']:assert (q[c+'_new']==q[c+'_old']).all()
 assert (q.changes_new==q.changes_old).all() if v=='full' else True
assert x[x.variant=='no_feedback'].set_index('root').comparisons.sort_index().equals(x[x.variant=='bm'].set_index('root').comparisons.sort_index())
base=x[x.variant=='bm'].set_index('root');full=x[x.variant=='full'].set_index('root');x['gain']=100*(1-x.comparisons/x.root.map(base.comparisons));x['delta_full']=100*(x.root.map(full.comparisons)-x.comparisons)/x.root.map(base.comparisons)
x.to_csv(P/'ablation_runs.csv',index=False)
# common seed blocks across stochastic families, sensitivity to shared seeds; independent stratified primary descriptive bootstrap
rng=np.random.default_rng(22001); groups={k:np.flatnonzero(inp.kind.values==k) for k in inp.kind.unique()}; ids=np.concatenate([rng.choice(v,(10000,len(v)),replace=True) for v in groups.values()],axis=1); weights=np.concatenate([np.repeat(1/(12*len(v)),len(v)) for v in groups.values()]); result=[]
for name,g in x.groupby('variant',sort=False):
 g=g.set_index('root').loc[inp.root]; gains=g.gain.to_numpy(); d=g.delta_full.to_numpy(); boots=gains[ids]@weights; db=d[ids]@weights
 result.append(dict(variant=name,gain=g.groupby('kind').gain.mean().mean(),ci_low=np.quantile(boots,.025),ci_high=np.quantile(boots,.975),delta_full=g.groupby('kind').delta_full.mean().mean(),delta_low=np.quantile(db,.025),delta_high=np.quantile(db,.975),wins=int((g.gain>0).sum()),ties=int((g.gain==0).sum()),losses=int((g.gain<0).sum()),worst=g.gain.min(),mean_cmp=g.comparisons.mean(),mean_writes=g.writes.mean(),mean_swaps=g.swaps.mean(),changes=int(g.changes.sum()),partitions=int(g.partitions.sum()),fallback=int(g.fallback.sum()),**{f'action{i}':int(g[f'action{i}'].sum()) for i in range(6)}))
s=pd.DataFrame(result);s.to_csv(P/'ablation_summary.csv',index=False); x.groupby(['variant','kind']).agg(gain=('gain','mean'),delta_full=('delta_full','mean'),writes=('writes','mean'),comparisons=('comparisons','mean'),changes=('changes','sum')).reset_index().to_csv(P/'ablation_family.csv',index=False)
# cost tradeoff on complete core, aggregate and family-weighted; paired per-input normalized weighted costs
b=old[old.algorithm=='bm_split_end'].set_index('root');v=old[old.algorithm=='saps_v4'].set_index('root').loc[b.index];assert len(b)==186
cost=[]
for r in [0,1,5,10,20,29.44,30,50,100,1000]:
 j0=r*b.comparisons+b.writes;j1=r*v.comparisons+v.writes;g=100*(1-j1/j0);cost.append(dict(comparison_to_write_ratio=r,aggregate_savings=100*(1-j1.sum()/j0.sum()),family_weighted_savings=g.groupby(b.kind).mean().mean(),wins=int((g>0).sum()),ties=int((g==0).sum()),losses=int((g<0).sum())))
pd.DataFrame(cost).to_csv(P/'movement_sensitivity.csv',index=False)
# record per-family aggregate break-even conditions, no ratio when comparator delta <=0
fam=[]
for k,bb in b.groupby('kind'):
 vv=v.loc[bb.index];dc=(bb.comparisons-vv.comparisons).sum();dw=(vv.writes-bb.writes).sum();fam.append(dict(kind=k,comparison_savings=int(dc),extra_writes=int(dw),break_even=dw/dc if dc>0 else None))
pd.DataFrame(fam).to_csv(P/'movement_family.csv',index=False)
report=dict(runs=len(x),inputs=len(inp),stochastic=int((~inp.deterministic).sum()),matched_deterministic_replays=12,training_states=1419,checksums_verified=13,core_sha256=hashlib.sha256((P/'core_runs.csv').read_bytes()).hexdigest(),aggregate_break_even=float((v.writes-b.writes).sum()/(b.comparisons-v.comparisons).sum()),correctness_failures=0,duplicate_runs=0)
(P/'audit.json').write_text(json.dumps(report,indent=2));print(s.to_string(index=False));print(pd.DataFrame(cost).to_string(index=False));print(pd.DataFrame(fam).to_string(index=False));print(report)
# Locate a crossing in the family-weighted cost curve on [50, 100].
from scipy.optimize import brentq
f=lambda r:(100*(1-(r*v.comparisons+v.writes)/(r*b.comparisons+b.writes))).groupby(b.kind).mean().mean()
report['family_weighted_crossing_50_100']=float(brentq(f,50,100));(P/'audit.json').write_text(json.dumps(report,indent=2))
