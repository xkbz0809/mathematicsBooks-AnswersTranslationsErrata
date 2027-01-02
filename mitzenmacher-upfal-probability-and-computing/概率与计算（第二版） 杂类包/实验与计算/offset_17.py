"""Chapter 17, E350. Exact rational certificate for four integrations.
Each coefficient array is in increasing degree. No fitted coefficients."""
from fractions import Fraction as F
def multiply(p,q):
    h=[F(0)]*(len(p)+len(q)-1)
    for i,a in enumerate(p):
        if a:
            for j,b in enumerate(q):
                if b:h[i+j]+=a*b
    return h
p=[0,1,0,0,-F(1,4),0,0,F(3,28)]
for j in range(1,6):
    print('P',j,'degree',len(p)-1,'sum at 1',float(sum(p)))
    if j<5:
        p=[0]+[F(c,k+1) for k,c in enumerate(multiply(multiply(p,p),p))]
assert 0<sum(p)<F(9,10**37)
# Verify (36 ln(10)-ln(2)/2)/243 > 1/3 by e^81*sqrt(2)<10^36.
# e < 2.72 follows by bounding the series from k=6 by (1/720)/(1-1/7).
assert F(163,60)+F(7,4320)<F(272,100)
assert 2*F(272,100)**162<10**72
print("Both rational bounds passed.")
