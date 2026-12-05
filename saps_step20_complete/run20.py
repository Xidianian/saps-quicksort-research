import sys,csv,random,hashlib,subprocess,json
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'frozen'))
from experiment import gen,TRAIN,HOLD
from instrumented_sort import digest
D={'sorted','reversed','organ_pipe','sawtooth','all_equal','alternating'}
prior=set()
for d in [P.parent/f'saps_step{x}' for x in ('07','07bcd','08','08f_j','08k_o','09','10','10_core','11','12','19')]:
 for f in d.rglob('*.csv'):
  with f.open() as h:
   rd=csv.DictReader(h);cols=[c for c in (rd.fieldnames or []) if c in ('root','case_id','input_sha256','root_sha256','input_hash','fingerprint')]
   if not cols:continue
   for r in rd:
    for c in cols:
     v=r.get(c,'') or ''
     if len(v)==64 and all(t in '0123456789abcdef' for t in v):prior.add(v)
def writecsv(path,rows):
 with path.open('w') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
for n in map(int,sys.argv[1:]):
 rows=[];rng=random.Random(31001);seen=set();folder=P/str(n);folder.mkdir(exist_ok=True)
 for kind in TRAIN+HOLD:
  for seed in ([30001] if kind in D else range(30001,30031)):rows.append(dict(id=len(rows),kind=kind,n=n,seed=seed,deterministic=int(kind in D)))
 order=list(range(len(rows)));rng.shuffle(order);schedule={}
 with (folder/'input.txt').open('w') as f,(folder/'counts_input.txt').open('w') as g:
  for i in order:
   r=rows[i];a=gen(r['kind'],n,r['seed']);h=digest(a);assert len(a)==n and h not in seen;seen.add(h);assert r['deterministic'] or h not in prior,(r,h);r.update(root=h,historical_overlap=int(h in prior));s=' '.join(map(str,a))+'\n';f.write(f'{i} {n}\n'+s);schedule[i]=[]
   for rep in range(-1,10):
    alg=list(range(4));rng.shuffle(alg);schedule[i].append(alg);f.write(' '.join(map(str,alg))+'\n')
   for alg in (0,1):g.write(f'{alg} {n} -1 0\n'+s)
 writecsv(folder/'manifest.csv',rows);(folder/'schedule.json').write_text(json.dumps({'order':order,'algorithms':schedule}));(folder/'manifest_sha256.txt').write_text('\n'.join(f'{hashlib.sha256((folder/x).read_bytes()).hexdigest()}  {x}' for x in ['manifest.csv','schedule.json'])+'\n');print(n,'manifest frozen',len(rows),'prior hashes',len(prior),flush=True)
 with (folder/'input.txt').open() as f,(folder/'raw.csv').open('w') as o,(folder/'timing_stderr.txt').open('w') as e:subprocess.run(['taskset','-c','0',str(P/'timing20')],stdin=f,stdout=o,stderr=e,check=True)
 print(n,'timed finished',flush=True)
 with (folder/'counts_input.txt').open() as f,(folder/'counts_raw.txt').open('w') as o,(folder/'count_stderr.txt').open('w') as e:subprocess.run(['taskset','-c','0',str(P/'counted20')],stdin=f,stdout=o,stderr=e,check=True)
 lines=(folder/'counts_raw.txt').read_text().splitlines();assert len(lines)==372;out=[]
 for j,line in enumerate(lines):
  v=list(map(int,line.split()));assert len(v)==10 and v[0]==1 and v[-1]==0 and v[2]>=2*v[3] and v[8]<=2*(n.bit_length()-1)+2;out.append(dict(id=order[j//2],algorithm=j%2,correct=v[0],comparisons=v[1],writes=v[2],swaps=v[3],sample_writes=v[4],partitions=v[5],fallback=v[6],changes=v[7],depth=v[8]))
 writecsv(folder/'counts.csv',out);print(n,'counts finished',flush=True)
 (folder/'input.txt').unlink();(folder/'counts_input.txt').unlink()
