"""GTM 97, III.2–3. Verify power series over Z through q^M. Python 3, no dependencies.
Usage: python3 iii_series.py [M]. A finite check supplements the proofs in the solution volume.
"""
from math import isqrt
from sys import argv
M = int(argv[1]) if len(argv)>1 else 256
assert M>=32
unit = [1]+[0]*M

def add(*terms):
    return [sum(row) for row in zip(*terms)]

def mul(a,b):
    z=[0]*(M+1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b[:M-i+1]):
                z[i+j]+=x*y
    return z

def scale(a,c):
    return [c*x for x in a]

def shift(a,j):
    return [0]*j+a[:M+1-j]

def P(*factors):
    """List (r,m) represents the m-th power of the Euler product at q^r."""
    z=unit.copy()
    for r,power in factors:
        for j in range(r,M+1,r):
            for _ in range(abs(power)):
                if power>=0:
                    for u in range(M,j-1,-1):
                        z[u]-=z[u-j]
                else:
                    for u in range(j,M+1):
                        z[u]+=z[u-j]
    return z

def check(title,a,b):
    assert len(a)==len(b)==M+1
    for j,(x,y) in enumerate(zip(a,b)):
        if x!=y:
            raise ArithmeticError((title,j,x,y))
    print("PASS",title)

def sigma(k):
    z=[0]*(M+1)
    for d in range(1,M+1):
        for n in range(d,M+1,d):
            z[n]+=d**k
    return z

def D(a):
    return [j*x for j,x in enumerate(a)]

s={k:sigma(k) for k in range(1,14,2)}
e2,e4,e6,e8,e10,e14=[add(unit,scale(s[k-1],b)) for k,b in [(2,-24),(4,240),(6,-504),(8,480),(10,-264),(14,-24)]]
d=shift(P((1,24)),1)
check("III.2 (2.15)/(2.37)",scale(d,1728),add(mul(mul(e4,e4),e4),scale(mul(e6,e6),-1)))
check("III.2 3(a) 8",mul(e4,e4),e8)
check("III.2 3(a) 10",mul(e4,e6),e10)
check("III.2 3(a) 14",mul(e6,e8),e14)
check("III.2 4(a)",scale(d,762048),add(scale(unit,691),scale(s[11],65520),scale(mul(e6,e6),-691)))
check("III.2 4(b)",scale(d,756),add(scale(s[11],65),scale(s[5],691),scale(mul(s[5],s[5]),-691*252)))
check("III.2 4(c)",[x%691 for x in d],[x%691 for x in s[11]])
check("III.2 8(a) 6",e6,add(mul(e2,e4),scale(D(e4),-3)))
check("III.2 8(a) 8",e8,add(mul(e2,e6),scale(D(e6),-2)))
pent=[0]*(M+1)
for i in range(-isqrt(M)-1,isqrt(M)+2):
    v=i*(3*i-1)//2
    if v<=M:
        pent[v]=(-1)**(abs(i))
check("III.2 9(c)",P((1,1)),pent)
theta=unit.copy()
for n in range(1,isqrt(M)+1):
    theta[n*n]=2
x=mul(mul(theta,theta),mul(theta,theta))
f=[a*(n%2) for n,a in enumerate(s[1])]
check("III.3 8(e)",[a*(-1)**n for n,a in enumerate(P((1,1)))],P((2,3),(1,-1),(4,-1)))
check("III.3 10(d)",f,shift(P((4,8),(2,-4)),1))
check("III.3 11(c)",x,P((2,20),(1,-8),(4,-8)))
check("III.3 11(d)",theta,P((2,5),(1,-2),(4,-2)))
check("III.3 15(c)",scale(P((1,8),(2,-4)),-1),add(scale(x,-1),scale(f,16)))
check("III.3 17(h)",shift(P((2,12)),1),mul(mul(x,f),add(x,scale(f,-16))))
print("Exact checks include terms q^0 through q^%d." % M)

