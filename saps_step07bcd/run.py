import csv,json,random,statistics as st
from collections import Counter
from pathlib import Path
from experiment import gen,pilot,action,TRAIN,HOLD,SAMPLES
from instrumented_sort import Metrics,digest,indices,ninther_index,dnf
from baselines import hoare,split_end
P=Path(__file__).parent
def write(name,rows):
 with (P/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def snapshots(a,part):
 for depth in range(1,4):
  m=len(a);c=Metrics();p=ninther_index(a,0,m-1,c); before=sorted(a)
  if part=='hoare':
   c.swap(a,0,p,'pivot');j=hoare(a,0,m-1,0,c);children=[a[:j+1],a[j+1:]];assert max(children[0])<=min(children[1])
  else:
   v=a[p];x,y=split_end(a,0,m-1,p,c) if part=='split_end' else dnf(a,0,m-1,v,c);children=[a[:x],a[y+1:]];assert all(z<v for z in a[:x]) and all(z==v for z in a[x:y+1]) and all(z>v for z in a[y+1:])
  assert sorted(a)==before and all(len(b)<m for b in children)
  a=max(children,key=len)
  if len(a)<64:break
  yield depth,a.copy()
def local(a,ix):
 c=Metrics();counts=Counter(c.cmp(a[i],a[i+1],'pilot') for i in ix);n=len(ix)
 return abs(counts[-1]-counts[1])/n,counts[0]/n,n

def main():
 cases=[];actions=[];roots=[];raw=[];seen=set();rootseen=set()
 for split,kinds,seeds in [('train',TRAIN,range(6101,6104)),('validation',TRAIN,range(7101,7103)),('shift',HOLD,range(8101,8103))]:
  for kind in kinds:
   for n in (512,1024):
    for seed in seeds:
     a=gen(kind,n,seed);root=digest(a)
     if root in rootseen:continue
     rootseen.add(root);roots.append(dict(root=root,split=split,kind=kind,n=n,seed=seed))
     for trajectory in ('hoare','split_end','dnf'):
      for depth,b in snapshots(a.copy(),trajectory):
       h=digest(b)
       if h in seen:continue
       seen.add(h);m=len(b);rng=random.Random(int(h[:16],16));ix=rng.sample(range(m),17);adj=rng.sample(range(m-1),17)
       p9=pilot(b,ix[:9]);p17=pilot(b,ix);d9,e9,c9=local(b,adj[:9]);d17,e17,c17=local(b,adj)
       f=Counter(b);true=sum(v*(v-1) for v in f.values())/(m*(m-1));td=abs(sum(x<y for x,y in zip(b,b[1:]))-sum(x>y for x,y in zip(b,b[1:])))/(m-1);te=sum(x==y for x,y in zip(b,b[1:]))/(m-1)
       cases.append(dict(case=h,root=root,split=split,kind=kind,n=m,depth=depth,trajectory=trajectory,true_collision=true,true_direction=td,true_adj_equal=te,local9=d9,local17=d17,eq9=e9,eq17=e17,local9_cmp=c9,local17_cmp=c17,**{'p9_'+k:v for k,v in p9.items()},**{'p17_'+k:v for k,v in p17.items()}));raw.append(dict(case=h,keys=b))
       for s in SAMPLES:
        for design in ('random','spaced'):
         ix2=random.Random(int(h[16:32],16)+s).sample(range(m),s) if design=='random' else indices(0,m-1,s)
         for part in ('hoare','dnf','split_end'):
          actions.append(dict(case=h,size=s,design=design,partition=part,**action(b,ix2,part)))
  print(split,len(cases),len(actions),flush=True)
 write('roots.csv',roots);write('snapshots.csv',cases);write('actions.csv',actions)
 with (P/'arrays.jsonl').open('w') as f:
  for r in raw:f.write(json.dumps(r)+'\n')
if __name__=='__main__':main()
