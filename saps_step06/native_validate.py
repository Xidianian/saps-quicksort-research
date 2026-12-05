from baselines import *
import subprocess
from pathlib import Path
P=Path(__file__).parent
subprocess.run(['g++','-std=c++17','-O2',str(P/'native.cpp'),'-o',str(P/'native_pdq')],check=True)
rows=[]; inputs=[]
for kind in DISTS:
 for n in (0,1,24,25,40,41,127,257,1024):
  for seed in (2101,2102,2103):
   a=generate(kind,n,seed); inputs.append(' '.join(map(str,[len(a)]+a))); rows.append(dict(variant='boost_pdqsort',distribution=kind,n_actual=n,seed=seed,input_sha256=digest(a),comparison_unit='boolean less-than predicate calls'))
p=subprocess.run([str(P/'native_pdq')],input='\n'.join(inputs)+'\n',text=True,capture_output=True,check=True); vals=list(map(int,p.stdout.split())); assert len(vals)==len(rows)
for r,v in zip(rows,vals): r['comparisons']=v
(P/'native_diagnostics.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows)); print('Native Boost PDQsort checks passed:',len(rows))
