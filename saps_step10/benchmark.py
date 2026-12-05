import ast,csv,json,hashlib,sys,time,signal
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).resolve().parent; F=P/'frozen';sys.path.insert(0,str(F))
import research as R
from baselines import ALL,sort_extended
from instrumented_sort import Metrics,digest
from saps_v2 import sort_v2,Policy
from experiment import gen,TRAIN,HOLD
nodes=[n for n in ast.parse((F/'refine.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name in ('choose','run')]
ns={k:getattr(R,k) for k in ('Metrics','C','Z','feat','part','heap','insertion')};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(F/'refine.py'),'exec'),ns)
v2=Policy(**json.loads((F/'candidate_policies.json').read_text())['p23']);v3=json.loads((F/'trees.json').read_text())['feedback'];v4=json.loads((F/'policies.json').read_text())['10_1.0_128']
U=('first','median3','median9','ninther'); G=tuple(x for x in ALL if x not in U+('native_python_ordering',))+('saps_v2_p23','saps_v3_active','saps_v4')
D={'sorted','reversed','organ_pipe','sawtooth','all_equal','alternating'}
def write(name,rows):
 with (P/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def run(a,name,seed):
 changes=None
 if name=='saps_v2_p23':c,s=sort_v2(a,v2);changes=s['adapted']
 elif name=='saps_v3_active':c,s=R.sort_v3(a,v3,512,.02);changes=s['changed']
 elif name=='saps_v4':
  captured=[]
  def factory():
   c=Metrics();captured.append(c);return c
  ns['Metrics']=factory
  try: cost,changes=ns['run'](a,*v4)
  finally: ns['Metrics']=Metrics
  c=captured[0];assert R.C(c)==cost
 else:c=sort_extended(a,name,seed=seed)
 return c,changes
class Timeout(Exception):pass
def alarm(*args):raise Timeout()
def job(task):
 k,n,seed,h,names=task;a=gen(k,n,seed);assert len(a)==n and digest(a)==h;e=sorted(a);out=[]
 for name in names:
  b=a.copy();start=time.perf_counter();status='ok';c=None;changes=None
  signal.signal(signal.SIGALRM,alarm);signal.alarm(60)
  try:c,changes=run(b,name,seed);assert b==e
  except Timeout:status='timeout'
  finally:signal.alarm(0)
  elapsed=time.perf_counter()-start
  r=dict(kind=k,n=n,seed=seed,root=h,algorithm=name,status=status,comparisons=None,writes=None,swaps=None,sample_writes=None,partitions=None,fallback=None,depth=None,stack=None,changes=changes,diagnostic_seconds=elapsed)
  if c is not None:
   r.update(comparisons=R.C(c),writes=sum(c.array_writes.values()),swaps=sum(c.swaps.values()),sample_writes=sum(c.sample_writes.values()),partitions=c.partitions,fallback=c.fallback_calls,depth=c.max_partition_depth if name!='saps_v4' else None,stack=c.max_stack_depth if name!='saps_v4' else None);assert r['writes']>=2*r['swaps']
  out.append(r)
 return out
if __name__=='__main__':
 manifest=json.loads((P/'SHA256SUMS.json').read_text());assert all(hashlib.sha256((P/f).read_bytes()).hexdigest()==h for f,h in manifest.items())
 historical=set()
 for f in P.parent.glob('saps_step*/**/*.csv'):
  if P in f.parents:continue
  with f.open() as handle:
   for r in csv.DictReader(handle):
    for col in ('root','case_id','input_sha256'):
     h=r.get(col,'')
     if len(h)==64:historical.add(h)
 tasks=[];roots=[];seen=set()
 for n,seeds,names in [(1000,range(20001,20004),U),(10000,range(20001,20004),G),(100000,range(20001,20002),G)]:
  for k in TRAIN+HOLD:
   for seed in ([20001] if k in D else seeds):
    a=gen(k,n,seed);h=digest(a);assert len(a)==n and h not in seen;seen.add(h);roots.append(dict(kind=k,n=n,seed=seed,root=h,deterministic=k in D,historical_match=h in historical));tasks.append((k,n,seed,h,names))
 write('inputs.csv',roots);print('manifest verified',len(manifest),'inputs',len(tasks),'planned runs',sum(len(t[-1]) for t in tasks),flush=True)
 with ProcessPoolExecutor(max_workers=4) as ex:
  with (P/'runs.jsonl').open('w') as f:
   for i,rs in enumerate(ex.map(job,tasks)):
    for r in rs:f.write(json.dumps(r)+'\n')
    f.flush(); print('completed',i+1,'/',len(tasks),flush=True)
 write('runs.csv',[json.loads(x) for x in (P/'runs.jsonl').read_text().splitlines()]);print('complete',flush=True)
