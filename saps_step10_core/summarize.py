import csv,json,hashlib,statistics as st
from pathlib import Path
from collections import defaultdict
P=Path(__file__).resolve().parent
rows=[json.loads(x) for x in (P/'runs.jsonl').read_text().splitlines()]; inputs=list(csv.DictReader((P/'inputs.csv').open())); roots={r['root']:r for r in inputs}; assert len(roots)==len(inputs); assert len({(r['root'],r['algorithm']) for r in rows})==len(rows); assert all(r['root'] in roots and int(roots[r['root']]['n'])==r['n'] for r in rows)
def write(name,r):
 with (P/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
write('runs.csv',rows); q=[r for r in rows if r['n']==10000 and r['status']=='ok']; ref={r['root']:r['comparisons'] for r in q if r['algorithm']=='bm_split_end'}; groups=defaultdict(list)
for r in q:groups[r['algorithm'],r['kind']].append(100*(1-r['comparisons']/ref[r['root']]))
fam=[dict(algorithm=a,family=k,n_inputs=len(v),mean_gain=st.mean(v),min_gain=min(v),max_gain=max(v)) for (a,k),v in groups.items()];write('family_summary.csv',fam)
summary=[]
for a in sorted({r['algorithm'] for r in q}):
 rr=[r for r in q if r['algorithm']==a]; g=[100*(1-r['comparisons']/ref[r['root']]) for r in rr]; means=[r['mean_gain'] for r in fam if r['algorithm']==a];summary.append(dict(algorithm=a,inputs=len(rr),family_weighted_gain=st.mean(means),ratio_of_sums_gain=100*(1-sum(r['comparisons'] for r in rr)/sum(ref[r['root']] for r in rr)),wins=sum(x>0 for x in g),ties=sum(x==0 for x in g),losses=sum(x<0 for x in g),worst_gain=min(g),best_gain=max(g),mean_writes=st.mean(r['writes'] for r in rr),mean_swaps=st.mean(r['swaps'] for r in rr),fallback_calls=sum(r['fallback'] for r in rr)))
write('algorithm_summary.csv',summary)
# Resume ledger: input roots whose full intended groups are not present. For later batches use same frozen generators and protocol.
counts=defaultdict(int)
for r in rows:counts[r['root']]+=1
pending=[r for r in inputs if counts[r['root']]!=(4 if int(r['n'])==1000 else 12)];write('pending_batch_inputs.csv',pending)
audit=dict(recorded_runs=len(rows),completed_roots=len(inputs)-len(pending),planned_batch_roots=len(inputs),pending_batch_roots=len(pending),ok=sum(r['status']=='ok' for r in rows),timeouts=sum(r['status']=='timeout' for r in rows),historical_fingerprint_matches=sum(r['historical_match']=='True' for r in inputs),source_checksums_verified=all(hashlib.sha256((P/f).read_bytes()).hexdigest()==h for f,h in json.loads((P/'SHA256SUMS.json').read_text()).items()),sizes={str(n):sum(r['n']==n for r in rows) for n in (1000,10000,100000)},full_protocol_complete=False)
(P/'audit.json').write_text(json.dumps(audit,indent=2));print(audit)
for r in summary:print(r)
