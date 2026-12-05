import numpy as np,pandas as pd,json,hashlib
from pathlib import Path
from scipy.stats import t
P=Path(__file__).resolve().parent
assert all(hashlib.sha256((P/f).read_bytes()).hexdigest()==h for f,h in json.loads((P/'SHA256SUMS.json').read_text()).items())
assert hashlib.sha256((P/'protocol.md').read_bytes()).hexdigest()==(P/'protocol.sha256').read_text().split()[0]
d=pd.read_csv(P/'core_runs.csv'); r=pd.read_csv(P/'core_inputs.csv'); a=pd.read_csv(P/'ablation_runs.csv'); s=pd.read_csv(P/'stress_runs.csv'); assert len(d)==930 and len(a)==726 and len(s)==140
assert d.status.eq('ok').all() and not d.duplicated(['root','algorithm']).any() and d.groupby('root').size().eq(5).all(); assert not a.duplicated(['root','variant']).any() and a.groupby('root').size().eq(11).all(); assert s.groupby('root').size().eq(2).all() and s.root.nunique()==70
assert d.merge(r,on=['root','kind','seed','n']).shape[0]==930
assert (s.writes>=2*s.swaps).all(); assert (s[s.algorithm=='v4'].depth < 2*np.floor(np.log2(s[s.algorithm=='v4'].n))+2).all()
p=d.pivot(index=['root','kind','seed'],columns='algorithm',values='comparisons').reset_index().merge(r[['root','deterministic']],on='root'); names=['saps_v1_corrected','saps_v2_p23','saps_v3_active','saps_v4']; rng=np.random.default_rng(22001); idx=rng.integers(30,size=(10000,30)); results=[]; blocks=[]
for name in names:
 p['gain']=100*(1-p[name]/p.bm_split_end); st=p[~p.deterministic].pivot(index='seed',columns='kind',values='gain'); assert st.shape==(30,6) and st.notna().all().all(); det=p[p.deterministic].gain.sum(); z=(st.sum(axis=1)+det)/12; mu=z.mean(); se=z.std(ddof=1)/np.sqrt(30); boot=z.to_numpy()[idx].mean(axis=1); lo,hi=np.quantile(boot,[.025,.975]); l90,u90=np.quantile(boot,[.05,.95]); result=dict(algorithm=name,mean=mu,se=se,ci95_low=lo,ci95_high=hi,bootstrap90_low=l90,bootstrap90_high=u90,t90_low=mu-t.ppf(.95,29)*se,t90_high=mu+t.ppf(.95,29)*se)
 if name=='saps_v4':
  result.update(t_lower=(mu+1)/se,p_lower=t.sf((mu+1)/se,29),t_upper=(mu-1)/se,p_upper=t.cdf((mu-1)/se,29))
 results.append(result); blocks.extend(dict(algorithm=name,seed=int(i),block_gain=v) for i,v in z.items())
pd.DataFrame(results).to_csv(P/'block_statistics.csv',index=False);pd.DataFrame(blocks).to_csv(P/'seed_blocks.csv',index=False)
print(pd.DataFrame(results).to_string(index=False))
# tail risk of negative gains, all matched arrays (descriptive)
p['gain']=100*(1-p.saps_v4/p.bm_split_end); p['dataset']='step10'; q=a.pivot(index=['root','kind','seed'],columns='variant',values='comparisons').reset_index();q['gain']=100*(1-q.full/q.bm);q['dataset']='step11'; tail=pd.concat([p[['dataset','root','kind','seed','gain']],q[['dataset','root','kind','seed','gain']]],ignore_index=True);tail['deterioration']=-tail.gain;tail.to_csv(P/'tail_pairs.csv',index=False)
rows=[]
for (ds,kind),g in tail.groupby(['dataset','kind']):
 w=g.loc[g.gain.idxmin()]; rows.append(dict(dataset=ds,kind=kind,n=len(g),mean_gain=g.gain.mean(),losses=int((g.gain<0).sum()),worst_loss=max(0,-w.gain),worst_seed=int(w.seed),root=w.root))
pd.DataFrame(rows).to_csv(P/'tail_family.csv',index=False);print(pd.DataFrame(rows).to_string(index=False))
for ds,g in tail.groupby('dataset'):
 print(ds,'worst',g.nsmallest(5,'gain').to_string(index=False),'q95 loss',g.deterioration.quantile(.95),'losses',sum(g.gain<0),'loss>1',sum(g.gain<-1),'loss>5',sum(g.gain<-5))
w=s.pivot(index=['root','kind','seed','n'],columns='algorithm',values='comparisons').reset_index();w['gain']=100*(1-w.v4/w.bm);v=s[s.algorithm=='v4'];w=w.merge(v[['root','root_e','root_c','changes','fallback','depth','action1','action4']],on='root');w.to_csv(P/'stress_pairs.csv',index=False);summary=w.groupby(['n','kind']).agg(mean_gain=('gain','mean'),min_gain=('gain','min'),max_gain=('gain','max'),e=('root_e','mean'),c_min=('root_c','min'),c_max=('root_c','max'),actions=('changes','sum'),fallback=('fallback','sum'),max_depth=('depth','max')).reset_index();summary.to_csv(P/'stress_summary.csv',index=False);print(summary.to_string(index=False));print('stress max loss',w.nsmallest(1,'gain').to_string(index=False));print('depth/fallback',s.groupby(['n','algorithm'])[['depth','fallback']].agg({'depth':'max','fallback':'sum'}));print('stress outcomes',sum(w.gain>0),sum(w.gain==0),sum(w.gain<0));print('overlap',len(set(p.root)&set(q.root)),len(set(w.root)&(set(p.root)|set(q.root))))
