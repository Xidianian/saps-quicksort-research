from pathlib import Path
import ast,hashlib,zipfile,csv,json,io,sys,platform,itertools
import numpy as np,pandas as pd
from scipy.stats import t,wilcoxon,rankdata
from scipy.optimize import brentq
from lxml import etree as ET
P=Path(__file__).resolve().parent; B=P.parent; F=P/'recovered/saps_step09/frozen'; sys.path.insert(0,str(F))
sha=lambda b:hashlib.sha256(b).hexdigest()
res={}
with zipfile.ZipFile(B/'SAPS_COMPLETE_RESEARCH_STEPS_01_TO_15.zip') as z:
 rows=list(csv.DictReader(io.StringIO(z.read('FILE_INVENTORY.csv').decode('utf-8-sig')))); bad=[r['archive_path'] for r in rows if sha(z.read(r['archive_path']))!=r['sha256'] or len(z.read(r['archive_path']))!=int(r['bytes'])]; nested={n:zipfile.ZipFile(io.BytesIO(z.read(n))).testzip() for n in z.namelist() if n.endswith('.zip')};res['archive']={'entries':len(z.namelist()),'inventory':len(rows),'bad':bad,'nested':nested,'crc_failure':z.testzip()}
q=F.parent; hashes=json.loads((q/'SHA256SUMS.json').read_text()); res['frozen']={k:sha((q/k).read_bytes())==v for k,v in hashes.items()}
print('Archive and hashes checked',flush=True)
import research as R
from experiment import gen
from instrumented_sort import digest,Metrics
from baselines import sort_extended
from saps_v2 import sort_v2,Policy
nodes=[n for n in ast.parse((F/'refine.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name in ('choose','run')]; ns={k:getattr(R,k) for k in ('Metrics','C','Z','feat','part','heap','insertion')};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(F/'refine.py'),'exec'),ns)
v4=json.loads((F/'policies.json').read_text())['10_1.0_128'];v2=Policy(**json.loads((F/'candidate_policies.json').read_text())['p23']);v3=json.loads((F/'trees.json').read_text())['feedback']
d=pd.read_csv(B/'saps_step10_core/core_runs.csv'); a=pd.read_csv(B/'saps_step11/ablation_runs.csv'); s=pd.read_csv(B/'saps_step12/stress_runs.csv'); inputs=pd.read_csv(B/'saps_step10_core/core_inputs.csv'); ai=pd.read_csv(B/'saps_step11/ablation_inputs.csv');
res['datasets']={}
for name,x,col,k in [('primary',d,'algorithm',5),('ablation',a,'variant',11),('stress',s,'algorithm',2)]:
 res['datasets'][name]={'rows':len(x),'roots':x.root.nunique(),'duplicate_keys':int(x.duplicated(['root',col]).sum()),'bad_group_sizes':int((x.groupby('root').size()!=k).sum()),'bad_movement':int((x.writes<2*x.swaps).sum()),'bad_comparisons':int((x.comparisons<=0).sum())}
res['regenerated_hashes']={name:{'checked':len(x),'mismatch':sum(digest(gen(r.kind,int(r.n),int(r.seed)))!=r.root for r in x.itertuples())} for name,x in [('primary',inputs),('ablation',ai)]}
# independent statistical computation from raw rows
p=d.pivot(index='root',columns='algorithm',values='comparisons').join(inputs.set_index('root')[['kind','seed','deterministic']]); names=['saps_v1_corrected','saps_v2_p23','saps_v3_active','saps_v4']; g=100*(1-p[names].div(p.bm_split_end,axis=0)); rng=np.random.default_rng(22001); boot=np.zeros((10000,4));
for kind,x in g.groupby(p.kind,sort=True):
 idx=rng.integers(len(x),size=(10000,len(x))) if len(x)>1 else np.zeros((10000,1),int);boot+=x.to_numpy()[idx].mean(axis=1)/12
stats=[]
for j,n in enumerate(names):
 y=g[n]; temp=p.loc[~p.deterministic]; delta=temp.bm_split_end-temp[n]; nz=delta[delta!=0]; ranks=rankdata(abs(nz)); w=wilcoxon(delta,zero_method='wilcox',method='approx'); block=(pd.DataFrame({'seed':p.seed,'kind':p.kind,'g':y})[~p.deterministic].pivot(index='seed',columns='kind',values='g').sum(axis=1)+y[p.deterministic].sum())/12; b=block.to_numpy()[np.random.default_rng(22001).integers(30,size=(10000,30))].mean(axis=1);mu=block.mean();se=block.std(ddof=1)/np.sqrt(30)
 stats.append(dict(algorithm=n,mean=mu,stratified_low=np.quantile(boot[:,j],.025),stratified_high=np.quantile(boot[:,j],.975),block_low=np.quantile(b,.025),block_high=np.quantile(b,.975),W=w.statistic,p=w.pvalue,rbc=(ranks[nz>0].sum()-ranks[nz<0].sum())/ranks.sum(),wins=int((y>0).sum()),ties=int((y==0).sum()),losses=int((y<0).sum()),worst_loss=-y.min(),tost_low=mu-t.ppf(.95,29)*se,tost_high=mu+t.ppf(.95,29)*se,p_lower=t.sf((mu+1)/se,29),p_upper=t.cdf((mu-1)/se,29)))
prev=0
for i,j in enumerate(sorted(range(4),key=lambda j:stats[j]['p'])):prev=max(prev,min(1,(4-i)*stats[j]['p']));stats[j]['holm']=prev
pd.DataFrame(stats).to_csv(P/'recalculated_statistics.csv',index=False);res['v4']=stats[-1]
m=d.groupby('algorithm')[['comparisons','writes','swaps']].sum(); v=m.loc['saps_v4']; ref=m.loc['bm_split_end'];res['movement']=(100*(v/ref-1)).to_dict();res['aggregate_crossing']=(v.writes-ref.writes)/(ref.comparisons-v.comparisons)
w=d.pivot(index='root',columns='algorithm',values='writes');res['family_crossing']=brentq(lambda r:(100*(1-(r*p.saps_v4+w.saps_v4)/(r*p.bm_split_end+w.bm_split_end))).groupby(p.kind).mean().mean(),1,1000)
# root separation
old=pd.read_csv(B/'saps_step08f_j/roots.csv'); on=pd.read_csv(B/'saps_step08k_o/on_policy_roots.csv'); dev=pd.read_csv(B/'saps_step08k_o/runs.csv'); sets={k:set(x.root) for k,x in old.groupby('split')};sets['on_policy_train']=set(on.root);sets.update({f'v4_{k}':set(x.root) for k,x in dev.groupby('split')});sets.update(primary=set(d.root),ablation=set(a.root),stress=set(s.root)); overlap=[dict(a=k,b=l,count=len(sets[k]&sets[l])) for k,l in itertools.combinations(sets,2)];pd.DataFrame(overlap).to_csv(P/'root_overlap.csv',index=False);res['root_counts']={k:len(v) for k,v in sets.items()};res['nonzero_overlaps']=[r for r in overlap if r['count']];res['training_states']={'initial':int((pd.read_csv(B/'saps_step08k_o/snapshots.csv').split=='train').sum()),'additional':len(pd.read_csv(B/'saps_step08k_o/on_policy.csv'))}
print('Statistics and root separation checked',flush=True)
# replay 12 family representatives x 5 algorithms, no timing claims
replay=[]
for r in inputs.groupby('kind').first().reset_index().itertuples():
 original=gen(r.kind,int(r.n),int(r.seed)); expected=sorted(original)
 for n in names+['bm_split_end']:
  x=original.copy()
  if n=='saps_v4':cost,changes=ns['run'](x,*v4)
  else:
   c=sort_v2(x,v2)[0] if n=='saps_v2_p23' else R.sort_v3(x,v3,512,.02)[0] if n=='saps_v3_active' else sort_extended(x,n);cost=R.C(c)
  saved=int(d[(d.root==r.root)&(d.algorithm==n)].comparisons.iloc[0]);replay.append(dict(kind=r.kind,root=r.root,algorithm=n,correct=x==expected,actual=cost,saved=saved,match=cost==saved))
pd.DataFrame(replay).to_csv(P/'replay.csv',index=False);res['replay']={'runs':len(replay),'correct':sum(r['correct'] for r in replay),'matched':sum(r['match'] for r in replay)}
# independent partition boundary tests, exact multiset and progress
checks=0
for n in (25,40,41,127,128,129,257):
 for k in sorted(inputs.kind.unique()):
  original=gen(k,n,26001)
  for i in range(6):
   x=[-999999]+original+[999999];c=Metrics(); ch=R.part(x,1,n,c,i); (l,r),h=ch[0];(s0,t0),hh=ch[1];left=x[l:r+1];right=x[s0:t0+1];mid=x[r+1:s0];assert sorted(x[1:-1])==sorted(original) and x[0]==-999999 and x[-1]==999999 and len(left)<n and len(right)<n;assert not left or not right or max(left)<=min(right);assert not mid or (len(set(mid))==1 and (not left or max(left)<mid[0]) and (not right or min(right)>mid[0]));checks+=1
res['partition_checks']=checks
with zipfile.ZipFile(B/'SAPS_JEA_ACM_Submission_update.docx') as z:
 tree=ET.fromstring(z.read('word/document.xml')); m={'m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}; eq=tree.xpath('//m:oMath',namespaces=m);res['equation_objects']=len(eq);(P/'equations.xml').write_text('\n'.join(ET.tostring(e,encoding='unicode') for e in eq))
res['environment']={'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'pandas':pd.__version__};(P/'audit.json').write_text(json.dumps(res,indent=2,default=float));print(json.dumps({k:v for k,v in res.items() if k!='archive'},indent=2,default=float))
import random
node=next(n for n in ast.parse((B/'saps_step12/stress.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='gen'); env={'random':random};exec(compile(ast.Module(body=[node],type_ignores=[]),'stress.py','exec'),env)
ss=s.drop_duplicates('root');res['regenerated_hashes']['stress']={'checked':len(ss),'mismatch':sum(digest(env['gen'](int(r.n),int(r.seed),r.kind))!=r.root for r in ss.itertuples())};(P/'audit.json').write_text(json.dumps(res,indent=2,default=float))
