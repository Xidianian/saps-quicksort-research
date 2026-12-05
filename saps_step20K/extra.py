from pathlib import Path
import pandas as pd, hashlib, zipfile, json
P=Path('/mnt/data/saps_step20_complete'); O=Path(__file__).parent
m=pd.read_csv(P/'1000000/manifest.csv'); verified=0
for x in m.itertuples():
 b=(P/'1000000/inputs'/f'{x.id}.txt').read_bytes().rstrip(b'\n'); assert b.count(b' ')+1==x.n; assert hashlib.sha256(b'['+b.replace(b' ',b',')+b']').hexdigest()==x.root;verified+=1
print('million input fingerprints',verified)
p=Path('/mnt/data/saps_step19/main_input.txt'); m=pd.read_csv(P/'prior_manifest.csv').set_index('id'); rows=[]
with p.open() as f:
 while (line:=f.readline()):
  i,n=map(int,line.split()); b=f.readline().strip().encode(); assert b.count(b' ')+1==n; assert hashlib.sha256(b'['+b.replace(b' ',b',')+b']').hexdigest()==m.loc[i,'root'];
  for rep in range(-1,10):
   for order,a in enumerate(map(int,f.readline().split())):rows.append((i,rep,order,a))
assert rows==list(pd.read_csv(P/'prior_raw.csv')[['id','rep','order','algorithm']].itertuples(index=False,name=None));print('10K schedule and fingerprints verified',len(m))
