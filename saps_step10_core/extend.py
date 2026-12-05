import benchmark as b
import csv,json,hashlib,os,argparse
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
P=Path(__file__).resolve().parent
CORE=('saps_v1_corrected','saps_v2_p23','saps_v3_active','saps_v4','bm_split_end')
assert all(hashlib.sha256((P/f).read_bytes()).hexdigest()==h for f,h in json.loads((P/'SHA256SUMS.json').read_text()).items())
old=list(csv.DictReader((P/'runs.csv').open())); done={(r['root'],r['algorithm']) for r in old}; tasks=[]; roots=[]; seen=set()
for k in b.TRAIN+b.HOLD:
 for seed in ([20001] if k in b.D else range(20001,20031)):
  a=b.gen(k,10000,seed);h=b.digest(a);assert len(a)==10000 and h not in seen;seen.add(h)
  roots.append(dict(kind=k,n=10000,seed=seed,root=h,deterministic=k in b.D))
  missing=tuple(x for x in CORE if (h,x) not in done)
  if missing: tasks.append((k,10000,seed,h,missing))
b.write('core_inputs.csv',roots)
checkpoint=P/'extension.jsonl'
finished={r['root'] for r in map(json.loads,checkpoint.read_text().splitlines())} if checkpoint.exists() else set()
tasks=[t for t in tasks if t[3] not in finished]
parser=argparse.ArgumentParser();parser.add_argument('--batch',type=int,default=162);args=parser.parse_args();tasks=tasks[:args.batch]
print('batch groups',len(tasks),flush=True)
with ProcessPoolExecutor(max_workers=4) as ex,checkpoint.open('a') as f:
 futures=[ex.submit(b.job,t) for t in tasks]
 for i,fu in enumerate(as_completed(futures),1):
  rows=fu.result()
  f.write(''.join(json.dumps(r)+'\n' for r in rows));f.flush();os.fsync(f.fileno())
  if i%10==0 or i==len(tasks):print(i,'/',len(tasks),flush=True)
