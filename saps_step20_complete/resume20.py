import csv,json,subprocess,sys
from pathlib import Path
P=Path(__file__).resolve().parent;n=int(sys.argv[1]);f=P/str(n)
s=json.loads((f/'schedule.json').read_text());rows=list(csv.DictReader((f/'raw.csv').open()));k=len(rows)//44;assert all(int(r['id'])==s['order'][i//44] for i,r in enumerate(rows));print('complete blocks',k,'partial rows',len(rows)%44,flush=True)
(f/'raw_interrupted.csv').write_bytes((f/'raw.csv').read_bytes())
with (f/'resume_input.txt').open('w') as out,(f/'input.txt').open() as inp:
 for j,i in enumerate(s['order']):
  lines=[inp.readline() for _ in range(13)];assert lines[0].strip()==f'{i} {n}'
  if j>=k:out.writelines(lines)
with (f/'resume_input.txt').open() as inp,(f/'resume_raw.csv').open('w') as out:subprocess.run(['taskset','-c','0',str(P/'timing20')],stdin=inp,stdout=out,check=True)
new=list(csv.DictReader((f/'resume_raw.csv').open()));assert len(new)==44*(186-k)
with (f/'raw.csv').open('w') as h:w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows[:k*44]+new)
print('timed finished',flush=True)
with (f/'counts_input.txt').open() as inp,(f/'counts_raw.txt').open('w') as out:subprocess.run(['taskset','-c','0',str(P/'counted20')],stdin=inp,stdout=out,check=True)
lines=(f/'counts_raw.txt').read_text().splitlines();assert len(lines)==372;out=[]
for j,line in enumerate(lines):
 v=list(map(int,line.split()));assert len(v)==10 and v[0]==1 and v[-1]==0 and v[2]>=2*v[3] and v[8]<=2*(n.bit_length()-1)+2;out.append(dict(id=s['order'][j//2],algorithm=j%2,correct=v[0],comparisons=v[1],writes=v[2],swaps=v[3],sample_writes=v[4],partitions=v[5],fallback=v[6],changes=v[7],depth=v[8]))
with (f/'counts.csv').open('w') as h:w=csv.DictWriter(h,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
print('counts finished',flush=True)
for x in ['input.txt','counts_input.txt','resume_input.txt']:(f/x).unlink()
