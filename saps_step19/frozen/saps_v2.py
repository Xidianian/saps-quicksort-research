from instrumented_sort import Metrics,indices,med3_index,ninther_index,insertion,heap,dnf
from baselines import hoare,split_end
from dataclasses import dataclass
@dataclass(frozen=True)
class Policy:
    threshold:int=512
    tie_part:str='dnf'
    ordered_part:str='hoare'
    small:bool=True

def probe(a,l,r,c):
    i,j,k=l,(l+r)//2,r
    q=c.cmp(a[i],a[j],'pivot'); t=c.cmp(a[j],a[k],'pivot')
    if q<=0 and t<=0 or q>=0 and t>=0: p=j
    else:
        u=c.cmp(a[i],a[k],'pivot')
        p=(k if u<=0 else i) if q<=0 else (i if u<=0 else k)
    return p,int(q==0)+int(t==0),q==t and q!=0

def sort_v2(a,policy=Policy(),cutoff=24,depth_budget=None):
    c=Metrics(); n=len(a); stats=dict(probes=0,expanded=0,adapted=0,hoare=0,dnf=0,split_end=0)
    if cutoff<9: raise ValueError('cutoff >=9')
    budget=(2*(n.bit_length()-1)+2 if n else 0) if depth_budget is None else depth_budget
    def visit(l,r,d,stack):
        if l<=r: c.max_stack_depth=max(c.max_stack_depth,stack)
        while r-l+1>cutoff:
            m=r-l+1
            if d>=budget: c.fallback_calls+=1; heap(a,l,r,c); return
            c.partitions+=1; c.max_partition_depth=max(c.max_partition_depth,d+1); part='split_end'
            if m>=policy.threshold:
                stats['probes']+=1; p,ties,ordered=probe(a,l,r,c)
                if ties: part=policy.tie_part
                elif ordered: part=policy.ordered_part
                if not (policy.small and (ties or ordered)):
                    ix=indices(l,r,9); c.sample_writes['pivot']+=9
                    u=med3_index(a,ix[1],ix[2],ix[3],c); v=med3_index(a,ix[5],ix[6],ix[7],c)
                    p=med3_index(a,p,u,v,c); stats['expanded']+=1; c.expansions+=1
                stats['adapted']+=int(part!='split_end' or (policy.small and (ties or ordered)))
            else: p=ninther_index(a,l,r,c) if m>40 else med3_index(a,l,(l+r)//2,r,c)
            stats[part]+=1
            if part=='hoare':
                c.swap(a,l,p,'pivot'); j=hoare(a,l,r,l,c); x,y=j+1,j
            else:
                c.ternary_partitions+=1; x,y=dnf(a,l,r,a[p],c) if part=='dnf' else split_end(a,l,r,p,c)
            L,R=x-l,r-y; assert 0<=L<m and 0<=R<m
            d+=1
            if L<R:
                if L: visit(l,x-1,d,stack+1)
                l=y+1
            else:
                if R: visit(y+1,r,d,stack+1)
                r=x-1
        insertion(a,l,r,c)
    visit(0,n-1,0,1); return c,stats
