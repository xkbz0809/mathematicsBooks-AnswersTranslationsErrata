"""Exact checks for the independent calculations and reductions in chapter 17."""
from itertools import permutations,combinations,product
from collections import Counter,defaultdict
from random import Random
rng=Random(1713)
def tours(n):
    for p in permutations(range(1,n)):
        if p[0]<p[-1]:
            yield frozenset(tuple(sorted(e)) for e in zip((0,)+p,p+(0,)))
def value(t,W):
    return sum(W[e] for e in t)
def best(ts,W):
    c=min(value(t,W) for t in ts)
    return c,[t for t in ts if value(t,W)==c]
def exact():
    # endpoints 0,1. Private nodes 2,3,4 for first half and 5,6,7 for second.
    f=0;L=list(tours(8))
    for i,j in product([0,1],repeat=2):
        # Detach the last segment of each half if the formula was unsatisfiable.
        E={(0,2),(3,4),(1,4),(0,5),(6,7),(1,7)}
        if i:E.add((2,3))
        if j:E.add((5,6))
        W={e:(1 if e in E else 2 if max(e)<=4 else 3 if min(e)>=5 or min(e)<=1 else 4) for e in combinations(range(8),2)}
        d,S=best(L,W)
        assert d==8+(1-i)+2*(1-j);f+=1
    return f
def unique():
    counts=Counter()
    for n in range(4,8):
        T=list(tours(n));S=list(tours(n+1));edges=list(combinations(range(n),2))
        for trial in range(40):
            costs={e:rng.randrange(0,7) for e in edges}
            vals={e:(costs[e]<<len(edges))+(1<<j) for j,e in enumerate(edges)}
            c,b=best(T,vals)
            assert len(b)==1
            w=next(iter(v for u,v in b[0] if u==0))
            for bit in (0,1):
                # 0 = both possible insertions, 1 = only forced edge available
                v=next(v for v in range(1,n) if v!=w and ((0,v) in b[0])==(bit==0))
                D=2**((max(vals.values())*n+1).bit_length()+2)
                W={**vals,**{(j,n):4*D for j in range(n)}}
                W[0,n]=1
                W[w,n]=D-1+vals[0,w]
                W[v,n]=D-1+vals[0,v]
                cc,bb=best(S,W);assert cc==D+c and len(bb)==2-bit
                counts[bit]+=1
    return counts
def diamond():
    V='NnEeSsWwm'
    edges=list(zip(V[:8],V[1:8]+'N'))+[('m','s'),('m','n')]
    possible=Counter()
    for z in range(1<<len(edges)):
        adj={v:set()for v in V}
        for i,(a,b)in enumerate(edges):
            if (z>>i)&1:adj[a].add(b);adj[b].add(a)
        if any(len(adj[x])!=2 for x in 'neswm') or any(len(adj[x])not in (1,2)for x in 'NESW'):continue
        seen=set();ok=True
        for r in V:
            if r in seen:continue
            S=[r];seen.add(r)
            for v in S:
                for u in adj[v]:
                    if u not in seen:seen.add(u);S.append(u)
            if all(len(adj[v])==2 for v in S): ok=False
        if ok:possible[''.join(v for v in 'NESW' if len(adj[v])==1)]+=1
    assert possible=={'NS':1,'EW':1}
    return possible
def default():
    for t in product([0,1],repeat=3):
        solutions=[p for p in product([0,1],repeat=3)if all(bool(p[j])==bool(t[j]or not p[(j+1)%3])for j in range(3))]
        assert bool(solutions)==any(t)
    def ok(bad):
        # Models of the gated background theory with variables p0,p1,p2 and the Y/Z extension.
        for J in range(8):
            models=[(y,p)for y in range(4)for p in range(8) if (bad>>y&1 or not p)and p&J==J]
            if not models:continue
            induced=sum(1<<i for i in range(3)if any((p>>i&1)and not(p>>((i+1)%3)&1)for y,p in models))
            if induced==J:return True
        return False
    for bad in range(16):assert ok(bad)==(bad==0)
    return 'all 8 clause cases and 16 two-variable counterexample sets'
if __name__=='__main__':
    print('17.2: all',exact(),'endpoint cases. 17.3-17.4 diamond path pairs:',diamond())
    print('17.3.6 weighted tour insertions (0 two optimum tours, 1 one):',unique())
    print('17.3.13 default theory fixed points:',default())
