import csv,json,random,hashlib,subprocess,sys,os,time
from pathlib import Path
P=Path(__file__).resolve().parent; F=P/'1000000'; N=1000000
sys.path.insert(0,str(P/'frozen'))
from experiment import gen,TRAIN,HOLD
from instrumented_sort import digest
D={'sorted','reversed','organ_pipe','sawtooth','all_equal','alternating'}
rows=[];rng=random.Random(31001)
for kind in TRAIN+HOLD:
 for seed in ([30001] if kind in D else range(30001,30031)):rows.append(dict(id=len(rows),kind=kind,n=N,seed=seed,deterministic=int(kind in D)))
order=list(range(186));rng.shuffle(order);schedule={i:[rng.sample(range(4),4) for _ in range(11)] for i in []}
for i in order:
 schedule[i]=[]
 for _ in range(11):
  a=list(range(4));rng.shuffle(a);schedule[i].append(a)
def read(p):return list(csv.DictReader(p.open())) if p.exists() else []
def append(p,rr):
 with p.open('a') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]));
  if f.tell()==0:w.writeheader()
  w.writerows(rr);f.flush();os.fsync(f.fileno())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
mode=sys.argv[1];limit=int(sys.argv[2]) if len(sys.argv)>2 else 186
if mode=='prepare':
 p=F/'preparation.csv';old=read(p);k=len(old)
 for i in order[k:k+limit]:
  r=rows[i];a=gen(r['kind'],N,r['seed']);r['root']=digest(a);assert len(a)==N;(F/'inputs'/f'{i}.txt').write_text(' '.join(map(str,a))+'\n');append(p,[r]);print('prepared',i,flush=True)
 allrows=read(p)
 if len(allrows)==186:
  prior=set()
  for d in [P.parent/f'saps_step{x}' for x in ('07','07bcd','08','08f_j','08k_o','09','10','10_core','11','12','19')]+[P/'1000',P/'100000']:
   for f in d.rglob('*.csv'):
    with f.open() as h:
     rd=csv.DictReader(h);cols=[c for c in rd.fieldnames or [] if c in ('root','case_id','input_sha256','root_sha256','input_hash','fingerprint')]
     if not cols:continue
     for r in rd:
      for c in cols:
       v=r.get(c,'') or ''
       if len(v)==64 and all(t in '0123456789abcdef' for t in v):prior.add(v)
  assert len({r['root'] for r in allrows})==186
  for r in allrows:r['historical_overlap']=int(r['root'] in prior);assert int(r['deterministic']) or not r['historical_overlap']
  append(F/'manifest.csv',sorted(allrows,key=lambda r:int(r['id'])));(F/'schedule.json').write_text(json.dumps({'order':order,'algorithms':schedule}));(F/'manifest_sha256.txt').write_text('\n'.join(f'{sha(F/x)}  {x}' for x in ['manifest.csv','schedule.json'])+'\n');(F/'screen.json').write_text(json.dumps({'prior_unique_fingerprints':len(prior),'overlap':sum(r['historical_overlap'] for r in allrows)}));print('FROZEN',len(prior),flush=True)
else:
 for line in (F/'manifest_sha256.txt').read_text().splitlines():
  h,x=line.split();assert sha(F/x)==h
 for line in (P/'pre_run_sha256.txt').read_text().splitlines():
  h,x=line.split();assert sha(P/x)==h
 if mode=='timing':
  p=F/'raw.csv';old=read(p);assert len(old)%44==0;k=len(old)//44
  for i in order[k:k+limit]:
   data=(F/'inputs'/f'{i}.txt').read_bytes();payload=f'{i} {N}\n'.encode()+data+''.join(' '.join(map(str,a))+'\n' for a in schedule[i]).encode();t=time.monotonic();r=subprocess.run(['taskset','-c','0',str(P/'timing20')],input=payload,capture_output=True,check=True,timeout=120);rr=list(csv.DictReader(r.stdout.decode().splitlines()));assert len(rr)==44 and all(int(x['correct'])==1 and int(x['ns'])>0 and int(x['cpu_before'])==0 and int(x['cpu_after'])==0 for x in rr);assert [(int(x['id']),int(x['rep']),int(x['order']),int(x['algorithm'])) for x in rr]==[(i,rep,o,a) for rep,aa in zip(range(-1,10),schedule[i]) for o,a in enumerate(aa)];append(p,rr);print('timed',i,round(time.monotonic()-t,2),flush=True)
 elif mode=='counts':
  assert len(read(F/'raw.csv'))==8184;p=F/'counts.csv';old=read(p);assert len(old)%2==0;k=len(old)//2
  for i in order[k:k+limit]:
   data=(F/'inputs'/f'{i}.txt').read_bytes();payload=b''.join(f'{a} {N} -1 0\n'.encode()+data for a in (0,1));r=subprocess.run(['taskset','-c','0',str(P/'counted20')],input=payload,capture_output=True,check=True,timeout=120);lines=r.stdout.decode().splitlines();assert len(lines)==2;out=[]
   for a,line in enumerate(lines):
    v=list(map(int,line.split()));assert len(v)==10 and v[0]==1 and v[-1]==0 and v[2]>=2*v[3] and v[8]<=2*(N.bit_length()-1)+2;out.append(dict(id=i,algorithm=a,correct=v[0],comparisons=v[1],writes=v[2],swaps=v[3],sample_writes=v[4],partitions=v[5],fallback=v[6],changes=v[7],depth=v[8]))
   append(p,out);print('counted',i,flush=True)
 else:raise ValueError(mode)
