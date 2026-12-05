import sys,csv,random,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'frozen'))
from experiment import gen,TRAIN,HOLD
from instrumented_sort import digest
S=P.parent/'saps_step18';checks=json.loads((S/'package_sha256.json').read_text());bad=[k for k,v in checks.items() if not (S/k).exists() or hashlib.sha256((S/k).read_bytes()).hexdigest()!=v];assert not bad,bad
assert hashlib.sha256((P/'native18.cpp').read_bytes()).hexdigest()==checks['native18.cpp']
prior=set(); sources=[]
for d in [P.parent/f'saps_step{x}' for x in ('07','07bcd','08','08f_j','08k_o','09','10','10_core','11','12')]+[S/'project_files',P.parent/'saps_step16'/'recovered']:
 for f in d.rglob('*.csv'):
  with f.open() as h:
   reader=csv.DictReader(h);cols=[c for c in (reader.fieldnames or []) if c in ('root','case_id','input_sha256','root_sha256','input_hash','fingerprint')];
   if not cols:continue
   sources.append(str(f.relative_to(P.parent)))
   for r in reader:
    for c in cols:
     v=r.get(c,'') or ''
     if len(v)==64 and all(t in '0123456789abcdef' for t in v):prior.add(v)
D={'sorted','reversed','organ_pipe','sawtooth','all_equal','alternating'}
seen=set();rng=random.Random(31001)
for name,pilot in [('pilot',True),('main',False)]:
 rows=[];arrs={}
 for kind in TRAIN+HOLD:
  if pilot and kind in D:continue
  for seed in ([29901] if pilot else [30001] if kind in D else range(30001,30031)):
   a=gen(kind,10000,seed);h=digest(a);assert len(a)==10000 and h not in seen;seen.add(h);assert kind in D or h not in prior,(kind,seed);i=len(rows);arrs[i]=a;rows.append(dict(id=i,kind=kind,n=len(a),seed=seed,root=h,deterministic=int(kind in D),historical_overlap=int(h in prior)))
 order=list(range(len(rows)));rng.shuffle(order)
 with (P/f'{name}_manifest.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 with (P/f'{name}_input.txt').open('w') as f:
  for i in order:
   f.write(f'{i} 10000\n'+ ' '.join(map(str,arrs[i]))+'\n')
   for rep in range(-1,10):a=list(range(4));rng.shuffle(a);f.write(' '.join(map(str,a))+'\n')
 print(name,len(rows),'overlap',sum(r['historical_overlap'] for r in rows))
(P/'prior_screen.json').write_text(json.dumps(dict(step18_verified=len(checks),historical_unique_hashes=len(prior),sources=sources),indent=2))
