import pathlib,sys,random,subprocess,hashlib,pandas as pd,json
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P/'frozen'))
from experiment import gen
from instrumented_sort import digest
m=pd.read_csv(P.parent/'saps_step19/main_manifest.csv');m=m[(m.deterministic==1)|(m.seed<=30003)].copy();assert len(m)==24
arr={r.id:gen(r.kind,int(r.n),int(r.seed)) for r in m.itertuples()};assert all(digest(arr[r.id])==r.root for r in m.itertuples());m.to_csv(P/'diagnostic_manifest.csv',index=False)
def run(args,inp):return subprocess.run(['taskset','-c','0',str(P/'diagnostic22'),*args],input=inp,text=True,capture_output=True,check=True).stdout
s=lambda i:f'{i} {len(arr[i])}\n'+' '.join(map(str,arr[i]))+'\n'
(P/'diagnostic_counts.csv').write_text(run(['verify'],''.join(s(i) for i in arr)))
schedules={};out=[]
for session in range(1,7):
 rng=random.Random(36000+session);ids=list(arr);rng.shuffle(ids);rows=[];sc={}
 for i in ids:
  rows.append(s(i));sc[str(i)]=[]
  for r in range(-1,10):
   ks=list(range(4));rng.shuffle(ks);sc[str(i)].append(ks);rows.append(' '.join(map(str,ks))+'\n')
 schedules[str(session)]={'order':ids,'arms':sc};raw=run([],''.join(rows));(P/f'session{session}.csv').write_text(raw);d=pd.read_csv(P/f'session{session}.csv');d['session']=session;assert len(d)==1056 and d.correct.eq(1).all() and d.cpu_before.eq(0).all() and d.cpu_after.eq(0).all();out.append(d);print('session',session,'pass',flush=True)
pd.concat(out).to_csv(P/'diagnostic_raw.csv',index=False);(P/'diagnostic_schedule.json').write_text(json.dumps(schedules,indent=2))
