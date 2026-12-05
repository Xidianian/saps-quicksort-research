"""Step 05: counted sorting primitives and controlled reference variants.
Python integers with a total order. Logical comparator calls, not CPU instructions.
All boundaries are inclusive. Input copying and verification are outside counters.
"""
from dataclasses import dataclass, field, asdict
from collections import Counter
import random, time, hashlib, json, platform, sys

@dataclass
class Metrics:
    comparisons: Counter = field(default_factory=Counter)
    array_writes: Counter = field(default_factory=Counter)
    sample_writes: Counter = field(default_factory=Counter)
    swaps: Counter = field(default_factory=Counter)
    partitions: int = 0
    ternary_partitions: int = 0
    fallback_calls: int = 0
    max_partition_depth: int = 0
    max_stack_depth: int = 0
    expansions: int = 0
    def cmp(self,x,y,phase):
        self.comparisons[phase]+=1
        return (x>y)-(x<y)
    def write(self,a,i,x,phase):
        self.array_writes[phase]+=1; a[i]=x
    def swap(self,a,i,j,phase):
        if i!=j:
            x,y=a[i],a[j]; self.write(a,i,y,phase); self.write(a,j,x,phase)
            self.swaps[phase]+=1
    def report(self):
        d={k:dict(v) if isinstance(v,Counter) else v for k,v in vars(self).items()}
        for k in ('comparisons','array_writes','sample_writes','swaps'):
            d['total_'+k]=sum(getattr(self,k).values())
        return d

def insertion(a,l,r,c,phase='insertion',sample=False):
    for i in range(l+1,r+1):
        x=a[i]; j=i-1
        while j>=l and c.cmp(a[j],x,phase)>0:
            if sample: a[j+1]=a[j]; c.sample_writes[phase]+=1
            else: c.write(a,j+1,a[j],phase)
            j-=1
        if sample: a[j+1]=x; c.sample_writes[phase]+=1
        else: c.write(a,j+1,x,phase)

def median3(x,y,z,c):
    if c.cmp(x,y,'pivot')>0: x,y=y,x
    if c.cmp(y,z,'pivot')>0: y,z=z,y
    if c.cmp(x,y,'pivot')>0: x,y=y,x
    return y

def indices(l,r,s):
    return [l+i*(r-l)//(s-1) for i in range(s)]

def exact_median(a,l,r,s,c):
    v=[a[i] for i in indices(l,r,s)]; c.sample_writes['pivot']+=s
    insertion(v,0,s-1,c,'pivot',True)
    return v[s//2]

def ninther(a,l,r,c):
    i=indices(l,r,9)
    x,y,z=[median3(*(a[j] for j in i[k:k+3]),c) for k in (0,3,6)]
    return median3(x,y,z,c)

def lomuto(a,l,r,p,c):
    c.swap(a,l,p,'pivot'); v=a[l]; i=l
    for j in range(l+1,r+1):
        if c.cmp(a[j],v,'partition')<0:
            i+=1; c.swap(a,i,j,'partition')
    c.swap(a,l,i,'partition'); return i,i

def dnf(a,l,r,v,c):
    i=lt=l; gt=r
    while i<=gt:
        q=c.cmp(a[i],v,'partition')
        if q<0: c.swap(a,i,lt,'partition'); i+=1; lt+=1
        elif q>0: c.swap(a,i,gt,'partition'); gt-=1
        else: i+=1
    return lt,gt

def heap(a,l,r,c):
    n=r-l+1
    def sift(i,end):
        while 2*i+1<=end:
            j=2*i+1
            if j<end and c.cmp(a[l+j],a[l+j+1],'fallback')<0: j+=1
            if c.cmp(a[l+i],a[l+j],'fallback')>=0: break
            c.swap(a,l+i,l+j,'fallback'); i=j
    for i in range(n//2-1,-1,-1): sift(i,n-1)
    for j in range(n-1,0,-1): c.swap(a,l,l+j,'fallback'); sift(0,j-1)

def pivot_index(a,l,r,v,c):
    # Reference value-to-index lookup; explicitly count every key comparison.
    # Used only for testing, not controlled sampling variants.
    for i in range(l,r+1):
        if c.cmp(a[i],v,'pivot')==0: return i
    raise AssertionError('pivot absent')

def sample_index(a,l,r,s,c):
    ix=indices(l,r,s); c.sample_writes['pivot']+=s
    for i in range(1,s):
        x=ix[i]; j=i-1
        while j>=0 and c.cmp(a[ix[j]],a[x],'pivot')>0:
            ix[j+1]=ix[j]; c.sample_writes['pivot']+=1; j-=1
        ix[j+1]=x; c.sample_writes['pivot']+=1
    return ix[s//2]

def med3_index(a,i,j,k,c):
    if c.cmp(a[i],a[j],'pivot')>0: i,j=j,i
    if c.cmp(a[j],a[k],'pivot')>0: j,k=k,j
    if c.cmp(a[i],a[j],'pivot')>0: i,j=j,i
    return j

def ninther_index(a,l,r,c):
    ix=indices(l,r,9); c.sample_writes['pivot']+=9
    p=[med3_index(a,*ix[k:k+3],c) for k in (0,3,6)]; c.sample_writes['pivot']+=3
    return med3_index(a,*p,c)

VARIANTS=('first','median3','median9','ninther','intro_median3','always_dnf','saps_v1_corrected')

def sort(a,variant='intro_median3',cutoff=24,depth_budget=None):
    if variant not in VARIANTS: raise ValueError(variant)
    if cutoff<9: raise ValueError('cutoff must be >=9')
    c=Metrics(); n=len(a)
    budget=(2*(n.bit_length()-1)+2 if n else 0) if depth_budget is None else depth_budget
    guarded=variant in ('intro_median3','always_dnf','saps_v1_corrected')
    def visit(l,r,d,stack):
        if l<=r: c.max_stack_depth=max(c.max_stack_depth,stack)
        while r-l+1>cutoff:
            if guarded and d>=budget:
                c.fallback_calls+=1; heap(a,l,r,c); return
            c.max_partition_depth=max(c.max_partition_depth,d+1)
            c.partitions+=1; ternary=variant=='always_dnf'
            if variant=='saps_v1_corrected':
                ix=indices(l,r,9); c.sample_writes['pilot']+=9
                asc=dup=0
                for i,j in zip(ix,ix[1:]):
                    q=c.cmp(a[i],a[j],'pilot'); asc+=q<0; dup+=q==0
                ternary=dup>=3
                s=9
                if not ternary and (asc>=7 or asc<=1): s=min(63,r-l+1); c.expansions+=1
                # Preserve original v1 even sample convention (upper median).
                p=sample_index(a,l,r,s,c)
            elif variant=='first': p=l
            elif variant=='median9': p=sample_index(a,l,r,9,c)
            elif variant=='ninther': p=ninther_index(a,l,r,c)
            else: p=med3_index(a,l,(l+r)//2,r,c)
            if ternary:
                c.ternary_partitions+=1; x,y=dnf(a,l,r,a[p],c)
            else: x,y=lomuto(a,l,r,p,c)
            d+=1
            if x-l<r-y:
                if x>l: visit(l,x-1,d,stack+1)
                l=y+1
            else:
                if y<r: visit(y+1,r,d,stack+1)
                r=x-1
        insertion(a,l,r,c)
    visit(0,n-1,0,1)
    return c

def generate(kind,n,seed):
    rng=random.Random(seed); a=list(range(n))
    if kind=='random': rng.shuffle(a)
    elif kind=='sorted': pass
    elif kind=='reversed': a.reverse()
    elif kind=='nearly_sorted':
        for _ in range(n//100):
            i,j=rng.randrange(n),rng.randrange(n); a[i],a[j]=a[j],a[i]
    elif kind=='organ_pipe': a=[min(i,n-1-i) for i in range(n)]
    elif kind=='sawtooth': a=[i%256 for i in range(n)]
    elif kind=='sqrt_dup': a=[rng.randrange(max(2,int(n**.5))) for _ in range(n)]
    elif kind=='all_equal': a=[7]*n
    elif kind=='alternating': a=[i//2 if i%2==0 else n-1-i//2 for i in range(n)]
    else: raise ValueError(kind)
    return a

DISTS=('random','sorted','reversed','nearly_sorted','organ_pipe','sawtooth','sqrt_dup','all_equal','alternating')

def digest(a): return hashlib.sha256(json.dumps(a,separators=(',',':')).encode()).hexdigest()

def run_case(variant,kind,n,seed,cutoff=24):
    a=generate(kind,n,seed); expected=sorted(a); h=digest(a)
    t=time.perf_counter_ns(); c=sort(a,variant,cutoff); elapsed=time.perf_counter_ns()-t
    assert a==expected
    return dict(variant=variant,distribution=kind,n_actual=len(a),seed=seed,cutoff=cutoff,input_sha256=h,elapsed_ns=elapsed,timing_mode='instrumented_diagnostic',**c.report())
