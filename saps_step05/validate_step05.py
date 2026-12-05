import itertools, json, platform, sys, random
from pathlib import Path
from instrumented_sort import *
P=Path(__file__).parent
checks=[]
def check(name, condition):
    assert condition,name
    checks.append(name)
c=Metrics(); a=[3,2,1]; insertion(a,0,2,c)
check('insertion reverse: 3 comparisons, 5 writes, 0 swaps',a==[1,2,3] and c.report()['total_comparisons']==3 and c.report()['total_array_writes']==5 and not c.swaps)
c=Metrics(); a=[1,2,3]; insertion(a,0,2,c)
check('insertion sorted: 2 comparisons, 2 writes',c.report()['total_comparisons']==2 and c.report()['total_array_writes']==2)
c=Metrics(); a=[3,1,2]; x,y=lomuto(a,0,2,0,c)
check('Lomuto: 2 comparisons, 2 writes, 1 swap',a==[2,1,3] and (x,y)==(2,2) and c.report()['total_comparisons']==2 and c.report()['total_array_writes']==2 and c.report()['total_swaps']==1)
c=Metrics(); a=[2,2,2]; x,y=dnf(a,0,2,2,c)
check('DNF all equal: 3 comparisons, no writes',(x,y)==(0,2) and c.report()['total_comparisons']==3 and not c.array_writes)
c=Metrics(); a=[9,8,7,6,5,4,3,2,1]; p=ninther_index(a,0,8,c)
check('true ninther: 12 comparisons',a[p]==5 and c.report()['total_comparisons']==12)
c=Metrics(); a=[9,8,7,6,5,4,3,2,1]; p=sample_index(a,0,8,9,c)
check('exact median9 reverse: 36 comparisons',a[p]==5 and c.report()['total_comparisons']==36)
c=Metrics(); a=[7]*25; c=sort(a,'saps_v1_corrected')
check('SAPS equal: counted pilot and pivot',c.comparisons=={'pilot':8,'pivot':8,'partition':25} and c.ternary_partitions==1)
c=Metrics(); a=[2,1]; c.swap(a,0,0,'partition'); c.swap(a,0,1,'partition')
check('self swap ignored, nonself swap counts two writes',a==[1,2] and c.report()['total_array_writes']==2 and c.report()['total_swaps']==1)
counts=Counter()
for n in range(8):
    for t in itertools.product(range(3),repeat=n):
        a=list(t); c=Metrics(); insertion(a,0,n-1,c); assert a==sorted(t); counts['exhaustive_insertion']+=1
        if n:
            for p in range(n):
                a=list(t); c=Metrics(); x,y=lomuto(a,0,n-1,p,c); v=t[p]
                assert sorted(a)==sorted(t) and a[x]==v and all(z<v for z in a[:x]) and all(z>=v for z in a[x+1:]); counts['exhaustive_lomuto']+=1
            for v in set(t):
                a=list(t); c=Metrics(); x,y=dnf(a,0,n-1,v,c)
                assert sorted(a)==sorted(t) and all(z<v for z in a[:x]) and all(z==v for z in a[x:y+1]) and all(z>v for z in a[y+1:]); counts['exhaustive_dnf']+=1
        a=list(t); c=Metrics(); heap(a,0,n-1,c); assert a==sorted(t); counts['exhaustive_heap']+=1
rows=[]
for variant in VARIANTS:
    for kind in DISTS:
        for n in (0,1,9,24,25,26,63,64,127,257):
            for seed in (1101,1102,1103):
                row=run_case(variant,kind,n,seed); assert row['n_actual']==n; rows.append(row); counts['full_sort']+=1
for variant in ('intro_median3','always_dnf','saps_v1_corrected'):
    for kind in DISTS:
        a=generate(kind,127,1101); expected=sorted(a); c=sort(a,variant,depth_budget=0)
        assert a==expected and c.fallback_calls==1 and c.partitions==0; counts['forced_fallback']+=1
# Metadata ensures same input within each case across variants.
seen={}
for r in rows:
    k=(r['distribution'],r['n_actual'],r['seed']); assert seen.setdefault(k,r['input_sha256'])==r['input_sha256']
check('paired input fingerprints agree',True)
check('phase totals and swap/write invariant',all(r['total_array_writes']>=2*r['total_swaps'] and r['total_comparisons']==sum(r['comparisons'].values()) for r in rows))
(P/'diagnostic_runs.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
report={'status':'PASS','hand_and_metadata_checks':checks,'test_counts':dict(counts),'python':sys.version,'platform':platform.platform(),'unique_case_ids':len(seen),'diagnostic_rows':len(rows)}
(P/'validation_report.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2))
