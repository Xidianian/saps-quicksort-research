import pandas as pd,numpy as np,json,platform,sklearn
from sklearn.ensemble import ExtraTreesRegressor
from pathlib import Path
P=Path(__file__).parent
x=pd.read_csv(P/'snapshots.csv'); a=pd.read_csv(P/'actions.csv'); roots=pd.read_csv(P/'roots.csv'); a['action']=a['size'].astype(str)+'/'+a.design+'/'+a.partition
assert x.case.is_unique and roots.root.is_unique and a.groupby('case').action.nunique().eq(30).all() and len(a)==30*len(x)
assert x.groupby('root').split.nunique().max()==1 and set(a.case)==set(x.case)
assert x.merge(roots,on='root').eval('split_x == split_y').all()
y=a.pivot(index='case',columns='action',values='actual_total_cmp').loc[x.case]; names=y.columns.tolist(); Y=y.to_numpy(); n=x.n.to_numpy(); train=x.split.eq('train').to_numpy(); ref=names.index('9/spaced/split_end'); best=Y.min(1); fixed=np.argmin(((Y[train]-best[train,None])/best[train,None]).mean(0));
# fit one multi-output model per feature set, all hyperparameters fixed before fitting
features={'size_depth':['n','depth'],'pilot9':['n','depth']+['p9_'+s for s in ['collision','direction','adj_equal','max_mass','distinct']]+['local9','eq9'],'pilot17':['n','depth']+['p17_'+s for s in ['collision','direction','adj_equal','max_mass','distinct']]+['local17','eq17']}
res={};preds={}; selected={}; overhead={'size_depth':np.zeros(len(x)), 'pilot9':(x.p9_pilot_cmp+x.local9_cmp).to_numpy(),'pilot17':(x.p17_pilot_cmp+x.local17_cmp).to_numpy()}
# normalized target, predicts actual costs for all actions
for name,cols in features.items():
 model=ExtraTreesRegressor(n_estimators=100,min_samples_leaf=5,max_features=1.0,random_state=2026,n_jobs=2)
 model.fit(x.loc[train,cols],Y[train]/n[train,None]); p=model.predict(x[cols])*n[:,None];preds[name]=p;selected[name]=p.argmin(1)
# sequential illustrative rule: expand when predicted top-two gap <= pilot9 cost; evaluated without tuning
p=preds['pilot9']; gap=np.sort(p,axis=1)[:,1]-np.sort(p,axis=1)[:,0]; expand=gap<=overhead['pilot9']; selected['sequential']=np.where(expand,selected['pilot17'],selected['pilot9']); overhead['sequential']=overhead['pilot9']+expand*(x.p17_pilot_cmp.to_numpy()+8) # recompute larger collision pilot, reuse adjacent counts
selected['fixed_ref']=np.full(len(x),ref);selected['fixed_cal']=np.full(len(x),fixed);selected['oracle']=Y.argmin(1)
for k in ['fixed_ref','fixed_cal','oracle']:overhead[k]=np.zeros(len(x))
rows=[]
for name,sel in selected.items():
 actual=Y[np.arange(len(x)),sel];total=actual+overhead[name];
 for i in range(len(x)):rows.append(dict(case=x.case[i],root=x.root[i],split=x.split[i],policy=name,action=names[sel[i]],actual=int(actual[i]),pilot=int(overhead[name][i]),total=int(total[i]),regret_pct=100*(total[i]-best[i])/best[i],gain_pct=100*(Y[i,ref]-total[i])/Y[i,ref],oracle_hit=bool(actual[i]==best[i])))
 for split in ['train','validation','shift']:
  mask=x.split.eq(split).to_numpy(); rr=pd.DataFrame([r for r in rows if r['policy']==name and r['split']==split]); g=rr.groupby('root')[['regret_pct','gain_pct']].mean(); out=dict(regret_pct=float(rr.regret_pct.mean()),root_regret_pct=float(g.regret_pct.mean()),gain_pct=float(rr.gain_pct.mean()),root_gain_pct=float(g.gain_pct.mean()),pilot=float(rr.pilot.mean()),oracle_hit=float(rr.oracle_hit.mean()))
  if name in preds:out['cost_mape_pct']=float(np.mean(abs(preds[name][mask]-Y[mask])/Y[mask])*100)
  res[name+'/'+split]=out
err={}
for split,g in x.groupby('split'):
 err[split]={str(s):{'collision_mae':float(abs(g[f'p{s}_collision']-g.true_collision).mean()),'gapped_order_mae':float(abs(g[f'p{s}_direction']-g.true_direction).mean()),'local_order_mae':float(abs(g[f'local{s}']-g.true_direction).mean()),'local_equal_mae':float(abs(g[f'eq{s}']-g.true_adj_equal).mean()),'pilot_cmp':float(g[f'p{s}_pilot_cmp'].mean()),'local_cmp':s} for s in [9,17]}
summary=dict(roots=roots.groupby('split').size().to_dict(),snapshots=x.groupby('split').size().to_dict(),actions=len(a),fixed_cal=names[fixed],errors=err,policies=res,expansion=x.assign(expand=expand).groupby('split').expand.mean().to_dict(),python=platform.python_version(),sklearn=sklearn.__version__)
(P/'summary.json').write_text(json.dumps(summary,indent=2));pd.DataFrame(rows).to_csv(P/'policy_results.csv',index=False);print(json.dumps(summary,indent=2))
