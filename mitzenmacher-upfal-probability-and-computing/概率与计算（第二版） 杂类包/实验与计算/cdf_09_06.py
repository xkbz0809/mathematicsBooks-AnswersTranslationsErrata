"""Certified Kolmogorov distance, exercise 9.6. Only exact integers and fractions.
At every positive grid node, F_X is exact. A Taylor bracket of the normal
integral and a Machin bracket of pi give rational bounds. Linear interpolation
costs at most (b-a)^2/4 since |(F_X-Phi)''| <= 2. Symmetry and the monotone
tail reduce the search to [0,6]."""
from fractions import Fraction as F
from functools import lru_cache
from math import factorial, comb, isqrt
from heapq import heappush,heappop

def atan_bracket(d,n=44): # n even
    u = sum(F((-1)**j,(2*j+1)*d**(2*j+1)) for j in range(n))
    return u,u+F(1,(2*n+1)*d**(2*n+1))
a,b = atan_bracket(5)
c,d = atan_bracket(239)
p,q = 16*a-4*d,16*b-4*c
S = 10**58
def rsqrt_floor(z):
    return isqrt(S*S*z.denominator//z.numerator)
cl,ch = F(rsqrt_floor(2*q),S),F(rsqrt_floor(2*p)+1,S)
assert 0<cl<ch and 2*q*cl**2<=1<=2*p*ch**2

@lru_cache(None)
def value(z):
    v = 6-z
    tail = sum((-1)**k*comb(12,k)*(v-k)**12 for k in range(int(v)+1))/factorial(12)
    # Integrate the Taylor polynomial for exp(-x^2/2) from 0 to z.
    term=z
    integral=F(0)
    for j in range(142):
        integral += term/(2*j+1)
        term *= -z*z/(2*(j+1))
    upper = integral + term/(2*142+1)
    assert 0 <= integral <= upper
    lo,hi=F(1,2)-tail-ch*upper,F(1,2)-tail-cl*integral
    return max(lo,-hi,0),max(hi,-lo)

H=[]
best=F(-1)
def insert(a,b):
    global best,witness
    for z in (a,b):
        if value(z)[0]>best:
            best,witness=value(z)[0],z
    ub=max(value(a)[1],value(b)[1])+(b-a)**2/4
    heappush(H,(-ub,a,b))
insert(F(0),F(6))
while -H[0][0]-best>F(1,10**23):
    _,a,b=heappop(H)
    m=(a+b)/2
    insert(a,m)
    insert(m,b)
u=-H[0][0]
scale=10**23
print('witness z (near a maximizer):',witness,'~',float(witness))
print('nodes, intervals:',value.cache_info().currsize,len(H))
print('bound on D times 10^23:',int(scale*best),-((-scale*u)//1))
assert best<=u and best>0
