import csv,json,statistics as st
from collections import defaultdict,Counter
from pathlib import Path
from research import part,feat,outcome,roots,C,Z,Metrics,sort_extended,TRAIN,HOLD,digest,heap,insertion
P=Path(__file__).parent
def read(n):return list(csv.DictReader(open(P/n)))
def write(n,r):
 with open(P/n,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
old=[dict(r,**{f'f{i}':float(r[f'f{i}']) for i in range(10)},**{f'cost{i}':int(r[f'cost{i}']) for i in range(6)}) for r in read('snapshots.csv')]; lookup={r['case']:r for r in old}
audit=[]
for p in read('predictions.csv'):
 r=lookup[p['case']]; a=int(p['selected']); c=[r[f'cost{i}'] for i in range(6)];audit.append(dict(split=p['split'],model=p['model'],root=r['root'],case=r['case'],action=a,gain=1-c[a]/c[0],regret=(c[a]-min(c))/c[0],oracle_gain=1-min(c)/c[0]))
write('regret.csv',audit)
for s in ['validation','shift']:
 q=[r for r in audit if r['split']==s and r['model']=='feedback']; z=[r for r in q if r['action']]; print('audit',s,len(q),len(z),sum(r['gain']<0 for r in z),sum(r['gain']>0 for r in z),st.mean(r['regret'] for r in q),flush=True)
def train(rows,depth=3,penalty=1.,width=10):
 weights=Counter(r['root'] for r in rows)
 data=[([r[f'f{i}'] for i in range(width)],[r[f'cost{i}']/r['cost0']-1 for i in range(6)],1/weights[r['root']]) for r in rows]
 def leaf(q):
  w=sum(z[2] for z in q); v=[sum(z[2]*(z[1][a]+penalty*max(0,z[1][a])) for z in q) for a in range(6)]; a=min(range(6),key=lambda a:v[a]);return a,v[a]
 def build(q,d):
  a,c=leaf(q); best=None
  if d:
   for j in range(width):
    vals=sorted(set(z[0][j] for z in q)); cuts=[(vals[i-1]+vals[i])/2 for i in range(1,len(vals))] if len(vals)<12 else [vals[int(len(vals)*k/12)] for k in range(1,12)]
    for t in cuts:
     l=[z for z in q if z[0][j]<=t];r=[z for z in q if z[0][j]>t]
     if min(len(l),len(r))<20:continue
     loss=leaf(l)[1]+leaf(r)[1]+.005
     if loss<c and (best is None or loss<best[0]):best=(loss,j,t,l,r)
  if best is None:return {'action':a}
  _,j,t,l,r=best;return {'feature':j,'threshold':t,'left':build(l,d-1),'right':build(r,d-1)}
 return build(data,depth)
def choose(t,f):
 while 'action' not in t:t=t['left'] if f[t['feature']]<=t['threshold'] else t['right']
 return t['action']
def run(a,t,threshold=128,collect=None):
 c=Metrics();n=len(a);budget=2*(n.bit_length()-1)+2 if n else 0;changes=0
 def visit(l,r,d,h):
  nonlocal changes
  while r-l+1>24:
   m=r-l+1
   if d>=budget:c.fallback_calls+=1;heap(a,l,r,c);return
   f=feat(m,d,budget-d,h);i=choose(t,f) if h[-1] and m>=threshold else 0
   if collect is not None and d and m>=64:collect(a[l:r+1],f,d,budget-d,i)
   changes+=i!=0;c.partitions+=1;ch=part(a,l,r,c,i);ch.sort(key=lambda z:z[0][1]-z[0][0]);d+=1
   (x,y),hh=ch[0]
   if x<=y:visit(x,y,d,hh)
   (l,r),h=ch[1]
  insertion(a,l,r,c)
 visit(0,n-1,0,Z);return C(c),changes
seedtree=train([r for r in old if r['split']=='train'],penalty=.5)
seen=set(r['root'] for r in old); sn=set();new=[];raw=[];rootlog=[]
for k,n,seed,h,a in roots(TRAIN+HOLD,(1024,4096),(16101,),seen):
 rootlog.append(dict(root=h,kind=k,n=n,seed=seed)); expected=sorted(a)
 def capture(b,f,d,budget,i):
  key=(h,digest(b),tuple(f))
  if key in sn:return
  sn.add(key); costs=[outcome(b,j,budget)[0] for j in range(6)]; idx=len(new);new.append(dict(case=idx,root=h,kind=k,n=len(b),depth=d,chosen=i,**{f'f{j}':v for j,v in enumerate(f)},**{f'cost{j}':v for j,v in enumerate(costs)}));raw.append(dict(case=idx,keys=b))
 run(a,seedtree,128,capture);assert a==expected
write('on_policy.csv',new);write('on_policy_roots.csv',rootlog)
with open(P/'on_policy_arrays.jsonl','w') as f:
 for r in raw:f.write(json.dumps(r)+'\n')
print('on-policy',len(rootlog),len(new),flush=True)
training=[r for r in old if r['split']=='train']+new
configs={f'{width}_{p}_{m}':(train(training,penalty=p,width=width),m) for width in (3,10) for p in (0.,1.) for m in (128,512)}
configs['disabled']=({'action':0},128)
(P/'policies.json').write_text(json.dumps(configs))
results=[]
def evaluate(split,seeds,names,sizes):
 for k,n,seed,h,a in roots(TRAIN+HOLD,sizes,seeds,seen):
  b=a.copy();ref=C(sort_extended(b,'bm_split_end'));assert b==sorted(a)
  for name in names:
   x=a.copy();cost,changes=run(x,*configs[name]);assert x==b
   if name=='disabled':assert cost==ref
   results.append(dict(split=split,root=h,kind=k,n=n,seed=seed,policy=name,cost=cost,reference=ref,gain=100*(1-cost/ref),changed=changes))
def score(s,name):
 q=[r for r in results if r['split']==s and r['policy']==name];g=defaultdict(list);fam=defaultdict(list)
 for r in q:g[(r['kind'],r['n'])].append(r['gain']);fam[r['kind']].append(r['gain'])
 return dict(gain=st.mean(st.mean(v) for v in g.values()),changed=sum(r['changed'] for r in q),n=len(q),families={k:st.mean(v) for k,v in fam.items()})
evaluate('calibration',(17101,17102),list(configs),(2048,8192));rank={k:score('calibration',k) for k in configs};active=[k for k in configs if k.startswith('10_') and rank[k]['changed']];selected=max(active,key=lambda k:rank[k]['gain']) if active else 'disabled'; control=max([k for k in configs if k.startswith('3_')],key=lambda k:rank[k]['gain']);print('ranking',[(k,v['gain'],v['changed']) for k,v in rank.items()],flush=True)
evaluate('development',(18101,18102),list(dict.fromkeys([selected,control,'disabled'])),(2048,8192));dev={k:score('development',k) for k in dict.fromkeys([selected,control,'disabled'])};s=dev[selected];accepted=rank[selected]['gain']>=1 and s['gain']>=1 and min(s['families'].values())>=-5 and s['changed']>0
write('runs.csv',results); summary=dict(on_policy_roots=len(rootlog),on_policy_states=len(new),ranking=rank,selected=selected,control=control,development=dev,accepted=accepted,runs=len(results));(P/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary),flush=True)
