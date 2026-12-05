"""Controlled baselines, using unchanged Step 05 measurement primitives."""
from instrumented_sort import *
EXTRA=('random_lomuto','hoare_median3','hoare_ninther','bm_split_end','dual_pivot_guarded','dnf_ninther')
ALL=VARIANTS+EXTRA+('native_python_ordering',)

def hoare(a,l,r,p,c):
    v=a[p]; i=l-1; j=r+1
    while True:
        i+=1
        while c.cmp(a[i],v,'partition')<0: i+=1
        j-=1
        while c.cmp(a[j],v,'partition')>0: j-=1
        if i>=j: return j
        c.swap(a,i,j,'partition')

def split_end(a,l,r,p,c):
    v=a[p]; pa=pb=l; pc=pd=r
    while True:
        while pb<=pc:
            q=c.cmp(a[pb],v,'partition')
            if q>0: break
            if q==0: c.swap(a,pa,pb,'partition'); pa+=1
            pb+=1
        while pb<=pc:
            q=c.cmp(a[pc],v,'partition')
            if q<0: break
            if q==0: c.swap(a,pc,pd,'partition'); pd-=1
            pc-=1
        if pb>pc: break
        c.swap(a,pb,pc,'partition'); pb+=1; pc-=1
    k=min(pa-l,pb-pa)
    for i in range(k): c.swap(a,l+i,pb-k+i,'partition')
    k=min(pd-pc,r-pd)
    for i in range(k): c.swap(a,pb+i,r-k+1+i,'partition')
    return l+(pb-pa),r-(pd-pc)

def dual(a,l,r,c):
    if c.cmp(a[l],a[r],'pivot')>0: c.swap(a,l,r,'pivot')
    p,q=a[l],a[r]
    if c.cmp(p,q,'pivot')==0:
        x,y=dnf(a,l,r,p,c); return [(l,x-1),(y+1,r)],True
    i=l+1; j=r-1; k=i
    while k<=j:
        if c.cmp(a[k],p,'partition')<0: c.swap(a,k,i,'partition'); i+=1
        elif c.cmp(a[k],q,'partition')>0:
            while k<j and c.cmp(a[j],q,'partition')>0: j-=1
            c.swap(a,k,j,'partition'); j-=1
            if c.cmp(a[k],p,'partition')<0: c.swap(a,k,i,'partition'); i+=1
        k+=1
    i-=1; j+=1; c.swap(a,l,i,'partition'); c.swap(a,r,j,'partition')
    return [(l,i-1),(i+1,j-1),(j+1,r)],False

class Key:
    def __init__(self,v,c): self.v=v; self.c=c
    def __lt__(self,o): return self.c.cmp(self.v,o.v,'native_ordering')<0

def sort_extended(a,name,cutoff=24,seed=0,depth_budget=None):
    if name in VARIANTS: return sort(a,name,cutoff,depth_budget)
    c=Metrics(); n=len(a)
    if name=='native_python_ordering':
        # Native algorithm, only comparisons observable; wrapper allocation outside counter.
        b=[Key(v,c) for v in a]; b.sort(); a[:]=[x.v for x in b]; return c
    if name not in EXTRA or cutoff<9: raise ValueError(name)
    rng=random.Random(seed); budget=(2*(n.bit_length()-1)+2 if n else 0) if depth_budget is None else depth_budget
    def visit(l,r,d,stack):
        if l<=r: c.max_stack_depth=max(c.max_stack_depth,stack)
        while r-l+1>cutoff:
            if d>=budget: c.fallback_calls+=1; heap(a,l,r,c); return
            c.partitions+=1; c.max_partition_depth=max(c.max_partition_depth,d+1)
            if name=='dual_pivot_guarded':
                children,equal=dual(a,l,r,c); c.ternary_partitions+=equal
            else:
                p=rng.randrange(l,r+1) if name=='random_lomuto' else ninther_index(a,l,r,c) if name in ('hoare_ninther','dnf_ninther') or (name=='bm_split_end' and r-l+1>40) else med3_index(a,l,(l+r)//2,r,c)
                if name.startswith('hoare'):
                    # Move chosen pivot to left to guarantee progress even for extreme pivots.
                    c.swap(a,l,p,'pivot'); j=hoare(a,l,r,l,c); children=[(l,j),(j+1,r)]
                else:
                    if name=='bm_split_end': x,y=split_end(a,l,r,p,c); c.ternary_partitions+=1
                    elif name=='dnf_ninther': x,y=dnf(a,l,r,a[p],c); c.ternary_partitions+=1
                    else: x,y=lomuto(a,l,r,p,c)
                    children=[(l,x-1),(y+1,r)]
            d+=1; children.sort(key=lambda z:z[1]-z[0])
            for x,y in children[:-1]:
                if x<=y: visit(x,y,d,stack+1)
            l,r=children[-1]
        insertion(a,l,r,c)
    visit(0,n-1,0,1); return c
