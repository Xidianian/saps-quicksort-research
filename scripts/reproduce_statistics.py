"""Read-only reproduction from archived raw observations; no new timing measurements."""
from pathlib import Path
import numpy as np,pandas as pd
R=Path(__file__).resolve().parents[1]
def read(p):return pd.read_csv(R/p)
# original primary and seed-block bootstrap
c=read('saps_step10_core/core_runs.csv');m=read('saps_step10_core/core_inputs.csv');assert len(c)==930 and len(m)==186
p=c.pivot(index='root',columns='algorithm',values='comparisons').join(m.set_index('root')[['kind','seed','deterministic']]);g=100*(1-p.saps_v4/p.bm_split_end);p['gain']=g
z=(p[~p.deterministic].pivot(index='seed',columns='kind',values='gain').sum(axis=1)+p[p.deterministic].gain.sum())/12
b=z.to_numpy()[np.random.default_rng(22001).integers(30,size=(10000,30))].mean(axis=1)
assert np.isclose(z.mean(),.027847408575471622);assert np.allclose(np.quantile(b,[.025,.975]),[-.03878733893170867,.08641930461158437]);print('PASS original primary',z.mean(),np.quantile(b,[.025,.975]))
# ablation and original stress
ab=read('saps_step11/ablation_runs.csv');st=read('saps_step12/stress_runs.csv');assert len(ab)==726 and len(st)==140
base=ab[ab.variant=='bm'].set_index('root');ab['saving']=100*(1-ab.comparisons/ab.root.map(base.comparisons));a=ab.groupby(['variant','kind']).saving.mean().groupby('variant').mean();old=read('saps_step22/ablation_recalculated.csv').set_index('variant');assert np.allclose(a,old.loc[a.index,'mean']);print('PASS ablation all',len(a),'variants')
# joint four-size runtime
blocks=[]; total=0; switches=0
for n in [1000,10000,100000,1000000]:
 pre='saps_step20_complete/'+('prior_' if n==10000 else str(n)+'/');m=read(pre+'manifest.csv');r=read(pre+'raw.csv');c=read(pre+'counts.csv');t=r[r.rep>=0];assert len(t)==7440 and len(c)==372 and r.correct.eq(1).all() and c.correct.eq(1).all();assert not t.duplicated(['id','algorithm','rep']).any() and t.groupby(['id','algorithm']).size().eq(10).all();total+=len(t);switches+=t.involuntary_switches.gt(0).sum();p=t.groupby(['id','algorithm']).ns.median().unstack().join(m.set_index('id'));p['gain']=100*(1-p[1]/p[0]);z=(p[p.deterministic==0].pivot(index='seed',columns='kind',values='gain').sum(axis=1)+p[p.deterministic==1].gain.sum())/12;blocks.append(z.to_numpy());print('PASS runtime size',n,z.mean())
B=np.array(blocks).T;boot=B[np.random.default_rng(32001).integers(0,30,(10000,30))].mean(axis=1);j=boot.mean(axis=1);assert np.isclose(B.mean(),-25.6052266653);assert np.allclose(np.quantile(j,[.025,.975]),[-25.9870438723,-25.2668905697]);assert total==29760 and switches==1333;print('PASS joint runtime',B.mean(),np.quantile(j,[.025,.975]),'switches',switches)
# extended workloads
m=read('saps_step21/manifest.csv');r=read('saps_step21/raw.csv');t=r[r.rep>=0];assert len(t)==7280 and r.correct.eq(1).all();p=t.groupby(['id','algorithm']).ns.median().unstack().join(m.set_index('id'));p['gain']=100*(1-p[1]/p[0]);g=p.groupby('group').gain.mean();old=read('saps_step22/step21_recalculated.csv').set_index('group');assert np.allclose(g,old.loc[g.index,'gain']);print('PASS extended workloads',g.to_dict())
# six timing sessions, equal-family weighting
m=read('saps_step22/diagnostic_manifest.csv');r=read('saps_step22/diagnostic_raw.csv');t=r[r.rep>=0];assert len(t)==5760 and r.correct.eq(1).all();p=t.groupby(['session','id','arm']).ns.median().unstack().join(m.set_index('id'),on='id');p['v4']=100*(1-p[1]/p[0]);p['forced']=100*(1-p[3]/p[0]);a=p.groupby(['session','kind'])[['v4','forced']].mean().groupby('session').mean();old=read('saps_step22/diagnostic_session_summary.csv').query('rule=="all"').set_index('session');assert np.allclose(a.v4,old.v4_vs_BM);assert np.allclose(a.forced,old.forced_vs_BM);print('PASS diagnostic sessions',a.mean().to_dict())
print('PASS: statistical smoke audit; not external replication')
