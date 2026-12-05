"""Replay archived cases without retraining or changing the frozen algorithms."""
import ast,csv,json,hashlib,sys
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent;F=P/'frozen';sys.path.insert(0,str(F))
import research as R
from experiment import gen
from saps_v2 import Policy,sort_v2
from baselines import sort_extended
nodes=[n for n in ast.parse((F/'refine.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name in ('choose','run')]
ns={k:getattr(R,k) for k in ('Metrics','C','Z','feat','part','heap','insertion')};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(F/'refine.py'),'exec'),ns)
v2=Policy(**json.loads((F/'candidate_policies.json').read_text())['p23']);v3=json.loads((F/'trees.json').read_text())['feedback'];policies=json.loads((F/'policies.json').read_text());counts=Counter();results=[]
for row in csv.DictReader(open(P/'historical'/'v4_runs.csv')):
 a=gen(row['kind'],int(row['n']),int(row['seed']));assert R.digest(a)==row['root'];b=a.copy();c=R.C(sort_extended(b,'bm_split_end'));assert c==int(row['reference'])
 cost,changed=ns['run'](a,*policies[row['policy']]);assert a==b and cost==int(row['cost']) and changed==int(row['changed']);counts['v4_policy_replays']+=1
for row in csv.DictReader(open(P/'historical'/'v3_active.csv')):
 a=gen(row['kind'],int(row['n']),int(row['seed']));assert R.digest(a)==row['root'];b=a.copy();ref=R.C(sort_extended(b,'bm_split_end'));c,s=R.sort_v3(a,v3,512,.02);assert a==b and R.C(c)==int(row['comparisons']) and ref==int(row['reference']) and s['changed']==int(row['changed']);counts['v3_active_replays']+=1
# Test every action on small arrays with actual partition execution, not just insertion cutoff.
import itertools
for n in range(2,8):
 for a0 in itertools.product(range(3),repeat=n):
  for action in range(6):
   a=list(a0);c=R.Metrics();children=R.part(a,0,n-1,c,action);assert sorted(a)==sorted(a0)
   (l,r),h=children[0];(s,t),hh=children[1];L=a[l:r+1];M=a[r+1:s];U=a[s:t+1];assert len(L)<n and len(U)<n and len(L)+len(M)+len(U)==n
   assert not L or not U or max(L)<=min(U)
   if M:assert len(set(M))==1 and (not L or max(L)<M[0]) and (not U or min(U)>M[0])
   counts['exhaustive_action_checks']+=1
# Force v4 budget using a test-only AST override of the single budget assignment;
# source and deployed policy remain unchanged. Verify all else executes verbatim.
class BudgetOverride(ast.NodeTransformer):
 def visit_Assign(self,node):
  if any(isinstance(t,ast.Name) and t.id=='budget' for t in node.targets):node.value=ast.Name(id='TEST_BUDGET',ctx=ast.Load())
  return node
module=ast.fix_missing_locations(BudgetOverride().visit(ast.Module(body=[n for n in ast.parse((F/'refine.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name in ('choose','run')],type_ignores=[])))
ns2={k:getattr(R,k) for k in ('Metrics','C','Z','feat','part','heap','insertion')};exec(compile(module,'test_only_budget_override','exec'),ns2)
observed=Counter();origpart=ns2['part'];origheap=ns2['heap']
def wp(a,l,r,c,i):
 d=sys._getframe(1).f_locals['d'];assert d<ns2['TEST_BUDGET'];observed['partitions']+=1;return origpart(a,l,r,c,i)
def wh(a,l,r,c):observed['fallback']+=1;return origheap(a,l,r,c)
ns2['part']=wp;ns2['heap']=wh
for budget in (0,1,2):
 ns2['TEST_BUDGET']=budget
 for k in R.TRAIN+R.HOLD:
  a=gen(k,257,190907);e=sorted(a);observed.clear();cost,changed=ns2['run'](a,*policies['10_1.0_128']);assert a==e
  if budget==0:assert observed['fallback']==1 and observed['partitions']==0
  counts['v4_test_only_guard']+=1
(P/'history_audit.json').write_text(json.dumps(dict(counts=counts,total=sum(counts.values())),indent=2));print(dict(counts),flush=True)
