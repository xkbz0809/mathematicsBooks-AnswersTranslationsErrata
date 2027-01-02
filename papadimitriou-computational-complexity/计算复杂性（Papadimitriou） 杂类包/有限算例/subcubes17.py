"""17.3.12 的标记层计数。用两个块的小图改型枚举合取项，独立求最小覆盖。"""
from itertools import product
from random import Random
from functools import lru_cache

def run(d,G):
    width=2*d+1
    m=2*width
    indices=list(range(2**d))
    codes={v:1+(v<<1)+(v<<(d+1)) for v in indices}
    valid=set(codes.values())
    def allowed(x):
        return (x&((1<<width)-1)) in valid or x>>width in valid
    H=[]
    for off in [0,width]:
        H.append({off:0})
        for j in range(d):
            for v in [0,1]:
                H.append({off+j+1:v,off+j+1+d:1-v})
    for u,v in product(indices,repeat=2):
        if (u,v) not in G:
            H.append({k+1: (u>>k)&1 for k in range(d)}|{width+k+1:(v>>k)&1 for k in range(d)})
    def sat(a,x):
        return all((x>>i)&1==t for i,t in a.items())
    base=sum(1<<x for x in range(1<<m) if allowed(x))
    V=[base]+[sum(1<<x for x in range(1<<m) if allowed(x) and sat(a,x)) for a in H]
    # Exact minimization by exhaustive enumeration of all cubes on the code bits
    # plus every legal pattern in marker bits (zero, one mark only, optional single mark).
    # Nonzeros at distinct marked bases cannot belong to one implicant.
    K=1<<m
    full=sum(mask<<(K*j) for j,mask in enumerate(V))
    choices=[]
    leaves=[(0,(1<<K)-1)] # start with an empty restriction
    for i in range(m):
        bit=sum(1<<x for x in range(K) if (x>>i)&1)
        leaves+=[(size+1, mask&b) for size,mask in leaves for b in (bit,~bit)]
    primes=[]
    for size,mask in sorted(leaves):
        if mask&~base:continue
        for j,layer in enumerate(V):
            if mask&~layer:continue
            cmask=mask|(mask<<(K*j))
            if not any(cmask&~prev==0 for prev in primes):primes.append(cmask)
    # prune globally subsumed cubes
    primes=[q for q in primes if not any(q!=p and not q&~p for p in primes)]
    @lru_cache(None)
    def solve(rest):
        if not rest:return 0
        # choose point in fewest prime cubes, then branch
        best=None
        R=rest
        while R:
            b=R&-R
            hits=[p for p in primes if p&b]
            if best is None or len(hits)<len(best):best=hits
            if len(best)==1:break
            R-=b
        return 1+min(solve(rest&~a) for a in best)
    result=solve(full)
    vc=min(mask.bit_count() for mask in range(1<<(2*len(indices))) if all((mask>>i)&1 or (mask>>(len(indices)+j))&1 for i,j in G))
    extras=0
    for h in H:
        for off in (0,width):
            if h.get(off)==0:continue
            if any(h.get(i) is not None and h.get(i+d) is not None and h[i]!=h[i+d] for i in range(off+1,off+d+1)):continue
            r=len({(i-off-1)%d for i in h if off<i<off+width})
            extras+=2**(d-r)
    assert result==extras+vc,(result,extras,vc,G)
    return result

for m in range(16):
    G={(i,j) for i,j in product(range(2),repeat=2) if (m>>(2*i+j))&1}
    run(1,G)
print('16 two-by-two graphs agree')
rng=Random(435)
res=[]
for p in (0,.2,.4,.6,.8,1):
    G={(i,j) for i,j in product(range(4),repeat=2) if rng.random()<p}
    res.append(run(2,G))
print('6 four-by-four graphs agree:',res)
