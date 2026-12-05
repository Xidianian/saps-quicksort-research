from pathlib import Path
import pandas as pd,numpy as np,hashlib,zipfile,json,shutil,sys
from scipy.optimize import brentq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent; B=P.parent;sha=lambda b:hashlib.sha256(b).hexdigest()
# Additional checksum conventions missed by the slash-only initial ZIP listing.
checks={}
for name in ['SAPS_step18_native_verification.zip','SAPS_step21_workloads_adversarial.zip']:
 with zipfile.ZipFile(B/name) as z:
  for f in z.namelist():
   if f.endswith('package_sha256.json'):
    p=f.rsplit('/',1)[0]+'/' if '/' in f else ''; rows=json.loads(z.read(f));assert all(sha(z.read(p+k))==v for k,v in rows.items());checks[name]=len(rows)
   if f.endswith('SHA256SUMS.txt'):
    p=f.rsplit('/',1)[0]+'/' if '/' in f else ''; rows=[x.split(maxsplit=1) for x in z.read(f).decode().splitlines()];assert all(sha(z.read(p+k.strip()))==v for v,k in rows);checks[name]=len(rows)
# Check frozen Python source against step 09 reference; current copied source hashes.
ref=B/'saps_step16/recovered/saps_step09'; hashes=json.loads((ref/'SHA256SUMS.json').read_text());assert all(sha((ref/k).read_bytes())==v for k,v in hashes.items());assert all(sha(f.read_bytes())==sha((ref/'frozen'/f.name).read_bytes()) for f in (P/'frozen').iterdir() if f.is_file()); assert sha((P/'frozen_native18.cpp').read_bytes())==json.loads((B/'saps_step18/package_sha256.json').read_text())['native18.cpp']
# Verify diagnostic counting vs archived native counts and actual randomized schedule.
c=pd.read_csv(P/'diagnostic_counts.csv'); old=pd.read_csv(B/'saps_step19/operation_counts.csv').rename(columns={'algorithm':'arm','sample_writes':'sample','partitions':'parts'});cols=['comparisons','writes','swaps','sample','parts','fallback','changes','depth'];j=c[c.arm.isin([0,1])].merge(old,on=['id','arm'],suffixes=('_new','_old'));assert len(j)==48 and all(j[x+'_new'].eq(j[x+'_old']).all() for x in cols)
r=pd.read_csv(P/'diagnostic_raw.csv');s=json.loads((P/'diagnostic_schedule.json').read_text());expected=[(int(k),i,rep,j,a) for k,v in s.items() for i in v['order'] for rep,arm in enumerate(v['arms'][str(i)],-1) for j,a in enumerate(arm)];assert list(r[['session','id','rep','order','arm']].itertuples(index=False,name=None))==expected
# Recompute ablation CI from exact manifest order and tail frequencies, break-even ratios.
ab=pd.read_csv(B/'saps_step11/ablation_runs.csv');m=pd.read_csv(B/'saps_step11/ablation_inputs.csv');rng=np.random.default_rng(22001); groups=[np.flatnonzero(m.kind.values==k) for k in m.kind.unique()];ids=np.concatenate([rng.choice(v,(10000,len(v)),replace=True) for v in groups],axis=1);weights=np.concatenate([np.repeat(1/(12*len(v)),len(v)) for v in groups]);base=ab[ab.variant=='bm'].set_index('root');full=ab[ab.variant=='full'].set_index('root');rows=[]
for name,x in ab.groupby('variant'):
 x=x.set_index('root').loc[m.root];g=100*(1-x.comparisons/base.loc[m.root].comparisons);delta=100*(full.loc[m.root].comparisons-x.comparisons)/base.loc[m.root].comparisons;ci=np.quantile(g.to_numpy()[ids]@weights,[.025,.975]);dc=np.quantile(delta.to_numpy()[ids]@weights,[.025,.975]);rows.append(dict(variant=name,mean=g.groupby(x.kind).mean().mean(),ci_low=ci[0],ci_high=ci[1],delta_low=dc[0],delta_high=dc[1]))
a=pd.DataFrame(rows);o=pd.read_csv(B/'saps_step11/ablation_summary.csv').set_index('variant');assert np.allclose(a[['ci_low','ci_high','delta_low','delta_high']],o.loc[a.variant,['ci_low','ci_high','delta_low','delta_high']]);a.to_csv(P/'ablation_intervals.csv',index=False)
d=pd.read_csv(B/'saps_step10_core/core_runs.csv');b=d[d.algorithm=='bm_split_end'].set_index('root');v=d[d.algorithm=='saps_v4'].set_index('root').loc[b.index];g=100*(1-v.comparisons/b.comparisons);f=lambda r:(100*(1-(r*v.comparisons+v.writes)/(r*b.comparisons+b.writes))).groupby(b.kind).mean().mean();cross={'aggregate':float((v.writes-b.writes).sum()/(b.comparisons-v.comparisons).sum()),'family':brentq(f,50,100)}
tail=[]
for name,x in [('primary',g),('ablation',100*(1-full.comparisons/base.loc[full.index].comparisons))]:tail.append(dict(dataset=name,n=len(x),losses=int((x<0).sum()),above1=int((x<-1).sum()),above5=int((x<-5).sum()),worst=float(-x.min())))
pd.DataFrame(tail).to_csv(P/'tail_recalculated.csv',index=False)
# Leave-one-block diagnostics from independently reproduced block means, descriptive.
bs=pd.read_csv(B/'saps_step20_complete/seed_blocks.csv').drop(columns='seed');loo=pd.DataFrame([bs.drop(index=i).mean() for i in bs.index]);loo['joint']=loo.mean(axis=1);loo.to_csv(P/'leave_one_seed.csv',index=False)
# Consolidate original raw records without conflating incompatible schemas.
for name,df in [('primary_raw',d),('ablation_raw',ab),('original_static_raw',pd.read_csv(B/'saps_step12/stress_runs.csv'))]:df.to_csv(P/(name+'.csv'),index=False)
# Figure inventory: retain data-generated originals (not generative redrafts).
fig=P/'figures';fig.mkdir(exist_ok=True);table=P/'tables';table.mkdir(exist_ok=True);items=[]
for f in sorted((B/'saps_step13/figures').glob('*.png')):
 for ext in ['.png','.svg']:
  src=f.with_suffix(ext);dest=fig/src.name;shutil.copy2(src,dest)
 items.append({'figure':f.stem[:5],'source':str(f.relative_to(B)),'filename':f.name,'sha256':sha(f.read_bytes())})
for num,step,stem in [(8,'saps_step19','Runtime_by_family'),(9,'saps_step19','Runtime_tail_and_operations'),(10,'saps_step20_complete','Scalability_runtime'),(11,'saps_step20_complete','Scalability_operations'),(12,'saps_step21','Static_runtime'),(13,'saps_step21','Real_runtime')]:
 for ext in ['.png','.svg']:
  src=B/step/(stem+ext);shutil.copy2(src,fig/f'Fig{num:02d}_{stem}{ext}')
 items.append({'figure':f'Fig{num:02d}','source':f'{step}/{stem}.png','filename':f'Fig{num:02d}_{stem}.png','sha256':sha((B/step/(stem+'.png')).read_bytes())})
for f in list((B/'saps_step13/tables').glob('*.csv'))+list((B/'saps_step13/supplement').glob('*.csv')):shutil.copy2(f,table/f.name)
for name in ['primary_recalculated','ablation_intervals','stress_recalculated','tail_recalculated','scalability_recalculated','scalability_family','step21_recalculated','diagnostic_session_summary','leave_one_seed'] :shutil.copy2(P/(name+'.csv'),table/(name+'.csv'))
# New numerical plot with consistent scientific style.
s=pd.read_csv(P/'diagnostic_session_summary.csv');q=s[s.rule=='all'];clean=s[s.rule=='no_switch'];plt.rcParams.update({'font.family':'serif','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'});f,ax=plt.subplots(1,2,figsize=(10,4.2),layout='constrained');blue='#164c80';orange='#b65a12'
for col,label,c in [('v4_vs_BM','SAPS vs BM',blue),('forced_vs_BM','Forced A0 vs BM',orange)]:ax[0].plot(q.session,q[col],marker='o',label=label,color=c);ax[0].plot(clean.session,clean[col],linestyle=':',color=c,alpha=.6)
ax[0].axhline(0,color='black',lw=.8);ax[0].set(title='(a) Repeated-session runtime savings',xlabel='Fresh subprocess session',ylabel='Equal-family mean savings (%)',xticks=range(1,7));ax[0].legend(frameon=False,fontsize=9);ax[0].grid(axis='y',alpha=.2)
for col,label,c in [('diagnostic_vs_v4','Diagnostic unrestricted vs SAPS',blue),('unforced_vs_forced','Diagnostic unrestricted vs forced A0',orange)]:ax[1].plot(q.session,q[col],marker='o',label=label,color=c)
ax[1].axhline(0,color='black',lw=.8);ax[1].set(title='(b) Diagnostic implementation contrasts',xlabel='Fresh subprocess session',ylabel='Equal-family mean savings (%)',xticks=range(1,7));ax[1].legend(frameon=False,fontsize=8);ax[1].grid(axis='y',alpha=.2)
for ext in ['png','svg']:f.savefig(fig/f'Fig14_runtime_diagnostics.{ext}',dpi=600)
plt.close(f);items.append({'figure':'Fig14','source':'diagnostic_session_summary.csv','filename':'Fig14_runtime_diagnostics.png','sha256':sha((fig/'Fig14_runtime_diagnostics.png').read_bytes())});pd.DataFrame(items).to_csv(P/'figure_inventory.csv',index=False)
summary={'additional_archive_checks':checks,'frozen_checks':len(hashes),'diagnostic_archive_count_matches':len(j),'break_even':cross,'tail':tail,'loo_joint_range':[float(loo.joint.min()),float(loo.joint.max())],'diagnostic_all_means':q.mean(numeric_only=True).to_dict(),'diagnostic_clean_means':clean.mean(numeric_only=True).to_dict(),'figure_count':len(items)};(P/'additional_audit.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
