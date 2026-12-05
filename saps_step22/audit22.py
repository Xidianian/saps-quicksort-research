from pathlib import Path
import hashlib,zipfile,io,csv,json,platform,sys
import numpy as np,pandas as pd
from scipy.stats import wilcoxon,rankdata,t
from scipy.optimize import brentq
P=Path(__file__).resolve().parent; B=P.parent; sha=lambda b:hashlib.sha256(b).hexdigest(); evidence=[]
for pattern in ['SAPS_COMPLETE*','SAPS_step16*zip','SAPS_step17*zip','SAPS_step18*zip','SAPS_step19*zip','SAPS_step20_scalability_complete.zip','SAPS_step20K*zip','SAPS_step21*zip']:
 for f in B.glob(pattern):
  with zipfile.ZipFile(f) as z:
   assert z.testzip() is None
   count=0
   for n in z.namelist():
    if n.endswith('/SHA256SUMS.txt'):
     for line in z.read(n).decode().splitlines():
      h,path=line.split(maxsplit=1); path=path.strip().lstrip('*'); name=n.rsplit('/',1)[0]+'/'+path;assert sha(z.read(name))==h,(f,name);count+=1
   if f.name.startswith('SAPS_COMPLETE'):
    rows=list(csv.DictReader(io.StringIO(z.read('FILE_INVENTORY.csv').decode('utf-8-sig'))));assert all(sha(z.read(r['archive_path']))==r['sha256'] and len(z.read(r['archive_path']))==int(r['bytes']) for r in rows);count+=len(rows)
   evidence.append(dict(archive=f.name,sha256=sha(f.read_bytes()),entries=len(z.namelist()),verified_checksum_entries=count,crc='pass'))
pd.DataFrame(evidence).to_csv(P/'archive_inventory.csv',index=False)
# Verify working files against archived copies used for analysis
sources=[]
def load(step,filename,arc):
 f=B/step/filename
 with zipfile.ZipFile(B/arc) as z:
  candidates=[n for n in z.namelist() if n==step+'/'+filename or n==filename];assert len(candidates)==1,(arc,filename,candidates);assert z.read(candidates[0])==f.read_bytes(),(step,filename)
 sources.append(dict(path=step+'/'+filename,archive=arc,sha256=sha(f.read_bytes())))
 return pd.read_csv(f)
core=load('saps_step10_core','core_runs.csv','SAPS_step10_core_complete.zip');m=load('saps_step10_core','core_inputs.csv','SAPS_step10_core_complete.zip');ab=load('saps_step11','ablation_runs.csv','SAPS_step11_ablation.zip');am=load('saps_step11','ablation_inputs.csv','SAPS_step11_ablation.zip');st=load('saps_step12','stress_runs.csv','SAPS_step12_validation.zip')
assert len(core)==930 and len(ab)==726 and len(st)==140
for d,k,n in [(core,'algorithm',5),(ab,'variant',11),(st,'algorithm',2)]:assert not d.duplicated(['root',k]).any() and d.groupby('root').size().eq(n).all() and d.writes.ge(2*d.swaps).all()
w=core.pivot(index='root',columns='algorithm',values='comparisons').join(m.set_index('root')[['kind','seed','deterministic']]);names=[x for x in core.algorithm.unique() if x!='bm_split_end'];rows=[]
for a in names:
 g=100*(1-w[a]/w.bm_split_end);v=w.assign(g=g);b=(v[~v.deterministic].pivot(index='seed',columns='kind',values='g').sum(axis=1)+v[v.deterministic].g.sum())/12;mu=b.mean();se=b.std(ddof=1)/np.sqrt(30);bs=b.to_numpy()[np.random.default_rng(22001).integers(30,size=(10000,30))].mean(axis=1);delta=(w.bm_split_end-w[a])[~w.deterministic];nz=delta[delta!=0];rk=rankdata(abs(nz));test=wilcoxon(delta,method='approx');rows.append(dict(algorithm=a,mean=mu,block_low=np.quantile(bs,.025),block_high=np.quantile(bs,.975),W=test.statistic,p=test.pvalue,rbc=(rk[nz>0].sum()-rk[nz<0].sum())/rk.sum(),wins=(g>0).sum(),ties=(g==0).sum(),losses=(g<0).sum(),worst=-g.min(),tost_low=mu-t.ppf(.95,29)*se,tost_high=mu+t.ppf(.95,29)*se,p_lower=t.sf((mu+1)/se,29),p_upper=t.cdf((mu-1)/se,29)))
r=pd.DataFrame(rows);r['holm']=0.;last=0
for j,i in enumerate(r.p.sort_values().index):last=max(last,min(1,(4-j)*r.loc[i,'p']));r.loc[i,'holm']=last
old=pd.read_csv(B/'saps_step16/recalculated_statistics.csv').set_index('algorithm');assert np.allclose(r.set_index('algorithm').loc[old.index,['mean','block_low','block_high','W','holm']],old[['mean','block_low','block_high','W','holm']]);r.to_csv(P/'primary_recalculated.csv',index=False)
base=ab[ab.variant=='bm'].set_index('root');ab['recalc_gain']=100*(1-ab.comparisons/ab.root.map(base.comparisons));assert np.allclose(ab.gain,ab.recalc_gain);ar=ab.groupby(['variant','kind']).recalc_gain.mean().groupby('variant').mean().rename('mean').to_frame();ar['changes']=ab.groupby('variant').changes.sum();ar['worst_loss']=-ab.groupby('variant').recalc_gain.min();old=pd.read_csv(B/'saps_step11/ablation_summary.csv').set_index('variant');assert np.allclose(ar['mean'],old.loc[ar.index,'gain']);ar.to_csv(P/'ablation_recalculated.csv')
s=st.pivot(index=['n','kind','seed','root'],columns='algorithm',values='comparisons');s['gain']=100*(1-s.saps_v4/s.bm) if 'saps_v4' in s else 100*(1-s.v4/s.bm);ss=s.groupby(['n','kind']).gain.mean();ss.to_csv(P/'stress_recalculated.csv');assert np.allclose(ss,pd.read_csv(B/'saps_step12/stress_summary.csv').set_index(['n','kind']).loc[ss.index,'mean_gain'])
# Independent raw runtime reanalysis, without calling prior analysis scripts
runtime=[];blocks=[];fam=[];combined_raw=[];combined_counts=[]
for n in [1000,10000,100000,1000000]:
 prefix='prior_' if n==10000 else f'{n}/'; f=lambda x:load('saps_step20_complete',prefix+x+'.csv','SAPS_step20_scalability_complete.zip');m=f('manifest');raw=f('raw');c=f('counts');assert len(raw)==8184 and len(c)==372 and len(m)==186 and raw.correct.eq(1).all() and c.correct.eq(1).all();assert not raw.duplicated(['id','rep','algorithm']).any() and raw.groupby(['id','rep']).size().eq(4).all();assert raw.ns.gt(0).all();z=raw[raw.rep>=0];p=z.groupby(['id','algorithm']).ns.median().unstack().join(m.set_index('id'));p['gain']=100*(1-p[1]/p[0]);b=(p[p.deterministic==0].pivot(index='seed',columns='kind',values='gain').sum(axis=1)+p[p.deterministic==1].gain.sum())/12;blocks.append(b.values);rec=dict(n=n,mean=b.mean(),wins=int((p.gain>0).sum()),switches=int((z.involuntary_switches>0).sum()));
 for k in ['comparisons','writes','swaps']:
  q=c.groupby('algorithm')[k].sum();rec[k+'_change']=100*(q[1]/q[0]-1)
 runtime.append(rec);combined_raw.append(raw.assign(n=n,stage='19_20'));combined_counts.append(c.assign(n=n,stage='19_20'));fam.append(p.groupby('kind').gain.mean().rename('gain').reset_index().assign(n=n))
b=np.array(blocks).T;ix=np.random.default_rng(32001).integers(0,30,(10000,30));boot=b[ix].mean(axis=1);rt=pd.DataFrame(runtime);rt['low'],rt['high']=np.quantile(boot,[.025,.975],axis=0);old=pd.read_csv(B/'saps_step20_complete/size_summary.csv');assert np.allclose(rt['mean'],old.family_runtime_saving) and np.allclose(rt[['low','high']],old[['ci_low','ci_high']]);rt.to_csv(P/'scalability_recalculated.csv',index=False);pd.concat(fam).to_csv(P/'scalability_family.csv',index=False)
# Step21
f=lambda x:load('saps_step21',x+'.csv','SAPS_step21_workloads_adversarial.zip');m=f('manifest');raw=f('raw');c=f('counts');assert len(raw)==8008 and len(c)==364 and raw.correct.eq(1).all() and c.correct.eq(1).all();p=raw[raw.rep>=0].groupby(['id','algorithm']).ns.median().unstack().join(m.set_index('id'));p['gain']=100*(1-p[1]/p[0]);g=p.groupby('group').gain.mean();b21=p[p.group=='static'].groupby('seed').gain.mean().sort_index().to_numpy();ci21=np.quantile(b21[np.random.default_rng(34201).integers(0,10,(10000,10))].mean(axis=1),[.025,.975]);old=pd.read_csv(B/'saps_step21/group_summary.csv').set_index('group');assert np.allclose(g,old.loc[g.index,'mean_saving']);g.to_csv(P/'step21_recalculated.csv');combined_raw.append(raw.merge(m[['id','n']],on='id').assign(stage='21'));combined_counts.append(c.merge(m[['id','n']],on='id').assign(stage='21'));pd.concat(combined_raw,ignore_index=True).to_csv(P/'consolidated_native_raw.csv',index=False);pd.concat(combined_counts,ignore_index=True).to_csv(P/'consolidated_native_counts.csv',index=False)
# diagnostic analysis
m=pd.read_csv(P/'diagnostic_manifest.csv');raw=pd.read_csv(P/'diagnostic_raw.csv');c=pd.read_csv(P/'diagnostic_counts.csv');assert len(raw)==6336 and len(c)==96 and raw.correct.eq(1).all();assert not raw.duplicated(['session','id','rep','arm']).any();q=c.set_index(['id','arm']).sort_index();assert np.array_equal(q.xs(0,level='arm'),q.xs(3,level='arm')) and np.array_equal(q.xs(1,level='arm'),q.xs(2,level='arm'));z=raw[raw.rep>=0];assert len(z)==5760
out=[]
for rule,u in [('all',z),('no_switch',z[(z.involuntary==0)&(z.voluntary==0)])]:
 for sess,d in u.groupby('session'):
  v=d.groupby(['id','arm']).ns.median().unstack().join(m.set_index('id'));rec={'rule':rule,'session':sess,'pairs':len(v),'switch_rows':int((d.involuntary>0).sum())}
  for arm,ref,name in [(1,0,'v4_vs_BM'),(3,0,'forced_vs_BM'),(2,1,'diagnostic_vs_v4'),(2,3,'unforced_vs_forced')]:rec[name]= (100*(1-v[arm]/v[ref])).groupby(v.kind).mean().mean()
  out.append(rec)
diag=pd.DataFrame(out);diag.to_csv(P/'diagnostic_session_summary.csv',index=False);pd.DataFrame(sources).to_csv(P/'source_provenance.csv',index=False)
summary={'joint_mean':float(b.mean()),'joint_ci':np.quantile(boot.mean(axis=1),[.025,.975]).tolist(),'static_ci':ci21.tolist(),'diagnostic_switches':int((z.involuntary>0).sum()),'diagnostic_voluntary':int((z.voluntary>0).sum()),'archives':len(evidence),'sources':len(sources),'diagnostic_means':diag[diag.rule=='all'].select_dtypes('number').mean().to_dict(),'environment':platform.platform()};(P/'audit_summary.json').write_text(json.dumps(summary,indent=2));print(rt.to_string(index=False));print(g);print(diag.to_string(index=False));print(json.dumps(summary,indent=2))
