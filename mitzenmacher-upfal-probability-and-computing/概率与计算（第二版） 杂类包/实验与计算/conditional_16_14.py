"""Exercise 16.14(c). Integer certificate for the two strict inequalities.
The integer bounds also cover counts rounded to the nearest integer at c=10**9.
No floating point is used in assertions."""
from math import isqrt
from fractions import Fraction as F
s,b,t,N=24,8,576,585
load_a=[36]+11*[24]+12*[23]
load_b=[0]+[26]+22*[25]
def pairs(load):
    return sum(k*(k-1) for k in load)
assert sum(load_a)==sum(load_b)==t and len(load_a)==len(load_b)==s
assert 2*pairs(load_a)+pairs(load_b)<=3*t*(t-1)//s
print('ordered pairs',pairs(load_a),pairs(load_b))
p=F(2,3)
assert (1-p)/b==F(1,s)
assert p*load_a[0]/t==F(1,s)
print('heavy/light collision',p*F(t-load_a[0],t)/(s-1)+(1-p)*F(b-1,b)/(s-1))
assert p*F(t-load_a[0],t)/(s-1)+(1-p)*F(b-1,b)/(s-1) <= F(1,s)
u=10**9
q=[0]+[isqrt((u*u)//(r**3)) for r in range(1,N+1)]
tail_lo=F(sum(q[b+1:N]),u)
f_hi=F(sum(q)+N,u)
print('lower bound tail',tail_lo,'upper bound total',f_hi)
assert tail_lo>F(6029,10000) and f_hi<F(253,100)
assert (tail_lo/16)**2>(f_hi/24)**2/8
assert (F(6029,10000)/16)**2>(F(253,100)/24)**2/8
print('strict violation verified')
