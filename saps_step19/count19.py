import csv,sys,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'frozen'))
from experiment import gen
from instrumented_sort import digest
rows=list(csv.DictReader((P/'main_manifest.csv').open()));inputs=[]
for r in rows:
 a=gen(r['kind'],int(r['n']),int(r['seed']));assert digest(a)==r['root'];s=' '.join(map(str,a))+'\n';inputs.extend(f'{alg} {len(a)} -1 0\n'+s for alg in (0,1))
p=subprocess.run(['taskset','-c','0',str(P/'counted19')],input=''.join(inputs),text=True,capture_output=True,check=True,timeout=60);(P/'count_stderr.txt').write_text(p.stderr);lines=p.stdout.splitlines();assert len(lines)==372
out=[]
for i,line in enumerate(lines):
 v=list(map(int,line.split()));assert len(v)==10 and v[0]==1 and v[-1]==0 and v[2]>=2*v[3];out.append(dict(id=int(rows[i//2]['id']),algorithm=i%2,correct=v[0],comparisons=v[1],writes=v[2],swaps=v[3],sample_writes=v[4],partitions=v[5],fallback=v[6],changes=v[7],depth=v[8]))
with (P/'operation_counts.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
print('counted',len(out))
