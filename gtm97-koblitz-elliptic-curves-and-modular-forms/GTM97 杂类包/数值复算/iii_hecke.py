"""GTM 97, III.5. Run in the directory that contains iii_series.py.
All coefficient and matrix checks are exact, with a finite q cut-off.
"""
from math import gcd, isqrt
from iii_series import M, check, mul, add, scale, shift, P, unit, s, d, x, f, e6

def hecke(u,m,k,lev,j):
    return sum(r**(k-1)*u[j*m//(r*r)]
               for r in range(1,m+1) if gcd(r,lev)==1 and gcd(j,m)%r==0)

def test_eigen(u,m,k,N,a):
    for j in range(M//m+1):
        assert hecke(u,m,k,N,j)==a*u[j],(j,m,k,N,a)

def two_by_two(u,v,m,k,N):
    a,b,c,e = u[1],v[1],u[2],v[2]
    det=a*e-b*c
    def col(y):
        l,r=hecke(y,m,k,N,1),hecke(y,m,k,N,2)
        x1,x2 = (e*l-b*r)//det, (a*r-c*l)//det
        for j in range(M//m+1):
            assert hecke(y,m,k,N,j)==x1*u[j]+x2*v[j],(j,m,k,N,x1,x2)
        return x1,x2
    (a1,b1),(a2,b2)=col(u),col(v)
    print('T_%d'%m, ((a1,a2),(b1,b2)),'trace',a1+b2,'det',a1*b2-a2*b1)
    return a1,a2,b1,b2

print('III.5 #2')
a,b,c,e=two_by_two(x,f,2,2,4)
assert (a,b,c,e)==(1,0,16,0)
for m in range(1,M//4+1,2):
    for y in (x,f):
        test_eigen(y,m,2,4,s[1][m])
for j in range(1,M+1):
    h=j
    while h%2==0:
        h//=2
    assert x[j]==(24 if j%2==0 else 8)*s[1][h]

print('III.5 #4')
u=shift(P((1,8),(2,8)),1)
v=[0 if j%2 else u[j//2] for j in range(M+1)]
assert two_by_two(u,v,2,8,4)==(-8,1,0,0)
for m in range(1,M//4+1):
    test_eigen(u,m,8,4,u[m])
    test_eigen(add(u,scale(v,8)),m,8,4,u[m] if m%2 else 0)

print('III.5 #6')
f1,f2=mul(d,d),mul(d,mul(e6,e6))
print('f1',f1[:8])
print('f2',f2[:8])
a,b,c,e=two_by_two(f1,f2,2,24,1)
assert (a+e)==1080 and a*e-b*c==-(2**10)*9*2221
assert (a-e)**2+4*b*c==24**2*144169
for m in (3,4,5):
    a,b,c,e=two_by_two(f1,f2,m,24,1)
    assert a+e==3144*f1[m]+2*f2[m]
print('PASS, checked coefficients in each T_m through q^floor(%d/m)'%M)


# E086。沿用 III.3 第 11 题，A = (1 0; 2 1)，X=Θ⁴，Y=Θ²。
# 令 t=q^(1/2)，P(q)=Σ_{j>=0} q^{j(j+1)}。换元后
# Y|A=4tP(q)^2，X|A=16F，F|A=X/16。
# 对 u=YF(X−16F)，计算 4(u|A)/t。常数项为 −1，故 u|A 的首项为 −t/4。
psi = [0]*(M+1)
for j in range(isqrt(M)+1):
    if j*(j+1) <= M:
        psi[j*(j+1)] = 1
psi2 = mul(psi, psi)
check('E086: X at 1/2', shift(mul(psi2,psi2),1),f)
u4 = mul(mul(psi2,x), add(scale(f,16),scale(x,-1)))
assert u4[0] == -1
print('PASS E086: 4(u|A)/t',u4[:8])

# E092a。验证定理后反例，用四倍系数保持整数运算。
# h4=4h，g4=4g，χ 是模 4 的非主特征标，再诱导到模 12。
from iii_series import theta
h4 = mul(theta, theta)
g4 = [0 if j%3 else h4[j//3] for j in range(M+1)]
assert h4[1] == 4 and g4[1] == 0
assert all(h4[3*j]==g4[j] and g4[3*j]==h4[j] for j in range(M//3+1))
plus,minus = add(h4,g4),add(h4,scale(g4,-1))
assert (plus[3],minus[3]) == (4,-4)
for m in range(1,M//4+1):
    if gcd(m,12) == 1:
        assert plus[m] == minus[m]
    for a in (plus,minus):
        for j in range(M//m+1):
            val = sum((1 if r%4==1 else -1)*a[j*m//(r*r)]
                      for r in range(1,m+1) if gcd(r,12)==1 and gcd(j,m)%r==0)
            assert 4*val == a[m]*a[j], (m,j,val,a[m],a[j])
print('PASS E092a: T_m through m=%s, coefficients through floor(%s/m)'%(M//4,M))

