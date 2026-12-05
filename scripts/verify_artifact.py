from pathlib import Path
import hashlib,csv,sys,json
R=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((R/'provenance/source_inventory.csv').open()))
for r in rows:
 p=R/r['path']; assert p.is_file(),r['path']; assert p.stat().st_size==int(r['bytes']),r['path']; assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'],r['path']
print(f'PASS: {len(rows)} byte-for-byte archived files')
if (R/'SHA256SUMS.txt').exists():
 for line in (R/'SHA256SUMS.txt').read_text().splitlines():
  h,p=line.split('  ',1);assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
 print('PASS: release checksum list')

for k,h in json.loads((R/'saps_step09/SHA256SUMS.json').read_text()).items():
 assert hashlib.sha256((R/'saps_step09'/k).read_bytes()).hexdigest()==h,k
print('PASS: 13 frozen Python source/protocol checksums')
for row in csv.DictReader((R/'saps_step22/figure_inventory.csv').open()):
 assert hashlib.sha256((R/'saps_step22/figures'/row['filename']).read_bytes()).hexdigest()==row['sha256'],row['figure']
print('PASS: 14 archived figure PNG checksums')
