"""重算第 II.6 节的临界值、截断值与尾项界。Python 3.10+，mpmath 1.3.0。"""
from math import isqrt
from mpmath import iv
iv.dps = 40

def coefficients(n, limit):
    """第 II.6 节习题 3。以整数模幂直接计数得到迹。"""
    b = [0] + [1]*limit
    for m in range(2, limit + 1):
        p = next((j for j in range(2, isqrt(m)+1) if m%j == 0),m)
        if 2*n%p == 0:
            b[m] = 0
        elif p == m:
            s = 0
            for x in range(p):
                v = pow(x**3 - n*n*x,(p-1)//2,p)
                s += -1 if v == p-1 else v
            b[m] = -s
        else:
            r = m//p
            b[m] = b[p]*b[r] - (p*b[r//p] if r%p == 0 else 0)
    return b

def coefficients_check(n, limit):
    """按式 (6.6) 枚举主生成元 a+bi，与计点递推独立。"""
    z = [0]*(limit+1)
    B = isqrt(limit)
    for a in range(-B,B+1):
        for b in range(-B,B+1,2) if B%2==0 else range(1-B,B+1,2):
            m = a*a + b*b
            if not (m <= limit and m%2 == 1 and (a+b)%4 == 1):
                continue
            # Jacobi 符号 (n/m)，m 为正奇数
            x,y,j = n%m,m,1
            while x:
                while x%2==0:
                    x//=2
                    if y%8 in (3,5):
                        j = -j
                if x%4==y%4==3:
                    j = -j
                x,y = y%x,x
            if y==1:
                z[m] += j*a
    return z

def compute(n, M):
    """保留 m=1,...,M，按原书的定义从 m=M+1 起是余项。"""
    assert n%8 in (1,2,3) and all(n%(p*p) for p in range(2,isqrt(n)+1))
    b = coefficients(n,M)
    assert b == coefficients_check(n,M)
    d = 2*n*iv.sqrt(2) if n%2 else iv.mpf(2*n)
    q = iv.exp(-iv.pi/d)
    total = sum(2*q**m*b[m]/m for m in range(1,M+1))
    R = 4*q**(M+1)/(1-q)
    # 在区间算术下逐项核对解答中给出的界。
    bounds = {
        (2,24): ('0.92703733','0.92703735','2.19e-8'),
        (3,40): ('1.51384575','1.51384578','3.31e-6'),
        (10,28): ('1.6506','1.6507','0.290'),
        (41,700): ('1.5524e-11','1.5525e-11','8.47e-7')}
    if (n,M) in bounds:
        low, high, bound = map(iv.mpf, bounds[n,M])
        assert low < total and total < high and R < bound, (n,M,total,R)
    if n==41 and M==700:
        assert sum(bool(v) for v in b)==106
    print(f'n={n:2d}, M={M}, 非零系数 {sum(bool(j) for j in b)} 个')
    print('  部分和',total)
    print('  尾项绝对值的上界',R)
    if M < 80:
        print('  非零系数', [(j,v) for j,v in enumerate(b) if v])
if __name__ == '__main__':
    for n,M in ((1,4),(1,24),(2,12),(2,24),(3,24),(3,40),(10,28),(10,100),(41,520),(41,700)):
        compute(n,M)

