"""Exhaustive small convex reductions and exact congruences for squared costs."""
from itertools import combinations, permutations, product
from fractions import Fraction
from math import gcd, isqrt

def polygon(V):
    dirs={}
    for x,y in list(V)+[(1,0),(0,1)]:
        x,y=abs(x),abs(y)
        g=gcd(x,y)
        if g==0:
            continue
        key=x//g,y//g
        dirs[key]=dirs.get(key,0)+g
    w=[(x*dirs[x,y],y*dirs[x,y]) for x,y in sorted(dirs,key=lambda p: (p[0]==0, Fraction(p[1],p[0] or 1)))]
    x,y=0,0
    poly=[]
    for u,v in w+[(-u,-v) for u,v in w]:
        poly.append((x,y))
        x+=u
        y+=v
    assert (x,y)==(0,0)
    return poly

def check_poly(V):
    P=polygon(V)
    n=len(P)
    d=lambda i,j:(P[i][0]-P[j][0])**2+(P[i][1]-P[j][1])**2
    Q=2**80
    def norm(a): return isqrt(a*Q*Q)
    for i in range(n):
        X,Y=P[i]
        x,y=P[(i+1)%n]
        for j in range(n):
            if j==i or j==(i+1)%n:
                continue
            u,v=P[j]
            assert (x-X)*(v-Y)>(y-Y)*(u-X)
    peri=sum(norm(d(i-1,i)) for i in range(n))
    target=2*(sum(norm(u*u+v*v) for u,v in V)+2*Q)
    assert abs(peri-target)<=n+2*len(V)
    D=isqrt(max(d(i,j) for i,j in combinations(range(n),2)))+1
    distances={(i,j):norm(d(i,j)) for i in range(n) for j in range(n)}
    for path in permutations(range(1,n)):
        if path[0]>path[-1] or path==tuple(range(1,n)): continue
        pi=(0,)+path
        v=sum(distances[pi[i-1],pi[i]] for i in range(n))
        assert 4*D**3*(v-peri-n)>=Q

def check_gcd(P):
    n=len(P)
    d=lambda i,j:(P[i][0]-P[j][0])**2+(P[i][1]-P[j][1])**2
    g=0
    for a,b,c,e in permutations(range(n),4):
        g=gcd(g,d(a,b)+d(c,e)-d(a,c)-d(b,e))
    q=sum(d(i-1,i) for i in range(n))
    r=0
    for path in permutations(range(1,n)):
        pi=(0,)+path
        cost=sum(d(pi[i-1],pi[i]) for i in range(n))
        assert cost%2==0
        r=gcd(r,cost-q)
    assert r==g

if __name__=='__main__':
    V=((0,0),(-1,0),(0,-2),(1,1),(-2,-2),(1,2),(2,-1))
    cases=0
    for v in product(V,repeat=2):
        check_poly(v)
        cases+=1
    print('Exhausted polygon tours for',cases,'vector-list inputs.')
    grid=list(product(range(3),repeat=2))
    cases=0
    for n in range(3,8):
        for P in combinations(grid,n):
            check_gcd(P)
            cases+=1
    print('Checked the congruence on all tours of',cases,'grid subsets.')
