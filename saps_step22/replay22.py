from pathlib import Path
import ast,sys,json,concurrent.futures as cf
import pandas as pd
P=Path(__file__).resolve().parent; B=P.parent; F=P/"frozen"; sys.path.insert(0,str(F))
import research as R
from experiment import gen
from instrumented_sort import digest,Metrics
from baselines import sort_extended
from saps_v2 import sort_v2,Policy
nodes=[n for n in ast.parse((F/'refine.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name in ('choose','run')]; ns={k:getattr(R,k) for k in ('Metrics','C','Z','feat','part','heap','insertion')};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(F/'refine.py'),'exec'),ns)
v4=json.loads((F/'policies.json').read_text())['10_1.0_128'];v2=Policy(**json.loads((F/'candidate_policies.json').read_text())['p23']);v3=json.loads((F/'trees.json').read_text())['feedback']
d=pd.read_csv(B/'saps_step10_core/core_runs.csv');m=pd.read_csv(B/'saps_step10_core/core_inputs.csv');names=['saps_v1_corrected','saps_v2_p23','saps_v3_active','saps_v4','bm_split_end']; saved=d.set_index(['root','algorithm']).comparisons.to_dict()
def job(r):
 kind,n,seed,root=r; a=gen(kind,int(n),int(seed));assert digest(a)==root; expected=sorted(a);out=[]
 for name in names:
  x=a.copy()
  if name=='saps_v4':cost,_=ns['run'](x,*v4)
  else:
   c=sort_v2(x,v2)[0] if name=='saps_v2_p23' else R.sort_v3(x,v3,512,.02)[0] if name=='saps_v3_active' else sort_extended(x,name);cost=R.C(c)
  out.append(dict(kind=kind,seed=seed,root=root,algorithm=name,actual=cost,archived=saved[root,name],correct=x==expected,match=cost==saved[root,name]))
 return out
if __name__=='__main__':
 rows=[]
 with cf.ProcessPoolExecutor(max_workers=4) as e:
  for i,r in enumerate(e.map(job,m[['kind','n','seed','root']].itertuples(index=False,name=None))):
   rows+=r
   if (i+1)%10==0:pd.DataFrame(rows).to_csv(P/'original_replay.csv',index=False);print(i+1,flush=True)
 pd.DataFrame(rows).to_csv(P/'original_replay.csv',index=False);assert len(rows)==930 and all(r['correct'] and r['match'] for r in rows);print('PASS 930',flush=True)
