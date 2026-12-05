import csv,json,math,statistics as st,platform
from pathlib import Path
from collections import defaultdict,Counter
from instrumented_sort import Metrics,digest,med3_index,ninther_index,dnf,heap,insertion
from baselines import hoare,split_end,sort_extended
from experiment import gen,TRAIN,HOLD
from sklearn.tree import DecisionTreeRegressor
import sklearn
P=Path(__file__).parent
A=[(p,q) for p in ('ninther','med3') for q in ('split_end','dnf','hoare')]
Z=(0,)*7
C=lambda c:sum(c.comparisons.values())
def part(a,l,r,c,i,feedback=True):
 m=r-l+1; p,q=A[i]; w=c.array_writes['partition']; v=c.comparisons['partition']; j=ninther_index(a,l,r,c) if p=='ninther' and m>40 else med3_index(a,l,(l+r)//2,r,c)
 if q=='hoare':
  c.swap(a,l,j,'pivot'); k=hoare(a,l,r,l,c); x,y=k+1,k
 else:
  c.ternary_partitions+=1; x,y=split_end(a,l,r,j,c) if q=='split_end' else dnf(a,l,r,a[j],c)
 L,R=x-l,r-y; E=m-L-R; assert 0<=L<m and 0<=R<m and E>=0
 h=lambda z:(z/m,abs(L-R)/max(1,L+R),E/m,(c.array_writes['partition']-w)/m,(c.comparisons['partition']-v)/m,i,1) if feedback else Z
 return [((l,x-1),h(L)),((y+1,r),h(R))]
def feat(m,d,b,h):return [math.log2(m),d,b,*h]
def write(name,rows):
 with (P/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def roots(kinds,sizes,seeds,seen):
 for k in kinds:
  for n in sizes:
   for seed in seeds:
    a=gen(k,n,seed);h=digest(a)
    if h not in seen:seen.add(h);yield k,n,seed,h,a
def outcome(a,i,budget):
 b=a.copy();c=Metrics();ch=part(b,0,len(b)-1,c,i);assert sorted(b)==sorted(a); immediate=C(c);total=immediate
 for (l,r),h in ch:
  child=b[l:r+1];expected=sorted(child);cc=sort_extended(child,'bm_split_end',depth_budget=budget-1);assert child==expected;total+=C(cc);b[l:r+1]=child
 assert b==sorted(a);return total,immediate

def collect():
 rows=[];out=[];raw=[];rr=[];seen=set();sn=set();checks=0
 for split,kinds,seeds in [('train',TRAIN,(11101,11102,11103)),('validation',TRAIN,(12101,12102)),('shift',HOLD,(13101,13102))]:
  for k,n,seed,root,a in roots(kinds,(512,2048),seeds,seen):
   rr.append(dict(root=root,split=split,kind=k,n=n,seed=seed));budget=2*(n.bit_length()-1)+2
   for tr in (0,1,2):
    def visit(b,d,h):
     nonlocal checks
     m=len(b)
     if m<64 or d>2:return
     key=digest(b)
     if d and key not in sn:
      sn.add(key);f=feat(m,d,budget-d,h);labels=[outcome(b,i,budget-d) for i in range(6)];rows.append(dict(case=key,root=root,split=split,kind=k,n=m,depth=d,**{f'f{i}':v for i,v in enumerate(f)},**{f'cost{i}':v[0] for i,v in enumerate(labels)}));raw.append(dict(case=key,keys=b.copy()))
      for i,(total,immediate) in enumerate(labels):out.append(dict(case=key,action=i,pivot=A[i][0],partition=A[i][1],total=total,immediate=immediate))
     if d==2:return
     copy=b.copy();c=Metrics();c0=Metrics();ch=part(b,0,m-1,c,tr);ch0=part(copy,0,m-1,c0,tr,False);assert b==copy and c.report()==c0.report();checks+=1
     for (l,r),hh in ch:visit(b[l:r+1],d+1,hh)
    visit(a.copy(),0,Z)
  print('collect',split,len(rows),flush=True)
 write('snapshots.csv',rows);write('actions.csv',out);write('roots.csv',rr)
 with (P/'arrays.jsonl').open('w') as f:
  for r in raw:f.write(json.dumps(r)+'\n')
 return rows,seen,checks

def export(model):
 t=model.tree_;return dict(left=t.children_left.tolist(),right=t.children_right.tolist(),feature=t.feature.tolist(),threshold=t.threshold.tolist(),value=t.value[:,:,0].tolist())
def predict(t,f):
 i=0
 while t['left'][i]!=-1:i=t['left'][i] if f[t['feature'][i]]<=t['threshold'][i] else t['right'][i]
 return t['value'][i]
def fit(rows):
 train=[r for r in rows if r['split']=='train'];models={};report={};pred=[]
 for name,width in [('size_depth',3),('feedback',10)]:
  model=DecisionTreeRegressor(max_depth=4,min_samples_leaf=15,random_state=2026).fit([[r[f'f{i}'] for i in range(width)] for r in train],[[r[f'cost{i}']/r['cost0'] for i in range(6)] for r in train]);t=export(model);models[name]=t
  for split in ('train','validation','shift'):
   rr=[r for r in rows if r['split']==split];group=defaultdict(list);errors=[]
   for r in rr:
    p=predict(t,[r[f'f{i}'] for i in range(width)]);a=[r[f'cost{i}'] for i in range(6)];i=min(range(6),key=lambda i:p[i]);g=100*(1-a[i]/a[0]);group[r['root']].append(g);errors.extend(abs(p[j]*a[0]/a[j]-1)*100 for j in range(6));pred.append(dict(case=r['case'],root=r['root'],split=split,model=name,selected=i,gain=g,oracle_gain=100*(1-min(a)/a[0])))
   report[name+'/'+split]=dict(relative_cost_mape=st.mean(errors),parent_gain=st.mean(st.mean(v) for v in group.values()),parents=len(group),states=len(rr))
 write('predictions.csv',pred);(P/'trees.json').write_text(json.dumps(models));return models,report

def sort_v3(a,t=None,threshold=512,margin=.01,depth_budget=None):
 c=Metrics();n=len(a);budget=2*(n.bit_length()-1)+2 if n else 0;budget=budget if depth_budget is None else depth_budget;stats=Counter()
 def visit(l,r,d,h,stack):
  if l<=r:c.max_stack_depth=max(c.max_stack_depth,stack)
  while r-l+1>24:
   m=r-l+1
   if d>=budget:c.fallback_calls+=1;heap(a,l,r,c);return
   i=0
   if t is not None and h[-1] and m>=threshold:
    stats['decisions']+=1;p=predict(t,feat(m,d,budget-d,h));j=min(range(6),key=lambda i:p[i]);i=j if p[0]-p[j]>margin else 0
   stats['changed']+=i!=0;c.partitions+=1;c.max_partition_depth=max(c.max_partition_depth,d+1);ch=part(a,l,r,c,i);ch.sort(key=lambda z:z[0][1]-z[0][0]);d+=1
   (x,y),hh=ch[0]
   if x<=y:visit(x,y,d,hh,stack+1)
   (l,r),h=ch[1]
  insertion(a,l,r,c)
 visit(0,n-1,0,Z,1);return c,stats

def calibrate(models,seen):
 criteria=dict(calibration_gain_min=1.,development_gain_min=1.,max_family_loss=5.,require_active=True,objective='equal family-size mean paired comparison savings');(P/'acceptance.json').write_text(json.dumps(criteria,indent=2))
 configs={'disabled':(None,0,0.)}
 for name,t in models.items():
  for threshold in (128,512,2048):
   for margin in (0.,.02):configs[f'{name}_{threshold}_{margin}']=(t,threshold,margin)
 rows=[];rr=[]
 def evaluate(split,seeds,names):
  for k,n,seed,h,a in roots(TRAIN+HOLD,(1024,4096),seeds,seen):
   rr.append(dict(split=split,kind=k,n=n,seed=seed,root=h));expected=sorted(a);b=a.copy();ref=sort_extended(b,'bm_split_end');assert b==expected
   for name in names:
    b=a.copy();c,s=sort_v3(b,*configs[name]);assert b==expected
    if name=='disabled':assert c.report()==ref.report()
    rows.append(dict(split=split,root=h,kind=k,n=n,seed=seed,policy=name,comparisons=C(c),reference=C(ref),gain=100*(1-C(c)/C(ref)),writes=sum(c.array_writes.values()),changed=s['changed'],decisions=s['decisions'],fallback=c.fallback_calls))
 def score(split,name):
  r=[r for r in rows if r['split']==split and r['policy']==name];by=defaultdict(list);fam=defaultdict(list)
  for x in r:by[(x['kind'],x['n'])].append(x['gain']);fam[x['kind']].append(x['gain'])
  return dict(gain=st.mean(st.mean(v) for v in by.values()),families={k:st.mean(v) for k,v in fam.items()},n=len(r),changed=sum(x['changed'] for x in r),wins=sum(x['gain']>0 for x in r),ties=sum(x['gain']==0 for x in r),losses=sum(x['gain']<0 for x in r))
 evaluate('calibration',(14101,14102),list(configs));rank=sorted([(k,score('calibration',k)) for k in configs],key=lambda z:z[1]['gain'],reverse=True);active=next(k for k,s in rank if k.startswith('feedback'));size=next(k for k,s in rank if k.startswith('size_depth'));print('ranking',[(k,round(s['gain'],3)) for k,s in rank],flush=True)
 evaluate('development',(15101,15102),['disabled',active,size]);dev=score('development',active);cal=score('calibration',active);accepted=cal['gain']>=1 and dev['gain']>=1 and min(dev['families'].values())>=-5 and dev['changed']>0
 write('calibration_runs.csv',rows);write('calibration_roots.csv',rr);return dict(ranking=rank,feedback_selected=active,size_selected=size,development={k:score('development',k) for k in ['disabled',active,size]},accepted=accepted,runs=len(rows),roots=len(rr))
if __name__=='__main__':
 rows,seen,checks=collect();models,pred=fit(rows);print('prediction',pred,flush=True);cal=calibrate(models,seen);summary=dict(python=platform.python_version(),sklearn=sklearn.__version__,snapshots=dict(Counter(r['split'] for r in rows)),parents={s:len({r['root'] for r in rows if r['split']==s}) for s in ('train','validation','shift')},actions=len(rows)*6,feedback_checks=checks,prediction=pred,calibration=cal);(P/'summary.json').write_text(json.dumps(summary,indent=2))
