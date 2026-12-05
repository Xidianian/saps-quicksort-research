"""Recreate omitted million-element input files from the frozen manifest."""
import csv,sys,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent; F=P/'1000000';sys.path.insert(0,str(P/'frozen'))
from experiment import gen
from instrumented_sort import digest
(F/'inputs').mkdir(exist_ok=True)
for r in csv.DictReader((F/'manifest.csv').open()):
 p=F/'inputs'/f"{r['id']}.txt"
 if p.exists():
  b=p.read_bytes().rstrip(b'\n')
  if b.count(b' ')+1==int(r['n']) and hashlib.sha256(b'['+b.replace(b' ',b',')+b']').hexdigest()==r['root']: continue
 a=gen(r['kind'],int(r['n']),int(r['seed']));assert digest(a)==r['root']
 tmp=p.with_suffix('.tmp');tmp.write_text(' '.join(map(str,a))+'\n');tmp.replace(p);print('regenerated',r['id'],flush=True)
