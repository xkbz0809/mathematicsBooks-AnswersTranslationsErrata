"""Supplement for 13.4.8(d), 13.4.9(a). Independent tiny tests of both OR constructions.
Python 3 with numpy and scipy.optimize.milp. Bin edges; cut off subtours explicitly.
"""
import itertools as it
from collections import defaultdict
import numpy as np
from scipy.sparse import lil_matrix
from scipy.optimize import milp, Bounds, LinearConstraint

def merge(inputs,r,n):
    # Each input is B0 - A0 - B1 - ... - A(n-2) - B(n-1), with arbitrary cross edges.
    nv=0;edges=[]
    def fresh():
        nonlocal nv
        nv+=1
        return nv-1
    def edge(a,b):edges.append((a,b))
    def wire(a,b):
        d=fresh();edge(a,d);edge(d,b)
    def mutually_exclusive(a,b,c,d):
        top=[a]+[fresh() for _ in range(4)]+[b]
        bot=[c]+[fresh() for _ in range(4)]+[d]
        for u,v in zip(top[1:5],bot[1:5]):wire(u,v)
        for j in range(5):
            if j!=0:edge(top[j],top[j+1])
            edge(bot[j],bot[j+1])
        return a,top[1]
    A=[[fresh() for _ in range(n-1)] for i in range(r)]
    B=[[fresh() for _ in range(n)] for j in range(r)]
    for idm,pairs in enumerate(inputs):
        i,j=divmod(idm,r)
        for a,b in pairs:edge(A[i][a],B[j][b])
    L,R=fresh(),fresh()
    for b in B:edge(L,b[0]);edge(R,b[-1])
    end=L
    for group in (A,B):
        s,t=fresh(),fresh();wire(end,s);end=t
        for block in group:
            u,v=s,t
            for w in block:
                a,b=fresh(),fresh();wire(end,a);edge(a,b);end=b
                u,v=mutually_exclusive(u,v,a,w)
                u,v=mutually_exclusive(u,v,w,b)
            edge(u,v)
    wire(end,R)
    assert len(set(tuple(sorted(e)) for e in edges))==len(edges)
    return nv,edges

def has_hamilton(H):
    n,edges=H;m=len(edges);deg=lil_matrix((n,m))
    for k,(u,v) in enumerate(edges):deg[u,k]=deg[v,k]=1
    cons=[LinearConstraint(deg.tocsc(),2,2)]
    while True:
        opt=milp(np.zeros(m),integrality=np.ones(m),bounds=Bounds(0,1),constraints=cons)
        if opt.status==2:return False
        assert opt.status==0
        nbr=defaultdict(set)
        for (u,v),x in zip(edges,opt.x):
            if x>.5:nbr[u].add(v);nbr[v].add(u)
        assert all(len(nbr[u])==2 for u in range(n))
        rem=set(range(n))
        while rem:
            q=[rem.pop()]
            for v in q:
                for u in nbr[v]&rem:rem.remove(u);q.append(u)
            if len(q)==n:return True
            sub=set(q)
            vec=np.array([int(a in sub and b in sub) for a,b in edges])
            cons.append(LinearConstraint(vec,ub=len(q)-1))
def bipartite(n,mask):
    return [(a,b) for a in range(n-1) for b in range(n) if (mask>>(a*n+b))&1]
def true(n,pairs):
    for orderA in it.permutations(range(n-1)):
        for m in it.permutations(range(1,n-1)):
            orderB=(0,)+m+(n-1,)
            if all((a,b) in pairs for j,a in enumerate(orderA) for b in orderB[j:j+2]):return True
    return False
def test_ham():
    import random
    sample=random.Random(13)
    for n in (2,3):
        tests=it.product(range(4),repeat=4) if n==2 else [[sample.randrange(64) for _ in range(4)]for _ in range(80)]
        count=good=0
        for inp in tests:
            g=[bipartite(n,i) for i in inp];H=merge(g,2,n)
            ok=any(true(n,a) for a in g)
            assert ok==has_hamilton(H),(inp,ok)
            count+=1;good+=ok
        print('Hamilton OR',count,'on',H[0],'vertices,',good,'yes')
def setcover(batch,n):
    r=(len(batch)-1).bit_length()
    U={('p',i) for i in range(n)}|{('c',j) for j in range(len(batch[0]))}|{(i,k,b) for i in range(n-1) for k in range(r)for b in [0,1]}
    rows=[[] for i in range(n)]
    for h,c in enumerate(batch):
        for i in range(n):
            for x in (i+1,-i-1):
                a={('p',i)}|{('c',k) for k,t in enumerate(c) if x in t}
                if i>0:a.update((i-1,k,1-((h>>k)&1))for k in range(r))
                if i<n-1:a.update((i,k,(h>>k)&1)for k in range(r))
                rows[i].append(a)
    return any(set.union(*s)==U for s in it.product(*rows))
def test_setcover():
    import random
    s=random.Random(32);n=3;good=0
    for _ in range(240):
        batch=[[s.choices([-3,-2,-1,1,2,3],k=3) for _ in range(28)]for _ in range(4)]
        ok=any(all(any(w in cl for w in val) for cl in c) for c in batch for val in it.product((1,-1),(2,-2),(3,-3)))
        assert ok==setcover(batch,n);good+=ok
    print('Set cover OR',240,'batches,',good,'yes')
if __name__=='__main__':
    test_setcover()
    test_ham()
