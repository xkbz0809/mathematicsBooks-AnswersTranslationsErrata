"""Small exact consistency tests for the constructions in Chapter 20.
These are checks on the implementations of the constructions, not the proofs.
Run with Python 3 (standard library)."""
from itertools import product
from fractions import Fraction as F
from functools import lru_cache
from random import Random
import math
rng=Random(20)
def forms():
    cases=0
    # Check U recursion, including the largest admissible multiplier.
    for i in range(4):
        K=2**(2**i);M=K*K
        for x in range(M+1):
            u,v=divmod(x,K)
            assert u<=K and v<K and (u!=K or v==0)
            y=F((x%101)-50,37)
            assert x*y==K*(u*y)+v*y
            cases+=1
    # All nontrivial possible exponent/base pairs that can be true.
    count=0
    for i in range(4):
        K=2**(2**i);M=K*K
        for x in range(2,2**(i+1)+1):
            for y in range(2,K+1):
                if y**x>M:break
                h,e=divmod(x,2);v=y**h
                assert max(v,y,h)<=K and v*v*y**e==y**x
                count+=1
    for i in range(9):
        L=2**i
        assert (L+1)**2+1<=2**(2*i+3)
        for k in range(120):
            a=rng.getrandbits((L+1)**2);b=rng.randrange(L+1);p=2**b
            assert bool((a>>b)&1)==(a%(2*p)>=p)
    print("20.2.12",cases,"multiplier decompositions,",count,"powers and",9*120,"bit tests")
def regex():
    for m in range(1,400):
        r=m.bit_length()-1
        base={1}
        for j in range(r):base.update(range(2**j,2**(j+1)+1))
        assert base|{i+m-2**r for i in base}==set(range(1,m+1))
    # Hierarchical counter: C_2 for base width 3, all pairs.
    def block(v):return [(a,(v>>a)&1) for a in range(8)]
    def eq_succ(a,b):
        eq=True;succ=not all(x for _,x in a)
        for i,bit in a:
            other=dict(b)[i]
            eq &= bit==other
            carry=all(t for j,t in a if j<i)
            succ &= (bit^carry)==other
        return eq,succ
    for i,j in product(range(256),repeat=2):
        assert eq_succ(block(i),block(j))==(i==j,j==i+1)
    print("20.2.13 399 repeat ranges and 65536 comparisons")
def leaf():
    for t in range(1,8):
        vals=[]
        for v,a in product(range(2**t-1),(0,1)):
            small=''.join(str(a if u==2**t-1 else int(u<v)) for u in range(2**t))
            vals.append(int(small*4,2))
            assert vals[-1]%2==a
        assert all(b>a for a,b in zip(vals,vals[1:]))
    i=4
    words=[j for j in range(2**(i*i))]
    assert len(set(words))==2**(i*i) and sum(x.bit_count() for x in words)==i*i*(1<<(i*i-1))
    print("20.2.14 ordered blocks t=1..7, marker i=4")
def queues():
    # Independent simulation of the forbidden-pair routing construction.
    # X,Y,u,e are bits. Y must be the chosen u in universal state X=0, e if X=1.
    clauses=[]
    for bad in product((0,1),repeat=4):
        x,y,u,e=bad
        if y!=(e if x else u):clauses.append(tuple((j,1-b) for j,b in enumerate(bad)))
    constraints=[]
    for c,row in enumerate(clauses):
        for r,(j,b) in enumerate(row):constraints.append((0,4+c,r,j,1-b))
    constraints.extend([(1,1,0,0,1),(1,1,1,0,0)])
    D=len(constraints)+10
    def events(t,a,coin):
        yield t*D+4+coin,"Q"
        yield t*D+5-a[2],"Q"
        for k,(future,i,v,j,w) in enumerate(constraints):
            if a[i]==v:yield (t+future)*D+6+k,k
            if a[j]==w:yield t*D+6+k,k
    def choose(bits):
        return bits+tuple(next((r for r,(j,b) in enumerate(clause) if bits[j]==b),0) for clause in clauses)
    comparisons=0
    for a,b in product(product((0,1),repeat=4),repeat=2):
        for c,d in product((0,1),repeat=2):
            events01=[z for z in list(events(0,choose(a),c))+list(events(1,choose(b),d)) if z[0]<2*D]
            ok=all(y==(e if x else u) for x,y,u,e in (a,b)) and a[1]==b[0] and a[2]==c and b[2]==d
            assert (len(events01)==len(set(events01)))==ok
            comparisons+=1
    print("20.2.15",comparisons,"two-round scheduling traces")
def interpolation():
    q=101
    def elt(C,x,y):a,b,c,d=C;return (a+b*x+c*y+d*x*y)%q
    for _ in range(125):
        C=[rng.randrange(q) for _ in range(4)]
        z,w=rng.sample(range(q),2)
        for j in range(80):
            x,y=rng.randrange(q),rng.randrange(q)
            assert elt(C,x,y)==((w-y)*elt(C,x,z)+(y-z)*elt(C,x,w))*pow(w-z,-1,q)%q
    # Distinct Boolean tables which differ by one entry; weighted sum at
    # all Boolean points equals the corresponding indicator of the defect.
    n=0
    for v in product((0,1),repeat=6):
        for w in product((0,1),repeat=6):
            assert math.prod(a*b+(1-a)*(1-b) for a,b in zip(v,w))==int(v==w)
            n+=1
    print("20.2.16 10000 affine interpolation and",n,"Boolean weight tests")
if __name__=='__main__':
    forms();regex();leaf();queues();interpolation()
