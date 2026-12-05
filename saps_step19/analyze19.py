from pathlib import Path
import pandas as pd,numpy as np,json
from scipy.stats import spearmanr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
m=pd.read_csv(P/'main_manifest.csv');raw=pd.read_csv(P/'main_raw.csv');c=pd.read_csv(P/'operation_counts.csv');t=raw[raw.rep>=0].copy();names={0:'BM',1:'SAPS v4',2:'std::sort',3:'PDQsort'}
assert len(m)==186 and m.root.nunique()==186 and len(t)==7440 and len(raw)==8184 and raw.correct.all() and (raw.ns>0).all();assert len(c)==372 and c.correct.all() and (c.writes>=2*c.swaps).all();assert (t.groupby(['id','algorithm']).size()==10).all() and (t.groupby(['id','rep']).algorithm.nunique()==4).all() and (t.groupby(['id','rep']).order.nunique()==4).all();assert set(t.id)==set(m.id) and set(c.id)==set(m.id);assert (raw.cpu_before==0).all() and (raw.cpu_after==0).all()
med=t.groupby(['id','algorithm']).ns.median().unstack();med.columns=[names[k] for k in med.columns];p=m.set_index('id').join(med);g=100*(1-p['SAPS v4']/p.BM);p['saving_pct']=g
for k,v in names.items():
 p[f'{v}_ratio']=p[v]/p.BM
 q=t[t.algorithm==k].groupby('id').ns.quantile([.25,.75]).unstack();p[f'{v}_rel_iqr_pct']=100*(q[.75]-q[.25])/p[v]
for key in ['comparisons','writes','swaps','partitions','changes','fallback']:
 w=c.pivot(index='id',columns='algorithm',values=key);p[f'BM_{key}']=w[0];p[f'v4_{key}']=w[1]
 if key in ['comparisons','writes','swaps']:p[f'{key}_saving_pct']=100*(1-w[1]/w[0].replace(0,np.nan))
p.to_csv(P/'paired_medians.csv');fam=p.groupby('kind');fs=fam[['BM','SAPS v4','std::sort','PDQsort','saving_pct','comparisons_saving_pct','writes_saving_pct','swaps_saving_pct']].mean();fs.insert(0,'inputs',fam.size());fs['wins']=fam.saving_pct.apply(lambda x:(x>0).sum());fs['ties']=fam.saving_pct.apply(lambda x:(x==0).sum());fs['losses']=fam.saving_pct.apply(lambda x:(x<0).sum());fs.to_csv(P/'family_summary.csv')
# Joint seed blocks; fixed deterministic families. Seed-wise family-weighted statistic.
st=p[p.deterministic==0].pivot(index='seed',columns='kind',values='saving_pct');assert st.shape==(30,6) and not st.isna().any().any();det=p[p.deterministic==1].saving_pct.sum();z=(st.sum(axis=1).to_numpy()+det)/12;rng=np.random.default_rng(32001);indices=rng.integers(0,30,(10000,30));boot=z[indices].mean(axis=1);ci=np.quantile(boot,[.025,.975]);assert np.isclose(z.mean(),fs.saving_pct.mean());pd.DataFrame({'seed':st.index,'block_mean_saving_pct':z}).to_csv(P/'seed_blocks.csv',index=False);pd.DataFrame({'bootstrap_mean_saving_pct':boot}).to_csv(P/'bootstrap.csv',index=False)
# Marginal summary: per-input median time, not pooled timing repetitions.
summ=[]
for a in names.values():
 x=p[a];ratio=p[f'{a}_ratio'];summ.append(dict(algorithm=a,median_input_median_us=x.median()/1000,mean_input_median_us=x.mean()/1000,equal_family_mean_us=x.groupby(p.kind).mean().mean()/1000,median_ratio_vs_BM=ratio.median(),equal_family_mean_ratio=ratio.groupby(p.kind).mean().mean(),median_relative_IQR_pct=p[f'{a}_rel_iqr_pct'].median(),p95_relative_IQR_pct=p[f'{a}_rel_iqr_pct'].quantile(.95),wins_vs_BM=int((ratio<1).sum()),ties_vs_BM=int((ratio==1).sum()),losses_vs_BM=int((ratio>1).sum())))
pd.DataFrame(summ).to_csv(P/'algorithm_summary.csv',index=False)
cor=[]
for scope,d in [('all',p),('stochastic',p[p.deterministic==0])]:
 for k in ['comparisons_saving_pct','writes_saving_pct','swaps_saving_pct','v4_changes']:
  a=d[['saving_pct',k]].dropna();r=spearmanr(a.saving_pct,a[k]);cor.append(dict(scope=scope,metric=k,n=len(a),spearman_rho=r.statistic))
pd.DataFrame(cor).to_csv(P/'operation_relationships.csv',index=False)
res=dict(inputs=len(p),timed=len(t),warmups=len(raw)-len(t),counted=len(c),family_weighted_saving_pct=float(z.mean()),ci95=ci.tolist(),pooled_mean_saving_pct=float(g.mean()),median_paired_saving_pct=float(g.median()),wins=int((g>0).sum()),ties=int((g==0).sum()),losses=int((g<0).sum()),worst_saving_pct=float(g.min()),best_saving_pct=float(g.max()),worst_input=p.loc[g.idxmin(),['kind','seed','root']].to_dict(),best_input=p.loc[g.idxmax(),['kind','seed','root']].to_dict(),aggregate_changes_pct={k:float(100*(p[f'v4_{k}'].sum()/p[f'BM_{k}'].sum()-1)) for k in ['comparisons','writes','swaps']},nondefault_actions=int(p.v4_changes.sum()),involuntary_switches_timed=int(t.involuntary_switches.sum()),timed_rows_with_switches=int((t.involuntary_switches>0).sum()),voluntary_switches_timed=int(t.voluntary_switches.sum()),cpu_migrations=int((raw.cpu_before!=raw.cpu_after).sum()),timer_median_ns=float(np.median(np.loadtxt(P/'timer_overhead_ns.txt'))),timer_p99_ns=float(np.quantile(np.loadtxt(P/'timer_overhead_ns.txt'),.99)),fallbacks={a:int(p[f'{a}_fallback'].sum()) for a in ['BM','v4']})
(P/'summary.json').write_text(json.dumps(res,indent=2,default=lambda x:x.item()));print(json.dumps(res,indent=2,default=lambda x:x.item()));print(pd.DataFrame(summ).to_string(index=False));print(fs.to_string());print(pd.DataFrame(cor).to_string(index=False))
plt.rcParams.update({'font.family':'DejaVu Serif','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.18,'axes.axisbelow':True,'svg.fonttype':'none'})
navy='#194b80';orange='#b65a12';fig,ax=plt.subplots(1,2,figsize=(12,5.2),layout='constrained'); order=fs.sort_values('saving_pct').index; labels=[x.replace('_',' ') for x in order]; yy=np.arange(len(order)); ax[0].barh(yy,fs.loc[order,'saving_pct'],color=[navy if x>=0 else orange for x in fs.loc[order,'saving_pct']]);ax[0].set_yticks(yy,labels);ax[0].axvline(0,color='black',lw=.8);ax[0].set(xlabel='Mean paired runtime saving (%)',title='(a) SAPS v4 relative to BM by family');ax[1].boxplot([p[a]/1000 for a in names.values()],tick_labels=list(names.values()),showfliers=True,patch_artist=True,boxprops={'facecolor':'#dce9f5','edgecolor':navy},medianprops={'color':orange});ax[1].set_yscale('log');ax[1].set(ylabel='Per-input median sort time (µs, log scale)',title='(b) Native reference comparison');fig.savefig(P/'Runtime_by_family.png',dpi=600);fig.savefig(P/'Runtime_by_family.svg');plt.close(fig)
fig,ax=plt.subplots(1,2,figsize=(11,4.6),layout='constrained');ax[0].hist(g,bins=25,color=navy,edgecolor='white');ax[0].axvline(0,color='black',ls='--');ax[0].set(xlabel='Paired runtime saving (%)',ylabel='Matched inputs',title='(a) Individual-input runtime savings');ax[1].scatter(p.comparisons_saving_pct,p.saving_pct,s=18,alpha=.65,color=navy,label='Matched input');ax[1].axhline(0,color='black',lw=.7,ls='--');ax[1].axvline(0,color='black',lw=.7,ls='--');ax[1].set(xlabel='Logical comparison saving (%)',ylabel='Runtime saving (%)',title='(b) Comparison savings versus runtime');fig.savefig(P/'Runtime_tail_and_operations.png',dpi=600);fig.savefig(P/'Runtime_tail_and_operations.svg');plt.close(fig)
