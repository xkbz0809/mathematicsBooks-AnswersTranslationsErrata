"""小例交叉核查。除标准库外无依赖。"""
from itertools import product, combinations, permutations
from random import Random
from functools import lru_cache
rng=Random(130409)
def bits(x):
    while x:
        y=x&(-x)
        yield y.bit_length()-1
        x^=y
def powerset(n): return range(1<<n)
def packsets(sets):
    return [sum(1<<i for i in s) for s in sets]
def exact(n,s):
    neighbors=[[] for _ in range(n)]
    for e in s:
        for i in bits(e): neighbors[i].append(e)
    @lru_cache(None)
    def rec(v):
        if not v:return True
        best=min(bits(v),key=lambda i: len(neighbors[i]))
        return any(rec(v^e) for e in neighbors[best] if v&e==e)
    return rec((1<<n)-1)
def minimum_cover(n,s):
    neighbors=[[] for _ in range(n)]
    for e in s:
        for i in bits(e): neighbors[i].append(e)
    @lru_cache(None)
    def rec(v):
        if not v:return 0
        best=min(bits(v),key=lambda i: len(neighbors[i]))
        return 1+min((rec(v&~e) for e in neighbors[best]),default=100)
    return rec((1<<n)-1)
def selector3(batch,r,n):
    # the first 3*r*n coordinates are the candidate per-colour blocks
    off=3*r*n
    triples=[]
    for a,b,c in product(range(r),repeat=3):
        for x,y,z in batch[(a*r+b)*r+c]:
            triples.append([a*n+x,(r+b)*n+y,(2*r+c)*n+z])
    for col in range(3):
        for l in range(r-1):
            for i in range(n):
                triples.append([off+i,off+n+i,(col*r+l)*n+i])
                triples.append([off+i,off+n+(i+1)%n,(col*r+l+1)*n+i])
            off += 2*n
    assert off==3*(3*r-2)*n
    return off,packsets(triples)
def ptm(n,instance):
    s=set(instance)
    return any(all((i,j[i],k[i]) in s for i in range(n)) for j in permutations(range(n)) for k in permutations(range(n)))
nsel=0
for n,r,reps in [(1,2,256),(2,2,600),(2,3,40),(3,2,80)]:
    ts=list(product(range(n),repeat=3))
    for h in range(reps):
        if n==1:
            batch=[[ts[0]] if h>>a&1 else [] for a in range(8)]
        else:
            batch=[[e for e in ts if rng.random()<.17] for i in range(r**3)]
        m,s=selector3(batch,r,n)
        assert exact(m,s)==any(ptm(n,i) for i in batch)
        nsel+=1
print('三部匹配选择器核查',nsel,'批通过')
def composition(batch,a,b,n,m):
    A=2**a; B=2**b
    U=[]
    def add(*x):
        U.append(x)
        return len(U)-1
    P=[add('P',i) for i in range(n)]
    Q=[add('Q',j) for j in range(b)]
    D={(i,h,v):add('D',i,h,v) for i in range(n-1) for h in range(a) for v in range(2)}
    C={(j,h):add('C',j,h) for j in range(B) for h in range(m)}
    sets=[]
    for i,y,x in product(range(n),range(A),range(2)):
        e={P[i]}
        if i<n-1:e.update(D[i,h,(y>>h)&1] for h in range(a))
        if i>0:e.update(D[i-1,h,1-((y>>h)&1)] for h in range(a))
        for j,h in product(range(B),range(m)):
            if (i,x) in batch[y*B+j][h]: e.add(C[j,h])
        sets.append(e)
    for h,x in product(range(b),range(2)):
        sets.append({Q[h]}|{e for (j,z),e in C.items() if ((j>>h)&1)!=x})
    sets.append(set(C.values()))
    assert len(U)==n+b+2*(n-1)*a+B*m
    assert len(sets)==2*n*A+2*b+1
    return len(U),packsets(sets),n+b
def sat(f,n):
    return any(all(any(x[i]==v for i,v in c) for c in f) for x in product(range(2),repeat=n))
nc=0
for n,m,a,b in [(2,4,1,1),(3,4,1,2),(2,6,2,1)]:
    for h in range(80):
        batch=[[{(rng.randrange(n),rng.randrange(2)) for _ in range(rng.randrange(1,3))} for _ in range(m)] for _ in range(2**(a+b))]
        k,s,K=composition(batch,a,b,n,m)
        assert minimum_cover(k,s)==K+int(not any(sat(f,n) for f in batch))
        nc+=1
print('矩形分组合成',nc,'批通过')
nm=0
for n in range(1,7):
    for a in product(range(n),repeat=n):
        for b in range(n):
            ok=sorted(i+a[i] for i in range(n))==[i+b for i in range(n)] and sorted(i-a[i] for i in range(n))==[i-b for i in range(n)]
            assert ok==all(x==b for x in a)
            nm+=1
print('双排选择器',nm,'例通过')
def alpha(adj):
    @lru_cache(None)
    def rec(sel):
        if not sel: return 0
        i=max(bits(sel),key=lambda j: (adj[j]&sel).bit_count())
        off=sel^(1<<i)
        return max(rec(off),1+rec(off&~adj[i]))
    return rec((1<<len(adj))-1)
def disallow(i,j):
    adj[i]|=1<<j
    adj[j]|=1<<i
adj=[0]*5
for i,j in combinations(range(4),2):
    if (i,j)!=(0,1):disallow(i,j)
disallow(0,4);disallow(1,4)
assert [t.bit_count() for t in adj]==[3,3,3,3,2] and alpha(adj)==alpha([a&15 for a in adj[:4]])==2
na=0
for n in range(1,5):
    for _ in range(180):
        pool=[(i,rng.randrange(2)) for i in range(n) for _ in range(rng.randrange(1,4))]
        rng.shuffle(pool)
        clauses=[]
        while pool:
            k=rng.randrange(1,4);clauses.append(pool[:k]);pool=pool[k:]
        d=sum(map(len,clauses));adj=[0]*(3*d)
        starts=[];idx=0
        for i in range(n):
            de=sum(j==i for cl in clauses for j,v in cl)
            starts.append(idx)
            for r in range(2*de):disallow(idx+r,idx+(r+1)%(2*de))
            idx+=2*de
        for cl in clauses:
            for i,j in combinations(range(idx,idx+len(cl)),2):
                disallow(i,j)
            for i,v in cl:
                disallow(idx,starts[i]+1-v);idx+=1;starts[i]+=2
        assert max(a.bit_count() for a in adj)<=3
        best=max(sum(any(x[i]==v for i,v in cl) for cl in clauses) for x in product(range(2),repeat=n))
        assert alpha(adj)==d+best
        na+=1
print('变量圈、子句与三正则补件',na,'例通过')
# 必经分量与可选点分解。在三个必经点和三个可选点上枚举所有单位边图。
def comps(vs,edges):
    blocks={v:{v} for v in vs}
    for a,b in edges:
        if a in blocks and b in blocks:
            joined=blocks[a]|blocks[b]
            for v in joined:blocks[v]=joined
    return [vs for v,vs in blocks.items() if v==min(vs)]
ncc=0
edges=list(combinations(range(6),2))
terms=set(range(3));opt=set(range(3,6))
for mask in range(1<<len(edges)):
    es={edges[i] for i in bits(mask)}
    bs=comps(terms,es)
    cover=[{v for v in opt if any((j,v) in es for j in b)} for b in bs]
    J=[(a,b) for a,b in combinations(opt,2) if (a,b) in es or any({a,b}<=D for D in cover)]
    for y in range(8):
        P={i+3 for i in bits(y)}
        h=sum(not P.intersection(D) for D in cover)
        assert len(comps(P|terms,es))==h+len(comps(P,J))
        ncc+=1
print('一般单位图的分量恒等式',ncc,'例通过')
