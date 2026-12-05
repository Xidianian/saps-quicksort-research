import ast,csv,hashlib,json,os,subprocess,sys,random
from pathlib import Path
P=Path(__file__).resolve().parent; B=P/'project_files/saps_step10_core'; F=B/'frozen';sys.path.insert(0,str(B));sys.path.insert(0,str(F))
import benchmark as b
import baselines as bl
import research as R
from instrumented_sort import digest, Metrics, heap
from experiment import gen
manifest=json.loads((B/'SHA256SUMS.json').read_text());assert all(hashlib.sha256((B/f).read_bytes()).hexdigest()==h for f,h in manifest.items())
# Independent Python oracle: original frozen functions, with observational wrappers only.
def oracle(a,alg,budget=-1):
 a=a.copy(); tr=[]
 if alg==0:
  orig=bl.split_end
  def wrap(a,l,r,p,c):
   pc=c.comparisons['partition'];pw=c.array_writes['partition'];x,y=orig(a,l,r,p,c);tr.append((l,r,x,y,0,c.comparisons['partition']-pc,c.array_writes['partition']-pw));return x,y
  bl.split_end=wrap
  try:c=bl.sort_extended(a,'bm_split_end',depth_budget=None if budget<0 else budget);changes=0
  finally:bl.split_end=orig
 else:
  original=R.part; old=b.ns['part']; cap=[]
  def wrap(a,l,r,c,i):
   pc=c.comparisons['partition'];pw=c.array_writes['partition'];ch=original(a,l,r,c,i);x=ch[0][0][1]+1;y=ch[1][0][0]-1;tr.append((l,r,x,y,i,c.comparisons['partition']-pc,c.array_writes['partition']-pw));return ch
  def factory():c=Metrics();cap.append(c);return c
  b.ns['part']=wrap;b.ns['Metrics']=factory
  try:
   if budget<0:cost,changes=b.ns['run'](a,*b.v4)
   else:
    # Test-only override of budget assignment; never used in normal benchmark.
    node=next(n for n in ast.parse((F/'refine.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='run');node=ast.fix_missing_locations(node)
    for stmt in node.body:
     if isinstance(stmt,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='budget' for t in stmt.targets):stmt.value=ast.Constant(budget)
    ns=b.ns.copy();exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),str(F/'refine.py'),'exec'),ns);cost,changes=ns['run'](a,*b.v4)
   c=cap[0];assert cost==sum(c.comparisons.values())
  finally:b.ns['part']=old;b.ns['Metrics']=Metrics
 return a,(sum(c.comparisons.values()),sum(c.array_writes.values()),sum(c.swaps.values()),sum(c.sample_writes.values()),c.partitions,c.fallback_calls,changes,max((0 if not tr else 0),c.max_partition_depth)),tr
class Native:
 def __init__(self,name):self.p=subprocess.Popen([str(P/name)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
 def run(self,a,alg,budget=-1,trace=0):
  self.p.stdin.write(f'{alg} {len(a)} {budget} {trace}\n'+ ' '.join(map(str,a))+'\n');self.p.stdin.flush();line=self.p.stdout.readline();assert line,('native terminated',self.p.poll());v=list(map(int,line.split()));assert v[0]==1,v;tr=[tuple(map(int,self.p.stdout.readline().split())) for _ in range(v[-1])];return tuple(v[1:-1]),tr
 def close(self):self.p.stdin.close();assert self.p.wait()==0

def main():
 c=Native('counted');r=Native('release');s=Native('sanitized');results=[]; safety=[]; archived={(x['root'],x['algorithm']):x for x in csv.DictReader((B/'core_runs.csv').open())};
 for j,x in enumerate(csv.DictReader((B/'core_inputs.csv').open())):
  a=gen(x['kind'],int(x['n']),int(x['seed']));assert digest(a)==x['root'];
  for alg,name in [(0,'bm_split_end'),(1,'saps_v4')]:
   out,counts,trace=oracle(a,alg);assert out==sorted(a);native,nt=c.run(a,alg,trace=1);assert native[:7]==counts[:7],(x,alg,native,counts);assert nt==trace,(x,alg,'trace mismatch');z=archived[x['root'],name];assert tuple(int(z[k]) for k in ['comparisons','writes','swaps','sample_writes','partitions','fallback'])==native[:6];assert int(float(z['changes'] or 0))==native[6];
   if alg==0:assert native[7]==int(float(z['depth']))
   _,rt=r.run(a,alg,trace=1);assert [q[:5] for q in rt]==[q[:5] for q in nt];assert alg==0 or [q[5] for q in rt]==[q[5] for q in nt];sv,st=s.run(a,alg,trace=1);assert sv==native and st==nt;results.append(dict(root=x['root'],kind=x['kind'],seed=x['seed'],algorithm=name,comparisons=native[0],writes=native[1],swaps=native[2],sample_writes=native[3],partitions=native[4],fallback=native[5],changes=native[6],depth=native[7],trace_entries=len(nt),archive_match=True,python_trace_match=True,release_correct=True,release_trace_match=True,sanitizer_correct=True,sanitizer_trace_match=True))
  for alg in (2,3):r.run(a,alg);s.run(a,alg)
  if (j+1)%20==0:print('primary',j+1,flush=True)
 with (P/'primary_verification.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=list(results[0]));w.writeheader();w.writerows(results)
 # Boundary sizes and signed/extreme values; deterministic seeds, test-only forced depth budget.
 rng=random.Random(18001); cases=[]
 for n in [0,1,2,23,24,25,39,40,41,63,64,127,128,129,255,256,1024]:
  for kind in ['random','sorted','reversed','all_equal','organ_pipe','alternating','sawtooth','sqrt_dup','zipf','runs','mixed','nearly_sorted']:
   # actual generator names from frozen module
   if kind not in b.TRAIN+b.HOLD:continue
   a=gen(kind,n,18001) if n else [];cases.append((kind,a))
  cases.append(('signed_extreme',[rng.choice([-2**63,2**63-1,-1,0,1]) for _ in range(n)]))
 for kind,a in cases:
  for alg in (0,1):
   for budget in (-1,0,1,2):
    out,counts,tr=oracle(a,alg,budget);assert out==sorted(a);v,nt=c.run(a,alg,budget,1);assert v[:7]==counts[:7] and nt==tr,(kind,len(a),alg,budget,v,counts);sv,st=s.run(a,alg,budget,1);assert sv==v and st==nt;_,rt=r.run(a,alg,budget,1);assert [q[:5] for q in rt]==[q[:5] for q in nt];assert alg==0 or [q[5] for q in rt]==[q[5] for q in nt];assert budget<0 or v[7]<=budget;safety.append(dict(kind=kind,n=len(a),algorithm=alg,budget=budget,fallback=v[5],partitions=v[4],depth=v[7],trace_match=True,release_trace_match=True,sanitizer_trace_match=True))
  for alg in (2,3):r.run(a,alg);s.run(a,alg)
 with (P/'safety_verification.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=list(safety[0]));w.writeheader();w.writerows(safety)
 for x in (c,r,s):x.close()
 print(json.dumps(dict(primary=len(results),traces=sum(x['trace_entries'] for x in results),safety=len(safety),forced_fallback=sum(x['fallback']>0 for x in safety),cases=len(cases),native_baseline_primary=372,native_baseline_safety=2*len(cases))),flush=True)
if __name__=='__main__':main()
