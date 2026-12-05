from pathlib import Path
import pandas as pd,numpy as np,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
names=['BM','SAPS v4','std::sort','PDQsort']; parts=[]; sums=[]; algs=[]; fams=[]; blocks=[]
for n in [1000,10000,100000,1000000]:
 f=P/str(n)
 if n==10000: m=pd.read_csv(P/'prior_manifest.csv');r=pd.read_csv(P/'prior_raw.csv');c=pd.read_csv(P/'prior_counts.csv')
 elif (f/'counts.csv').exists(): m=pd.read_csv(f/'manifest.csv');r=pd.read_csv(f/'raw.csv');c=pd.read_csv(f/'counts.csv');s=json.loads((f/'schedule.json').read_text());expected=[(i,rep,j,a) for i in s['order'] for rep,aa in zip(range(-1,10),s['algorithms'][str(i)]) for j,a in enumerate(aa)];assert list(r[['id','rep','order','algorithm']].itertuples(index=False,name=None))==expected
 else:continue
 assert len(m)==186 and m.root.nunique()==186 and (m.n==n).all() and len(r)==8184 and len(c)==372 and r.correct.all() and c.correct.all() and (r.ns>0).all() and (c.writes>=2*c.swaps).all() and (c.depth<=2*(n.bit_length()-1)+2).all() and (r.cpu_before==0).all() and (r.cpu_after==0).all()
 t=r[r.rep>=0];assert len(t)==7440 and (t.groupby(['id','algorithm']).size()==10).all() and (r.groupby(['id','rep']).algorithm.nunique()==4).all() and not c.duplicated(['id','algorithm']).any()
 med=t.groupby(['id','algorithm']).ns.median().unstack();med.columns=names;p=m.set_index('id').join(med);p['saving_pct']=100*(1-p['SAPS v4']/p.BM)
 for i,a in enumerate(names):
  q=t[t.algorithm==i].groupby('id').ns.quantile([.25,.75]).unstack();p[a+'_rel_iqr_pct']=100*(q[.75]-q[.25])/p[a];algs.append(dict(n=n,algorithm=a,median_us=p[a].median()/1000,mean_us=p[a].mean()/1000,median_ratio=(p[a]/p.BM).median(),median_rel_iqr=p[a+'_rel_iqr_pct'].median(),p95_rel_iqr=p[a+'_rel_iqr_pct'].quantile(.95)))
 for key in ['comparisons','writes','swaps','partitions','changes','fallback','depth']:
  w=c.pivot(index='id',columns='algorithm',values=key);p['BM_'+key]=w[0];p['v4_'+key]=w[1]
  if key in ['comparisons','writes','swaps']:p[key+'_saving_pct']=100*(1-w[1]/w[0].replace(0,np.nan))
 g=p.groupby('kind').agg(inputs=('saving_pct','size'),saving_pct=('saving_pct','mean'),comparison_saving=('comparisons_saving_pct','mean'),BM_us=('BM','mean'),v4_us=('SAPS v4','mean')).reset_index();g['n']=n;fams.append(g)
 st=p[p.deterministic==0].pivot(index='seed',columns='kind',values='saving_pct');assert st.shape==(30,6);z=(st.sum(axis=1)+p[p.deterministic==1].saving_pct.sum())/12;blocks.append(z.rename(n));assert np.isclose(z.mean(),g.saving_pct.mean());idx=np.random.default_rng(32001).integers(0,30,(10000,30));ci=np.quantile(z.to_numpy()[idx].mean(axis=1),[.025,.975]);sums.append(dict(n=n,inputs=len(p),timed=len(t),warmups=len(r)-len(t),counted=len(c),family_runtime_saving=z.mean(),ci_low=ci[0],ci_high=ci[1],median_paired_saving=p.saving_pct.median(),wins=int((p.saving_pct>0).sum()),ties=int((p.saving_pct==0).sum()),losses=int((p.saving_pct<0).sum()),worst_saving=p.saving_pct.min(),family_comparison_saving=p.groupby('kind').comparisons_saving_pct.mean().mean(),**{key+'_change':100*(p['v4_'+key].sum()/p['BM_'+key].sum()-1) for key in ['comparisons','writes','swaps']},changes=int(p.v4_changes.sum()),BM_depth=int(p.BM_depth.max()),v4_depth=int(p.v4_depth.max()),depth_budget=2*(n.bit_length()-1)+2,BM_fallback=int(p.BM_fallback.sum()),v4_fallback=int(p.v4_fallback.sum()),switch_rows=int((t.involuntary_switches>0).sum()),historical_overlap=int(m.historical_overlap.sum())))
 parts.append(p.reset_index())
a=pd.DataFrame(algs);s=pd.DataFrame(sums);f=pd.concat(fams);p=pd.concat(parts);b=pd.concat(blocks,axis=1);idx=np.random.default_rng(32001).integers(0,30,(10000,30));joint=b.to_numpy()[idx].mean(axis=1);j=joint.mean(axis=1);joint_result={'sizes':list(map(int,b.columns)),'family_size_mean':float(b.to_numpy().mean()),'ci95':np.quantile(j,[.025,.975]).tolist(),'contrast_100000_minus_1000':float((b[100000]-b[1000]).mean()),'contrast_ci95':np.quantile(joint[:,list(b.columns).index(100000)]-joint[:,list(b.columns).index(1000)],[.025,.975]).tolist()};(P/'joint_summary.json').write_text(json.dumps(joint_result,indent=2));pd.DataFrame(joint,columns=b.columns).assign(joint_mean=j).to_csv(P/'bootstrap.csv',index=False)
for name,d in [('size_summary',s),('algorithm_summary',a),('family_size_summary',f),('paired_medians',p),('seed_blocks',b.reset_index())]:d.to_csv(P/(name+'.csv'),index=False)
print(s.to_string(index=False));print(a.to_string(index=False));print(joint_result)
plt.rcParams.update({'font.family':'DejaVu Serif','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.2,'axes.axisbelow':True,'svg.fonttype':'none'});fig,ax=plt.subplots(1,2,figsize=(10,4.4),layout='constrained');colors=['#194b80','#b65a12','#777777','#468568']
for name,color in zip(names,colors):q=a[a.algorithm==name];ax[0].plot(q.n,q.median_us,'o-',label=name,color=color)
ax[0].set(xscale='log',yscale='log',xlabel='Array size',ylabel='Median per-input median time (µs)',title='(a) Native runtime scaling');ax[0].legend(frameon=False);ax[1].errorbar(s.n,s.family_runtime_saving,yerr=[s.family_runtime_saving-s.ci_low,s.ci_high-s.family_runtime_saving],fmt='o-',capsize=4,color=colors[1]);ax[1].axhline(0,color='black',ls='--',lw=.8);ax[1].set(xscale='log',xlabel='Array size',ylabel='Family-weighted runtime saving (%)',title='(b) Paired savings vs BM');fig.savefig(P/'Scalability_runtime.png',dpi=600);fig.savefig(P/'Scalability_runtime.svg');plt.close(fig)
fig,ax=plt.subplots(1,2,figsize=(10,4.4),layout='constrained');x=np.arange(len(s));w=.23
for i,key in enumerate(['comparisons','writes','swaps']):ax[0].bar(x+(i-1)*w,s[key+'_change'],w,label=key.capitalize(),color=colors[i]);ax[0].set_xticks(x,[f'{n:,}' for n in s.n]);ax[0].axhline(0,color='black',lw=.8)
ax[0].set(xlabel='Array size',ylabel='Aggregate operation change (%)',title='(a) Operation-count trade-offs');ax[0].legend(frameon=False)
for key,col in [('BM_depth',colors[0]),('v4_depth',colors[1]),('depth_budget',colors[2])]:ax[1].plot(s.n,s[key],'o-',label=key.replace('_',' '),color=col)
ax[1].set(xscale='log',xlabel='Array size',ylabel='Maximum observed partition depth',title='(b) Depth protection');ax[1].legend(frameon=False);fig.savefig(P/'Scalability_operations.png',dpi=600);fig.savefig(P/'Scalability_operations.svg');plt.close(fig)
