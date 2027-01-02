"""第 IV.4 节。式 (4.2)、加空间、滕内尔的四个特征形式、三元二次型计数、
临界值的交叉检查。用 python3 iv4.py 512。与 iii_series.py、ii6.py 放在一起。
系数计算只用整数。临界值用 mpmath 区间算术和截断尾项界，只做有限项校核。
"""
from math import isqrt
from ii6 import iv,coefficients,coefficients_check
from iii_series import M,mul,scale,add,theta,x,f,P,shift,d,check

def th(m):
    return [theta[n//m] if n%m==0 else 0 for n in range(M+1)]

def sub(a,b):
    return add(a,scale(b,-1))

def primes(m):
    return [p for p in range(2,m+1) if all(p%j for j in range(2,isqrt(p)+1))]

def chi2(a):
    return 0 if a%2==0 else (1 if a%8 in (1,7) else -1)

def leg(a,p):
    if p==2:
        return chi2(a)
    v=pow(a,(p-1)//2,p)
    return v if v<2 else -1

def hecke(a,p,lam,epsilon=1,plus=False):
    pp=p*p
    for n in range(1,M//pp+1):
        if plus and p==2 and (-1)**lam*n%4 in (2,3):
            yield 0
        else:
            c=a[pp*n]+epsilon*p**(lam-1)*leg((-1)**lam*n,p)*a[n]
            if n%pp==0:
                c+=epsilon**2*p**(2*lam-1)*a[n//pp]
            yield c

def test_eigen(a,b,lam,psi,plus=False):
    for p in primes(isqrt(M)):
        for n,c in enumerate(hecke(a,p,lam,psi(p),plus),1):
            assert c==a[n]*b[p],(p,n,c,a[n]*b[p])

D=mul(theta,mul(f,sub(x,scale(f,16))))
B=shift(P((1,8),(2,8)),1)
assert D[4]==B[2]==-8
test_eigen(D,B,4,lambda p:int(p!=2))
C=mul(D,sub(x,scale(f,2)))
assert C[2]==0 and C[4]==-56 and C[8]==-240
assert all(v==0 for n,v in enumerate(C) if n%4 in (2,3))
test_eigen(C,d,6,lambda p:1,True)
print('PASS IV.4 (4.2), E115, E118, Kohnen T4+')

f1=shift(P((8,1),(16,1)),1)
Q=sub(scale(th(32),2),th(8))
check('IV.4 p. 219, theta product',scale(f1,2),mul(sub(theta,th(4)),Q))
g=coefficients_check(1,M)
assert g == coefficients(1,M)
check('IV.4 g, point count vs eta',g,shift(P((4,2),(8,2)),1))
A={}
for m in (2,4,8,16):
    A[m]=mul(f1,th(m))
    assert all(v==0 for n,v in enumerate(A[m]) if n%2==0)
    test_eigen(A[m],g,1,lambda p:chi2(p) if m in (4,16) else p%2)
    print('PASS IV.4 eigenform f1 theta(%dz)'%m)
h=[0 if n%2 else A[4][n//2] for n in range(M+1)]
assert h[2]==1
test_eigen(h,g,1,lambda p:p%2)

def count(a,b):
    res=[0]*(M+1)
    for u in range(isqrt(M//a)+1):
        t=a*u*u
        for v in range(isqrt(M-t)+1):
            w=t+v*v
            for z in range(isqrt((M-w)//b)+1):
                res[w+b*z*z]+=2**((u!=0)+(v!=0)+(z!=0))
    return res
for m in [2,4]:
    vals=sub(scale(count(m,32),2),count(m,8))
    check('IV.4 (4.%d), integer triples'%(8+m//2),vals,mul(mul(theta,Q),th(m)))
    assert vals[1::2]==scale(A[m],2)[1::2]
assert all(A[2][p]%4==2 for p in primes(M) if p%8==3)
print('PASS p. 222, prime congruence')
iv.dps=40
beta=iv.gamma(iv.mpf(1)/4)**2/(2*iv.sqrt(2*iv.pi))
def compare(n):
    # Integral of dx/sqrt(x^3-x) from 1 to infinity = B(1/4,1/2)/2.
    assert all(n%(m*m) for m in range(2,isqrt(n)+1))
    idx=n if n%2 else n//2
    coeff=A[2 if n%2 else 4][idx]
    pred=beta*coeff**2/((4 if n%2 else 2)*iv.sqrt(n))
    if n%8 in (5,6,7):
        assert coeff==0
        return
    denom=2*n*(iv.sqrt(2) if n%2 else 1)
    q=iv.exp(-iv.pi/denom)
    k=40*n+16
    b=coefficients_check(n,k)
    S=sum(2*q**m*b[m]/m for m in range(1,k+1))
    R=4*q**(k+1)/(1-q)
    assert abs(pred-S).a<=R.b,(n,pred,S,R)
    assert abs(pred-S).b+R.b<iv.mpf('1e-16'),(n,pred,S,R)
    if n in (1,2,3,10,41):
        print('n=',n,'coefficient=',coeff,'L(1) via IV.4 (4.6)',pred)
tests=[n for n in range(1,min(M,128)+1) if all(n%(m*m) for m in range(2,isqrt(n)+1))]
for n in tests:
    compare(n)
print('Positive root number',sum(n%8 in (1,2,3) for n in tests), 'negative', sum(n%8 in (5,6,7) for n in tests))
print('PASS IV.4 (4.6),',len(tests),'squarefree n up to',max(tests))
for n in [1,5]:
    q=iv.exp(-iv.pi/(n*iv.sqrt(8)))
    b=coefficients_check(n,40)
    old=sum(q**m*b[m] for m in range(1,41))
    new=sum(q**m*b[m]/m for m in range(1,41))
    print('E125 n=',n,'original sum without 8sqrt(n)',old,'dividing by m',new)
    if n==1:
        assert abs(old-new).a>iv.mpf('.006')
    else:
        assert new.a>iv.mpf('.72') and A[2][5]==0

