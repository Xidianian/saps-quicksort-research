import csv,json,hashlib,statistics,collections,pathlib, numpy as np
P=pathlib.Path(__file__).resolve().parent
read=lambda f:list(csv.DictReader(open(P/f)))
m=read('manifest.csv');raw=read('raw.csv');counts=read('counts.csv');p=read('paired.csv');s=json.load(open(P/'schedule.json'));a=np.load(P/'inputs.npz');times=collections.defaultdict(list);blocks=collections.defaultdict(list)
for r in raw:
 assert int(r['correct'])==1 and int(r['ns'])>0 and int(r['cpu_before'])==int(r['cpu_after'])==0
 if int(r['rep'])>=0:times[int(r['id']),int(r['algorithm'])].append(int(r['ns']))
assert len(times)==728 and all(len(v)==10 for v in times.values())
for r in m:
 i=int(r['id']); assert hashlib.sha256(a[str(i)].tobytes()).hexdigest()==r['sha256']; vals=[statistics.median(times[i,k]) for k in range(4)];assert all(float(p[i][k])==v for k,v in zip(['BM','SAPS','std_sort','PDQsort'],vals)); save=100*(1-vals[1]/vals[0]);assert abs(float(p[i]['saving'])-save)<1e-10
 if r['group']=='static':blocks[int(r['seed'])].append(save)
assert len(blocks)==10 and all(len(v)==16 for v in blocks.values());b=[statistics.mean(v) for v in blocks.values()];rng=np.random.default_rng(34201);ci=np.percentile([statistics.mean(b[j] for j in row) for row in rng.integers(0,10,(10000,10))],[2.5,97.5]);summary=json.load(open(P/'summary.json'));assert abs(statistics.mean(b)-summary['static_mean'])<1e-10 and np.allclose(ci,summary['static_ci'])
prior=set();fields={'root','case_id','input_sha256','root_sha256','input_hash','fingerprint'}
for name in ['07','07bcd','08','08f_j','08k_o','09','10','10_core','11','12','19','20_complete']:
 for f in (P.parent/f'saps_step{name}').rglob('*.csv'):
  with f.open() as h:
   d=csv.DictReader(h);keys=fields.intersection(d.fieldnames or []);
   if keys:
    for r in d:
     for k in keys:
      v=r.get(k) or ''
      if len(v)==64 and all(x in '0123456789abcdef' for x in v):prior.add(v)
overlap=[]
for r in m:
 digest=hashlib.sha256(json.dumps(a[r['id']].tolist(),separators=(',',':')).encode()).hexdigest()
 if digest in prior:overlap.append(r['id'])
print('Separate median/seed-block reproduction passed:',statistics.mean(b),ci.tolist());print('Historical hashes screened:',len(prior),'overlapping case IDs:',overlap);print('Counts',len(counts));print('Unique integer arrays',len(set(r['sha256'] for r in m)));print('Target hits',len(read('target_hits.csv')))
