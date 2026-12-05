from pathlib import Path
import json, hashlib
import pandas as pd
import numpy as np
from scipy.stats import wilcoxon,rankdata
P=Path(__file__).resolve().parent
CORE=['saps_v1_corrected','saps_v2_p23','saps_v3_active','saps_v4','bm_split_end']
assert all(hashlib.sha256((P/f).read_bytes()).hexdigest()==h for f,h in json.loads((P/'SHA256SUMS.json').read_text()).items())
old=pd.read_csv(P/'runs.csv'); new=pd.read_json(P/'extension.jsonl',lines=True); roots=pd.read_csv(P/'core_inputs.csv'); allruns=pd.concat([old,new],ignore_index=True); d=allruns[(allruns.n==10000)&allruns.algorithm.isin(CORE)].copy()
assert len(new)==810 and len(d)==930 and len(roots)==186 and not d.duplicated(['root','algorithm']).any() and d.status.eq('ok').all() and set(d.root)==set(roots.root)
assert d.groupby('root').algorithm.nunique().eq(5).all() and d.groupby('root').kind.nunique().eq(1).all() and d.groupby('root').seed.nunique().eq(1).all() and d.comparisons.gt(0).all() and (d.writes>=2*d.swaps).all()
assert roots.groupby('kind').size().sort_values().tolist()==[1]*6+[30]*6
assert d.merge(roots,on=['root','kind','n','seed']).shape[0]==930
p=d.pivot(index='root',columns='algorithm',values='comparisons').join(roots.set_index('root')[['kind','seed','deterministic']]); rng=np.random.default_rng(22001); boot=np.zeros((10000,4)); ss=[]; fam=[]; pairs=[]
for kind,g in p.groupby('kind',sort=True):
 vals=100*(1-g[CORE[:4]].to_numpy()/g[['bm_split_end']].to_numpy()); idx=rng.integers(len(g),size=(10000,len(g))) if len(g)>1 else np.zeros((10000,1),dtype=int);boot+=vals[idx].mean(axis=1)/12
 for j,a in enumerate(CORE[:4]):
  v=vals[:,j];fam.append(dict(kind=kind,algorithm=a,n=len(v),mean_savings=v.mean(),min_savings=v.min(),max_savings=v.max(),wins=int((v>0).sum()),ties=int((v==0).sum()),losses=int((v<0).sum())))
  for root,seed,det,val in zip(g.index,g.seed,g.deterministic,v):pairs.append(dict(root=root,seed=seed,kind=kind,deterministic=det,algorithm=a,savings=val))
for j,a in enumerate(CORE[:4]):
 v=100*(1-p[a]/p.bm_split_end); delta=p.loc[~p.deterministic,'bm_split_end']-p.loc[~p.deterministic,a]; nz=delta[delta!=0]; ranks=rankdata(abs(nz)); rbc=float((ranks[nz>0].sum()-ranks[nz<0].sum())/ranks.sum()) if len(nz) else 0.; test=wilcoxon(delta,zero_method='wilcox',alternative='two-sided',method='approx') if len(nz) else None
 ss.append(dict(algorithm=a,family_weighted_savings=float(v.groupby(p.kind).mean().mean()),ci_low=float(np.quantile(boot[:,j],.025)),ci_high=float(np.quantile(boot[:,j],.975)),stochastic_mean=float(v[~p.deterministic].mean()),mean_comparisons=float(p[a].mean()),ratio_of_sums_savings=float(100*(1-p[a].sum()/p.bm_split_end.sum())),wins=int((v>0).sum()),ties=int((v==0).sum()),losses=int((v<0).sum()),worst_deterioration=float(max(0,-v.min())),best_savings=float(v.max()),wilcoxon_W=float(test.statistic) if test else 0,p_raw=float(test.pvalue) if test else 1,rank_biserial=rbc,stochastic_nonzero=int(len(nz)),stochastic_zeros=int(len(delta)-len(nz))))
order=sorted(range(4),key=lambda j:ss[j]['p_raw']); prev=0
for rank,j in enumerate(order):
 prev=max(prev,min(1,(4-rank)*ss[j]['p_raw']));ss[j]['p_holm']=prev
s=pd.DataFrame(ss); s.to_csv(P/'core_statistics.csv',index=False);pd.DataFrame(fam).to_csv(P/'core_family.csv',index=False);pd.DataFrame(pairs).to_csv(P/'core_pairs.csv',index=False);d.to_csv(P/'core_runs.csv',index=False);allruns.to_csv(P/'consolidated_runs.csv',index=False)
movement=d.groupby('algorithm')[['comparisons','writes','swaps','sample_writes','fallback','changes']].mean();movement.to_csv(P/'core_movement.csv'); print(s.to_string(index=False));print(pd.DataFrame(fam).pivot(index='kind',columns='algorithm',values='mean_savings').to_string());print(movement.to_string()); print('all records',len(allruns))
audit=dict(core_runs=len(d),new_runs=len(new),prior_core_runs=len(d)-len(new),unique_inputs=len(roots),stochastic_inputs=int((~roots.deterministic).sum()),deterministic_inputs=int(roots.deterministic.sum()),all_ok=bool(d.status.eq('ok').all()),duplicate_run_keys=int(d.duplicated(['root','algorithm']).sum()),frozen_hashes_verified=True,bootstrap_reps=10000,bootstrap_seed=22001,reference_mean_comparisons=float(p.bm_split_end.mean()),consolidated_runs=len(allruns));(P/'core_audit.json').write_text(json.dumps(audit,indent=2))
