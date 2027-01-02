from fractions import Fraction as F
from itertools import combinations
from random import Random
rng=Random(145)
def solve(A,b):
    m=len(A); M=[[*map(F,row),F(v)]for row,v in zip(A,b)]
    for i in range(m):
        for j in range(i,m):
            if M[j][i]:break
        M[i],M[j]=M[j],M[i]
        a=M[i][i];M[i]=[x/a for x in M[i]]
        for j in range(m):
            if i==j or M[j][i]==0:continue
            a=M[j][i];M[j]=[x-a*y for x,y in zip(M[j],M[i])]
    return [r[-1]for r in M]
def hitting(P,t):
    n=len(P);A=[[F(i==j) for j in range(n)]for i in range(n)];b=[int(i!=t)for i in range(n)]
    for i,nb in enumerate(P):
        if i!=t:
            for v in nb:A[i][v]-=F(1,len(nb))
    return solve(A,b)
def hammer(n):
    P=[list(range(n))for _ in range(n)]
    P[0].append(n)
    for j in range(n,2*n):
        P.append(([j-1] if j>n else [0])+[j]+([j+1]if j<2*n-1 else []))
    assert hitting(P,2*n-1)[0]==n*(n*n+1)+3*n*(n-1)//2
    assert hitting(P,0)[-1]==2*n+3*n*(n-1)//2
    if n>=3:assert hitting(P,1)[0]==n+6
    assert hitting([[i+1,0]for i in range(n-1)]+[[]],n-1)[0]==2**n-2
def reach(G,u):
    a=[u];S={u}
    for x in a:
        for v in G[x]:
            if v not in S:S.add(v);a.append(v)
    return S
def miss(r):
    n=2*r+1;m=r*(r-1)//2;s=m-r+1
    W=[rng.randrange(n)for _ in range(m*s-1)]
    V=set(range(r))
    H=[rng.sample(list(V-{i}),r-1)for i in range(r)]
    E=list(combinations(range(r),2))
    u=0;L=[]
    for j,w in enumerate(W):
        if w>=r-1:continue
        v=H[u][w];L.append(tuple(sorted((u,v))));u=v
    e=min(E,key=L.count); assert L.count(e)<s
    spare=[a for a in E if e[0] not in a];assert len(spare)==s
    sums=0;equations=[]
    for a in L:
        if a in spare:sums^=1<<spare.index(a)
        if a==e:equations.append(sums)
    # Find a nonzero switch pattern by testing this small family.
    x=next(x for x in range(1,1<<s) if all((x&z).bit_count()%2==0 for z in equations))
    G=[]
    for level in (0,1):
        for a in range(r):
            nb=[]
            for b in H[a]:
                f=tuple(sorted((a,b)));switch=(x>>spare.index(f))&1 if f in spare else 0
                nb.append(2*r if f==e and level else (level^switch)*r+b)
            G.append(nb)
    G.append([e[0]+r,e[1]+r])
    assert all(a in G[b]for a in range(n)for b in G[a])
    assert len(reach(G,0))==n
    u=0
    for w in W:
        if w<len(G[u]):u=G[u][w]
        assert u!=2*r
if __name__=='__main__':
    for n in range(1,21):hammer(n)
    k=0
    for n in range(1,6):
        E=list(combinations(range(n),2))
        for b in range(1<<len(E)):
            P=[[i]for i in range(n)]
            for j,(u,v)in enumerate(E):
                if (b>>j)&1:P[u].append(v);P[v].append(u)
            if len(reach(P,0))<n:continue
            k+=1;D=sum(map(len,P))
            for i in range(n):
                H=hitting(P,i)
                assert 1+sum(H[j]for j in P[i])/len(P[i])==F(D,len(P[i]))
                assert max(H)<=D*(n-1)
    for i in range(160):miss(4+i%6)
    print('Hammer and directed hitting times 1..20, stationary return identity for',k,'connected graphs, and 160 port-labelled traversal counterexamples verified.')
