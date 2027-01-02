"""GTM 97 IV.2, checks with exact integers/rationals, no third-party libraries.
Run beside iii_series.py as python3 iv_coeff.py [M]. The checks are finite.
We construct E and the rescaled F from their low-weight polynomial expressions
and compute L-values independently from the finite Bernoulli sums.
"""
from fractions import Fraction as Q
from math import isqrt
from iii_series import M,mul,theta,f,x,add,scale,check,unit

def chi(D,j):
    """Kronecker (D/j), j>0."""
    a=1
    while j%2==0:
        if D%2==0:
            return 0
        if D%8 in (3,5):
            a=-a
        j//=2
    m=D%j
    while m:
        while m%2==0:
            m//=2
            if j%8 in (3,5):
                a=-a
        if j%4==m%4==3:
            a=-a
        m,j=j%m,m
    return a if j==1 else 0

def L(D,t):
    """L(chi_D,1-t) = -N^(t-1) / t * sum chi(a) B_t(a/N)."""
    N=abs(D)
    if t==2:
        return -Q(sum(chi(D,a)*(6*a**2-6*N*a+N*N)
                      for a in range(1,N+1)),12*N)
    if t==3:
        return -Q(sum(chi(D,a)*(2*a**3-3*a*a*N+a*N*N)
                      for a in range(1,N+1)),6*N)
    raise ValueError(t)

def factors(n):
    p=2
    while p*p<=n:
        v=0
        while n%p==0:
            v+=1
            n//=p
        if v:
            yield p,v
        p+=1
    if n>1:
        yield n,1

def local(D,t,m,at2=True):
    prod=1
    for p,v in factors(m):
        if p==2 and not at2:
            prod*=p**((2*t-1)*v)
        else:
            a=p**(2*t-1)
            prod*=sum(a**h for h in range(v+1))-chi(D,p)*p**(t-1)*sum(a**h for h in range(v))
    return prod

for t,z,b in [(2,Q(1,120),-4),(3,Q(-1,252),2)]:
    k=2*t+1
    e=(-1)**t
    u=Q(1,2**t)
    # In the basis theta^k, theta^(k-4) F, normalized B = (1+i^k)2^(-k/2) F_(k/2).
    v=theta if k==5 else mul(theta,mul(theta,theta))
    T=mul(v,x)
    A=add(T,scale(mul(v,f),-16))
    B=scale(mul(v,f),b)
    H=scale(add(A,B),z)
    check('IV.2 9, theta^%d'%k,T,add(A,scale(B,(-1)**(t+1)*2**t)))
    aa,bb,hh=[None]*(M+1),[None]*(M+1),[None]*(M+1)
    aa[0],bb[0],hh[0]=1,0,z
    for l in range(1,M+1):
        if any(vv>=2 for p,vv in factors(l)):
            continue
        D=e*l if e*l%4==1 else 4*e*l
        value=L(D,t)
        if D%4==1:
            A0=value/z*(1+2*u*chi(D,2))/(2*(1+u*chi(D,2)))
            B0=value/z/(2*(1+u*chi(D,2)))
        else:
            A0=value/z/(1-2**(2*t))
            B0=-A0
            if 4*l<=M:
                assert A[4*l]==value/z*(1-2*u*u)/(2-2*u*u)
                assert B[4*l]==value/z/(2-2*u*u)
        assert A[l]==A0 and B[l]==B0, (k,l,A[l],B[l],A0,B0)
        for m in range(1,isqrt(M//l)+1):
            n=l*m*m
            bb[n]=B0*local(D,t,m,False)
            hh[n]=value*local(D,t,m) if D%4==1 else (
                  0 if m%2==1 else value*local(D,t,m//2))
            # At 2, (2.32) alone does not determine a. Recover the 2-primary
            # factor from (2.31), (2.34) and H/z=A+B, independently of A.
            if m%2:
                aa[n]=A0*local(D,t,m)
            else:
                odd=m
                while odd%2==0:
                    odd//=2
                m2=m//odd
                c2=value*local(D,t,m2 if D%4==1 else m2//2)
                a2=c2/z-B0*local(D,t,m2,False)
                aa[n]=a2*local(D,t,odd)
            assert aa[n]==hh[n]/z-bb[n]
    check('IV.2 (2.16),(2.17),(2.31), k=%d'%k,B,bb)
    check('IV.2 (2.18)-(2.20),(2.32), k=%d'%k,A,aa)
    check('IV.2 (2.34), k=%d'%k,H,hh)
    print('PASS through q^%d, k=%d, c_0=%s, c_1=%s' % (M,k,H[0],H[1]))

