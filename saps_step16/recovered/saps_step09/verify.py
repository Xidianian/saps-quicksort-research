import ast,json,itertools,random,sys,subprocess,platform
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent; F=P/'frozen';sys.path.insert(0,str(F))
import research as R
from baselines import ALL,sort_extended
from instrumented_sort import Metrics
from saps_v2 import sort_v2,Policy
from experiment import gen,TRAIN,HOLD
nodes=[n for n in ast.parse((F/'refine.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name in ('choose','run')]
ns={k:getattr(R,k) for k in ('Metrics','C','Z','feat','part','heap','insertion')};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(F/'refine.py'),'exec'),ns)
v2=Policy(**json.loads((F/'candidate_policies.json').read_text())['p23']);v3=json.loads((F/'trees.json').read_text())['feedback'];v4=json.loads((F/'policies.json').read_text())['10_1.0_128']
names=list(ALL)+['saps_v2_p23','saps_v3_active','saps_v4']; counts=Counter(); rng=random.Random(190901); native=[]
def run(a,name,budget=None):
 if name=='saps_v2_p23':return sort_v2(a,v2,depth_budget=budget)[0]
 if name=='saps_v3_active':return R.sort_v3(a,v3,512,.02,depth_budget=budget)[0]
 if name=='saps_v4':return ns['run'](a,*v4)
 return sort_extended(a,name,seed=190902,depth_budget=budget)
def test(a,stage):
 e=sorted(a)
 for name in names:
  b=a.copy();c=run(b,name);assert b==e,(stage,name,a)
  if name!='saps_v4':assert sum(c.array_writes.values())>=2*sum(c.swaps.values())
  counts[stage+':'+name]+=1
 native.append(a)
for n in range(8):
 for a in itertools.product(range(3),repeat=n):test(list(a),'exhaustive')
print('exhaustive complete',flush=True)
for n in range(9,41):
 for trial in range(20):
  a=[rng.randrange(5) for _ in range(n)]
  for i in range(6):
   b=[-999]+a+[999];x=b.copy();c=Metrics();d=Metrics();ch=R.part(b,1,n,c,i);R.part(x,1,n,d,i,False)
   assert b==x and c.report()==d.report() and b[0]==-999 and b[-1]==999 and sorted(b[1:-1])==sorted(a)
   (l,r),h=ch[0];(s,t),hh=ch[1];left=b[l:r+1];right=b[s:t+1];mid=b[r+1:s];assert len(left)<n and len(right)<n
   assert not left or not right or max(left)<=min(right)
   if mid:assert len(set(mid))==1 and (not left or max(left)<mid[0]) and (not right or min(right)>mid[0])
   assert h[-1]==hh[-1]==1 and abs(h[0]-len(left)/n)<1e-12 and abs(hh[0]-len(right)/n)<1e-12
   counts['partition_feedback']+=1
for n in (0,1,23,24,25,39,40,41,63,64,127,128,129,511,512,513,2047,2048,2049):
 for k in TRAIN+HOLD:test(gen(k,n,190903),'boundary')
for j in range(100):
 n=rng.randrange(0,800);k=rng.choice([1,2,3,8,64,100000]);test([rng.randrange(-k,k+1) for _ in range(n)],'randomized')
print('boundary/random complete',flush=True)
for name in names:
 if name in ('first','median3','median9','ninther','native_python_ordering','saps_v4'):continue
 for k in TRAIN+HOLD:
  for budget in (0,1,2):
   a=gen(k,257,190904);e=sorted(a);c=run(a,name,budget);assert a==e and c.max_partition_depth<=budget
   if budget==0:assert c.fallback_calls==1 and c.partitions==0
   counts['forced_guard:'+name]+=1
obs=Counter();origpart=ns['part'];origheap=ns['heap']
def wp(a,l,r,c,i):
 d=sys._getframe(1).f_locals['d'];obs['max_depth']=max(obs['max_depth'],d+1);obs['partitions']+=1;obs['nondefault']+=i!=0;return origpart(a,l,r,c,i)
def wh(a,l,r,c):obs['fallback']+=1;return origheap(a,l,r,c)
for k in TRAIN+HOLD:
 for n in (1024,4096,8192):
  a=gen(k,n,190905);b=a.copy();ns['part']=origpart;ns['heap']=origheap;expected=ns['run'](b,*v4);ns['part']=wp;ns['heap']=wh;obs['max_depth']=0;actual=ns['run'](a,*v4);assert a==b==sorted(b) and actual==expected and obs['max_depth']<=2*(n.bit_length()-1)+2;counts['v4_observed']+=1
ns['part']=origpart;ns['heap']=origheap
for k in TRAIN+HOLD:
 for n in (25,128,512,2048):
  a=gen(k,n,190906);b=a.copy();ref=R.C(sort_extended(b,'bm_split_end'));x=a.copy();c,_=sort_v2(x,Policy(threshold=10**12));y=a.copy();d,_=R.sort_v3(y,None);z=a.copy();cost,_=ns['run'](z,{'action':0},128);assert x==y==z==b and R.C(c)==R.C(d)==cost==ref;counts['disabled_equivalence']+=1
subprocess.run(['g++','-O2','-std=c++17',str(F/'native.cpp'),'-o',str(P/'native_pdq')],check=True)
text=''.join(str(len(a))+' '+ ' '.join(map(str,a))+'\n' for a in native);out=subprocess.run([str(P/'native_pdq')],input=text,text=True,capture_output=True,check=True).stdout.splitlines();assert len(out)==len(native) and all(int(x)>=0 for x in out);counts['native_pdq']=len(out)
report=dict(counts=dict(counts),observed_v4=dict(obs),algorithms=names,python=sys.version,platform=platform.platform());(P/'report.json').write_text(json.dumps(report,indent=2));print('PASS',sum(counts.values()),dict(obs),flush=True)
