"""Exact finite-population checks, no sorting benchmarks or fitted parameters."""
from itertools import combinations, permutations
from collections import Counter
from fractions import Fraction
from math import comb, log2
import csv
from pathlib import Path
OUT=Path(__file__).parent
# Exact pilot ascents.
a=Counter(sum(x<y for x,y in zip(p,p[1:])) for p in permutations(range(9)))
assert sum(a.values())==362880
print('Eulerian counts:', sorted(a.items()))
print('Tail:', Fraction(a[0]+a[1]+a[7]+a[8],362880))
# Collision estimator: exact enumeration of all 3-element samples.
rows=[]
for pop in ([0]*6, [0,0,0,1,1,2], [0,0,1,1,2,2], list(range(6))):
    m=len(pop); s=3
    def collision(xs):
        return Fraction(sum(c*(c-1) for c in Counter(xs).values()),len(xs)*(len(xs)-1))
    vals=[collision([pop[i] for i in ix]) for ix in combinations(range(m),s)]
    exact=collision(pop); mean=sum(vals)/len(vals)
    assert mean==exact
    rows.append([str(pop),m,s,len(vals),float(exact),float(mean),float(sum((v-mean)**2 for v in vals)/len(vals))])
with (OUT/'collision_exact.csv').open('w',newline='') as f:
    w=csv.writer(f); w.writerow(['population','m','s','samples','true_collision','mean_estimate','variance']); w.writerows(rows)
print('Collision:',rows)
# Finite-population median-rank probability and variance.
rows=[]
for m in (9,15,31):
    for s in (3,5,9):
        if s>m: continue
        h=(s-1)//2
        counts=Counter(sorted(ix)[h] for ix in combinations(range(1,m+1),s)) if comb(m,s)<100000 else None
        probs={r:Fraction(comb(r-1,h)*comb(m-r,h),comb(m,s)) for r in range(h+1,m-h+1)}
        assert sum(probs.values())==1
        if counts is not None: assert all(Fraction(counts[r],comb(m,s))==p for r,p in probs.items())
        mean=sum(r*p for r,p in probs.items()); var=sum((r-mean)**2*p for r,p in probs.items())
        target=Fraction((m+1)*(m-s),4*(s+2))
        assert mean==Fraction(m+1,2) and var==target
        rows.append([m,s,float(mean),float(var),float(target),counts is not None])
with (OUT/'median_rank_exact.csv').open('w',newline='') as f:
    w=csv.writer(f); w.writerow(['m','s','mean_rank','variance_rank','theory_variance','enumeration_checked']); w.writerows(rows)
print('Median rank:',rows)
