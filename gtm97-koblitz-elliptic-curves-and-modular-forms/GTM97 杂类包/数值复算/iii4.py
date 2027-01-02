"""以 theta 级数直接检查第 III.4 节式 (4.4) 的分支；浮点复算仅作校对。"""
import cmath
from math import sqrt, pi, ceil

def quadratic(a,b):
    factor = -1 if a < 0 and b < 0 else 1
    b = abs(b)
    p = 3
    while b > 1:
        while b % p == 0:
            v = pow(a,(p-1)//2,p)
            factor *= (-1 if v == p-1 else v)
            b //= p
        p += 2
    return factor

def phi(z):
    n = ceil(sqrt(52/(pi*z.imag)))
    return 1 + 2*sum(cmath.exp(1j*pi*z*r*r) for r in range(1,n+1))

def calc(c,d,z):
    t = c*z+d
    r = cmath.sqrt(-1j*t) if c>0 else -1j*(1 if d>0 else -1)*cmath.sqrt(1j*t)
    return (1j)**((1-c)//2)*quadratic(d,c)*r

def main():
    n = 0
    err = 0
    for c in range(-7,8,2):
        for d in (-6,-4,-2,2,4,6):
            for a in range(-8,9,2):
                if (a*d-1)%c: continue
                b = (a*d-1)//c
                assert b%2 and a*d-b*c == 1
                for x in (-0.375,0.0,0.375):
                    z = -d/c+x+0.91j
                    lhs = phi((a*z+b)/(c*z+d))
                    rhs = calc(c,d,z)*phi(z)
                    n += 1
                    err = max(err,abs(lhs-rhs))
                    assert abs(lhs-rhs) < 1e-10
                    assert abs(calc(c,d,z)-calc(-c,-d,z)) < 1e-13
    print('III.4 (4.4) samples =',n,'max abs difference =',err)
    z = -3+1j
    assert abs(cmath.sqrt(1j*(z+2))/cmath.sqrt(-1j*(z+2))+1j) < 1e-13
    print('III.4 Q2 principal-root sign change confirmed')
if __name__ == '__main__':
    main()

