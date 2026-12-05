import pandas as pd,numpy as np,json,hashlib, pathlib
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
m=pd.read_csv('manifest.csv');r=pd.read_csv('raw.csv');c=pd.read_csv('counts.csv');v=pd.read_csv('coverage.csv');z=np.load('inputs.npz');s=json.load(open('schedule.json'))
assert len(m)==182 and len(r)==182*44 and len(c)==364
assert r.correct.eq(1).all() and c.correct.eq(1).all() and r.ns.gt(0).all() and r.cpu_before.eq(0).all() and r.cpu_after.eq(0).all()
assert not r.duplicated(['id','rep','order']).any() and not c.duplicated(['id','algorithm']).any()
assert r.id.drop_duplicates().tolist()==s['ids']
for i,g in r.groupby('id'):
 assert g.sort_values(['rep','order']).algorithm.tolist()==sum(s['orders'][str(i)],[])
for t in m.itertuples():assert hashlib.sha256(z[str(t.id)].tobytes()).hexdigest()==t.sha256
assert (c.writes>=2*c.swaps).all();assert (c.merge(m,on='id').depth<=2*np.floor(np.log2(c.merge(m,on='id').n))+2).all()
assert (v[v.algorithm==1].expected.str[1:].astype(int)==v[v.algorithm==1].actual).all()
t=r[r.rep>=0];p=t.groupby(['id','algorithm']).ns.median().unstack();p.columns=['BM','SAPS','std_sort','PDQsort'];p=p.join(m.set_index('id'));p['saving']=100*(1-p.SAPS/p.BM)
for k in ['cmp','writes','swaps']:
 q=c.pivot(index='id',columns='algorithm',values=k);p[k+'_saving']=100*(1-q[1]/q[0])
p.to_csv('paired.csv');out=p.groupby('group').agg(inputs=('saving','size'),mean_saving=('saving','mean'),median_saving=('saving','median'),min_saving=('saving','min'),max_saving=('saving','max'),faster=('saving',lambda x:(x>0).sum()),cmp_saving=('cmp_saving','mean'),writes_saving=('writes_saving','mean'),swaps_saving=('swaps_saving','mean'));out.to_csv('group_summary.csv');print(out.to_string())
a=p[p.group=='static'];b=a.groupby('seed').saving.mean().to_numpy();rng=np.random.default_rng(34201);ci=np.percentile(b[rng.integers(0,len(b),(10000,len(b)))].mean(axis=1),[2.5,97.5]); print('static bootstrap',b.mean(),ci)
clean=t[t.involuntary_switches.eq(0)&t.voluntary_switches.eq(0)].groupby(['id','algorithm']).ns.median().unstack();clean['saving']=100*(1-clean[1]/clean[0]);print('clean',clean.join(m.set_index('id')).groupby('group').saving.agg(['count','mean']));print('switch',int((t.involuntary_switches>0).sum()),int((t.voluntary_switches>0).sum()))
fam=a.groupby(['n','family']).saving.mean().unstack(0);fam.to_csv('static_family.csv');print(fam)
real=p[p.group=='real'];print(real[['family','n','saving','cmp_saving','writes_saving']].to_string(index=False));print('real worst',real.saving.idxmin());print('static worst',a.saving.idxmin());print('coverage',v[v.algorithm==1].groupby('actual').size().to_dict());print('coverage depths',v[v.algorithm==1].depth.max())
diag=pd.read_csv('adversary_diagnostic.csv');replay=p[p.group=='adaptive_replay'];print(replay[['family','n','saving','cmp_saving']]);
for j,h in enumerate(diag.itertuples()):
 rr=c[(c.id==replay.index[j])&(c.algorithm==h.algorithm)].iloc[0];assert all(rr[k]==getattr(h,k) for k in ['cmp','writes','swaps','parts','fallback','changes','depth'])
fig,ax=plt.subplots(figsize=(9,5));fam.plot.barh(ax=ax,color=['#194b80','#b65a12']);ax.axvline(0,color='black',lw=.8);ax.set_xlabel('Mean paired runtime savings (%)');ax.set_ylabel('Static construction');ax.legend(title='Array size');fig.tight_layout();fig.savefig('Static_runtime.png',dpi=600);fig.savefig('Static_runtime.svg');plt.close(fig)
fig,ax=plt.subplots(figsize=(9,6));real.set_index('family').saving.plot.barh(ax=ax,color='#194b80');ax.axvline(0,color='black',lw=.8);ax.set_xlabel('Paired runtime savings (%)');ax.set_ylabel('Real-data-derived workload');fig.tight_layout();fig.savefig('Real_runtime.png',dpi=600);fig.savefig('Real_runtime.svg');plt.close(fig)
json.dump({'static_mean':float(b.mean()),'static_ci':ci.tolist(),'timed':len(t),'warmup':len(r)-len(t),'counts':len(c),'unique':m.sha256.nunique(),'switches':int((t.involuntary_switches>0).sum())},open('summary.json','w'),indent=2)
