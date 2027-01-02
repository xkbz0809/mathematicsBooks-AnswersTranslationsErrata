"""Finite checks for the constructions in 13.4.8(d). No packages needed."""
from itertools import combinations,permutations,product
from collections import defaultdict

def check_ports():
    tests = 0
    for p in range(2, 301):
        for j in range(1,p):
            a=list(range(j,0,-2))+list(range(2-(j+1)%2,j,2))+list(range(j+1,p+1))
            assert sorted(a)==list(range(1,p+1)) and (a[0],a[-1])==(j,p)
            b=[1 if {x,y}=={1,2} else ((x+y)//2) for x,y in zip(a,a[1:])]
            assert sorted(b)==list(range(1,p))
            assert all(abs(x-z)<=1 and abs(y-z)<=1 for x,y,z in zip(a,a[1:],b))
            tests+=1
    return tests

def connected(G):
    S={0}
    for i in range(len(G)):
        S |= {x for v in S for x in G[v]}
    return len(S)==len(G)

def getfaces(G):
    F=[]
    face={}
    for u in range(len(G)):
        for v in G[u]:
            if (u,v) in face: continue
            a,b=u,v
            f=[]
            while (a,b) not in face:
                face[a,b]=len(F)
                f.append((a,b))
                c=G[b][(G[b].index(a)+1)%len(G[b])]
                a,b=b,c
            assert (a,b)==(u,v)
            F.append(f)
    return F,face

def check_signs(G,E):
    F,d=getfaces(G)
    if len(F)+len(G)!=len(E)+2: return (0,0)
    signs={(u,v):int(u<v) for u in range(len(G)) for v in G[u]}
    def val(C):
        b=0
        for i,(x,y) in enumerate(C):
            b^=signs[x,y] ^ (G[y].index(C[(i+1)%len(C)][1])<=G[y].index(x))
        return b
    err=[1-val(f) for f in F]
    # Kruskal by connectivity while scanning
    root=list(range(len(F)))
    T=[]
    for x,y in E:
        a,b=root[d[x,y]],root[d[y,x]]
        if a==b: continue
        T.append((x,y))
        root=[a if v==b else v for v in root]
    assert len(T)==len(F)-1
    for p,q in T:
        A={d[p,q]}
        for it in range(len(F)):
            for x,y in T:
                if (x,y)==(p,q): continue
                if d[x,y] in A or d[y,x] in A: A|={d[x,y],d[y,x]}
        assert d[q,p] not in A
        if sum(err[f] for f in A)%2:
            signs[p,q]^=1
            signs[q,p]^=1
    assert all(val(f)==1 for f in F)
    cyc=0
    for k in range(3,len(G)+1):
        for P in permutations(range(len(G)),k):
            if P[0]!=min(P): continue
            C=list(zip(P,P[1:]+P[:1]))
            if all(y in G[x] for x,y in C):
                assert val(C)==1,(G,F,C)
                cyc+=1
    return (1,cyc)

def test_planar():
    counter=[0,0]
    for n in range(2,6):
        for m in range(n-1, min(n*(n-1)//2,max(3*n-6,1))+1):
            for E in combinations(combinations(range(n),2),m):
                G=[[] for _ in range(n)]
                for u,v in E: G[u].append(v);G[v].append(u)
                if not connected(G): continue
                for H in product(*[[(row[0],)+tail for tail in permutations(row[1:])] for row in G]):
                    p,c=check_signs(H,E)
                    counter[0]+=p
                    counter[1]+=c
    return tuple(counter)

def test_tours():
    # exhaustive sequence/packet routing test. For each invalid packet, all
    # bits in its slot, including the reported gain, may be chosen adversarially.
    tests=0
    for n in range(2,6):
        L=range(n)
        for X in product(range(n+1),repeat=n):
            Y=list(X)
            missing=iter(x for x in L if x not in X)
            for i,x in enumerate(X):
                if x not in L or x in X[:i]:
                    Y[i]=next(missing)
            assert sorted(Y)==list(L)
            for P in permutations(L):
                bad=sum(int(X[i]!=P[i]) for i in L)
                valid=[(P[i],X[(i+1)%n]) for i in L if X[i]==P[i]]
                cost=bad + len([1 for x,y in valid if y in L and x!=y and y not in (Y[Y.index(x)-1],Y[(Y.index(x)+1)%n])])
                assert cost<=3*bad,(X,Y,P,cost,bad)
                tests+=1
    return tests

if __name__=="__main__":
    print("port paths",check_ports())
    print("rotation systems, oriented test cycles",test_planar())
    print("tour/packet tests",test_tours())
