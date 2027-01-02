"""Finite cross-checks of the algorithms in sections 15.1 and 15.4."""
from itertools import product,permutations,combinations
from math import ceil,log2,log,prod
from random import Random
def reduce_tree(L):
    L=L[:]
    for s in range(ceil(log2(len(L)))):
        for r in range(0,len(L)-(1<<s),2<<s):L[r]+=L[r+(1<<s)]
    return L[0]
def prefixes(L,op):
    if len(L)<=1:return L
    V=prefixes([op(u,v) for u,v in zip(L[::2],L[1::2])],op)
    return [L[0] if i==0 else (V[i//2] if i&1 else op(V[i//2-1],v)) for i,v in enumerate(L)]
def carry(x,y):
    a,b=x;c,d=y
    return (c|d&a,d&b)
def plus(a,b,n):
    terms=[(u&v,u|v) for u,v in zip(((a>>i)&1 for i in range(n)),((b>>i)&1 for i in range(n)))]
    x=prefixes([(0,0)]+terms,carry)
    return sum((((a>>i)^(b>>i)^x[i][0])&1)<<i for i in range(n+1))
def times(a,b,n):
    L=[a<<i if ((b>>i)&1) else 0 for i in range(n)]
    count=0
    while len(L)>2:
        m=len(L);T=[]
        for i in range(m//3):
            x,y,z=L[3*i:3*i+3]
            T+=[((x&y)|(x&z)|(y&z))<<1,x^y^z]
        T+=L[3*(m//3):]
        assert sum(T)==sum(L) and len(T)==ceil(2*m/3)
        L=T;count+=1
    assert count<=ceil(log(2*n,1.5))
    return L[0] if len(L)==1 else plus(*L,2*n)
def determinant(A):
    n=len(A)
    def mul(a,b):
        return [sum(a[k]*b[m-k] for k in range(m+1))for m in range(n+1)]
    Q=[1]+[0]*n
    for r in range(n):
        B=[t[r:] for t in A[r:]]
        v=[1]+[0]*(n-r-1); p=[1]
        for _ in range(n):
            v=[sum(x*y for x,y in zip(row,v)) for row in B]
            p.append(v[0])
        Q=mul(Q,p)
    assert Q[0]==1
    Q[0]=0
    z=R=[1]+[0]*n
    for j in range(n):
        R=mul(R,[-x for x in Q])
        z=[x+y for x,y in zip(z,R)]
    return z[-1]*(-1)**n
def direct(A):
    n=len(A)
    return sum(prod(A[i][v] for i,v in enumerate(p))*(-1)**sum(a>b for i,a in enumerate(p)for b in p[i+1:])for p in permutations(range(n)))
if __name__=='__main__':
    rng=Random(1578)
    for u,v,w in product(product([0,1],repeat=2),repeat=3):assert carry(u,carry(v,w))==carry(carry(u,v),w)
    for n in range(1,512):
        L=[rng.randint(-n,n) for _ in range(n)]; assert reduce_tree(L)==sum(L)
        assert prefixes(L,int.__add__)==[sum(L[:i+1])for i in range(n)]
    print('Parallel reductions and ordered prefix sums for lengths 1..511, all 64 associative tests passed')
    count=0
    for n in range(1,9):
        for a,b in product(range(1<<n),repeat=2):
            assert plus(a,b,n)==a+b and times(a,b,n)==a*b,(a,b,n)
            count+=1
    a,b=0b1001101110,0b1011010011
    assert times(a,b,10)==a*b==449706
    print('All',count,'addition/multiplication pairs up to 8 bits and',a,'*',b,'=',a*b,'passed')
    A=[[1,2],[-1,3]]
    assert determinant(A)==direct(A)==5
    count=0
    for n in range(1,8):
        for i in range(39):
            A=[[rng.randrange(-7,8) for _ in range(n)] for j in range(n)]
            if i%5==0:A[-1]=[0]*n
            elif i%5==1:A[-1][-1]=0
            assert determinant(A)==direct(A),A
            count+=1
    print('Determinants by truncated powers agree with permutation expansion for example 15.1 and',count,'integer matrices, including singular cases.')
if __name__=='__main__':
    from functools import lru_cache
    @lru_cache(None)
    def trees(lo,hi):
        if hi==lo+1:return (lo,)
        return tuple((a,b)for i in range(lo+1,hi)for a in trees(lo,i)for b in trees(i,hi))
    def leafset(T):
        if isinstance(T,int):return [T]
        return leafset(T[0])+leafset(T[1])
    def contract(T,leaves):
        if isinstance(T,int):return T
        a,b=T
        if a in leaves:
            assert b not in leaves
            assert isinstance(b,int) or not any(v in leaves for v in b)
            return contract(b,leaves)
        if b in leaves:
            assert isinstance(a,int) or not any(v in leaves for v in a)
            return contract(a,leaves)
        return (contract(a,leaves),contract(b,leaves))
    def parents(T,d):
        if not isinstance(T,int):
            for i,S in enumerate(T):
                d[S]=i;parents(S,d)
    k=0
    for n in range(1,12):
        for tree in trees(0,n):
            k+=1;L=list(range(n));T=tree
            while len(L)>1:
                d={};parents(T,d)
                old=set(L[::2])
                targets={v for v in old if d[v]==0}
                T=contract(T,targets);d={};parents(T,d)
                assert all(d[v]==1 for v in old-targets)
                T=contract(T,old-targets)
                L=L[1::2]
                assert leafset(T)==L
    print('15.5.4 contraction: both subrounds disjoint and survivors correct for',k,'ordered full binary trees with 1..11 leaves')
    # For fixed vertex order, integrate over all independent candidate sets.
    k=0; worst=(1,None)
    for n in range(2,7):
        pairs=list(combinations(range(n),2))
        for bits in range(1,1<<len(pairs)):
            E=[e for i,e in enumerate(pairs)if (bits>>i)&1]
            d=[0]*n;higher=[0]*n;neighbors=[1<<i for i in range(n)]
            for i,j in E:
                d[i]+=1;d[j]+=1;neighbors[i]|=1<<j;neighbors[j]|=1<<i
            for i,j in E:
                if d[i]<d[j]:i,j=j,i
                higher[j]|=1<<i
            total=0;weight=1
            options=[(1<<i,d[i]-1) if d[i]>=2 else (1<<i,0) for i in range(n)]
            for _,q in options:weight*=q+1
            def expect(i,mask,wt):
                if i<n:
                    b,q=options[i]
                    return expect(i+1,mask|b,wt)+(expect(i+1,mask,wt*q) if q else 0)
                eliminated=0
                for j in range(n):
                    if (1<<j)&mask and not (higher[j]&mask):eliminated|=neighbors[j]
                return wt*sum(1 for u,v in E if (1<<u|1<<v)&eliminated)
            total=expect(0,0,1);k+=1
            assert 16*total>=weight*len(E)
            if total/(weight*len(E))<worst[0]:worst=(total/(weight*len(E)),E)
    print('15.5.12 independent 1/d: all',k,'nonempty labelled graphs up to 6 vertices with fixed tie-breaking passed; minimum exact expected fraction',worst)
