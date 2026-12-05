import ast,csv,json,hashlib
from pathlib import Path
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
import benchmark as b
P=Path(__file__).resolve().parent
manifest=json.loads((P/'SHA256SUMS.json').read_text());assert all(hashlib.sha256((P/f).read_bytes()).hexdigest()==h for f,h in manifest.items())
pol=json.loads((P/'frozen/policies.json').read_text());full=pol['10_1.0_128'][0]
node=next(n for n in ast.parse((P/'frozen/refine.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='train');ns={'Counter':Counter};exec(compile(ast.Module(body=[node],type_ignores=[]),'train','exec'),ns)
rows=[r for r in csv.DictReader((P/'snapshots.csv').open()) if r['split']=='train']+list(csv.DictReader((P/'on_policy.csv').open()))
rows=[dict(r,**{f'f{i}':float(r[f'f{i}']) for i in range(10)},**{f'cost{i}':int(r[f'cost{i}']) for i in range(6)}) for r in rows]
def retrain(indices):
 data=[dict(r,**{f'f{i}':r[f'f{j}'] for i,j in enumerate(indices)}) for r in rows]
 t=ns['train'](data,penalty=1.,width=len(indices))
 def remap(t):
  if 'action' not in t:t['feature']=indices[t['feature']];remap(t['left']);remap(t['right'])
 remap(t);return t
def mapleaf(t,fn):
 if 'action' in t:return {'action':fn(t['action'])}
 return dict(feature=t['feature'],threshold=t['threshold'],left=mapleaf(t['left'],fn),right=mapleaf(t['right'],fn))
assert ns['train'](rows,penalty=1.,width=10)==full
assert ns['train'](rows,penalty=1.,width=3)==pol['3_1.0_128'][0]
assert ns['train'](rows,penalty=0.,width=10)==pol['10_0.0_128'][0]
configs={'full':(full,128),'no_feedback':pol['3_1.0_128'],'no_equal_fraction':(retrain([i for i in range(10) if i!=5]),128),'no_partition_cmp':(retrain([i for i in range(10) if i!=7]),128),'no_risk':pol['10_0.0_128'],'threshold64':(full,64),'threshold512':(full,512),'threshold2048':(full,2048),'pivot_only':(mapleaf(full,lambda a:(a//3)*3),128),'partition_only':(mapleaf(full,lambda a:a%3),128)}
def job(task):
 k,seed,h=task;a=b.gen(k,10000,seed);assert b.digest(a)==h;expected=sorted(a);out=[]
 for name in ['bm']+list(configs):
  x=a.copy();captured=[];acts=Counter()
  if name=='bm':c,_=b.run(x,'bm_split_end',seed);changes=0
  else:
   def factory():
    c=b.Metrics();captured.append(c);return c
   def part(a,l,r,c,i):
    acts[i]+=1;return b.R.part(a,l,r,c,i)
   b.ns['Metrics']=factory;b.ns['part']=part
   try:cost,changes=b.ns['run'](x,*configs[name])
   finally:b.ns['Metrics']=b.Metrics;b.ns['part']=b.R.part
   c=captured[0];assert b.R.C(c)==cost and sum(acts.values())==c.partitions and sum(v for i,v in acts.items() if i!=0)==changes
  assert x==expected
  w=sum(c.array_writes.values());s=sum(c.swaps.values());assert w>=2*s
  out.append(dict(kind=k,seed=seed,n=10000,root=h,variant=name,comparisons=b.R.C(c),writes=w,swaps=s,sample_writes=sum(c.sample_writes.values()),partitions=c.partitions,fallback=c.fallback_calls,changes=changes,**{f'action{i}':acts[i] if name!='bm' else None for i in range(6)}))
 return out
if __name__=='__main__':
 (P/'variants.json').write_text(json.dumps(configs,indent=2));print('training replay verified',len(rows),'variants',len(configs),flush=True)
 old={r['root']:r for r in csv.DictReader((P/'core_inputs.csv').open())};tasks=[];roots=[];seen=set()
 for k in b.TRAIN+b.HOLD:
  for seed in ([20001] if k in b.D else range(23001,23011)):
   a=b.gen(k,10000,seed);h=b.digest(a);assert h not in seen;seen.add(h);assert (h in old)==(k in b.D);tasks.append((k,seed,h));roots.append(dict(kind=k,seed=seed,n=10000,root=h,deterministic=k in b.D,step10_overlap=h in old))
 b.write('ablation_inputs.csv',roots)
 with ProcessPoolExecutor(max_workers=4) as ex,(P/'ablation.jsonl').open('w') as f:
  futures=[ex.submit(job,t) for t in tasks]
  for i,fu in enumerate(as_completed(futures),1):
   f.write(''.join(json.dumps(r)+'\n' for r in fu.result()));f.flush()
   if i%10==0 or i==len(tasks):print(i,'/',len(tasks),flush=True)
