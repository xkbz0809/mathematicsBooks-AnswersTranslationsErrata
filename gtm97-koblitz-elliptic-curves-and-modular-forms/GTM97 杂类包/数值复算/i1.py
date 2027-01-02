"""第 I 章开头、图 I.3 和 I.1 第 2、6、7 题。仅用整数与有理数。
关于 101 的「首例」按解答中先 a 后 b 的递增次序。最后一段只核对 157 的边长和面积。
"""
from math import gcd, isqrt
from fractions import Fraction
from collections import Counter


def verify_triangle(n, x, y, z):
    assert 0 < min(x, y) < max(x, y) < z
    assert x*x + y*y == z*z
    assert x*y == 2*n
    print('PASS', n, 'X =', x, 'Y =', y, 'Z =', z)


def sfpart(n):
    """删去各素因子指数的偶数部分。"""
    p = 2
    while p*p <= n:
        while n % (p*p) == 0:
            n //= p*p
        p += 1
    return n


def parameter(n, a, b):
    assert a > b > 0 and gcd(a, b) == 1 and (a+b) % 2
    area = a*b*(a-b)*(a+b)
    s = isqrt(area//n)
    assert area == n*s*s
    X, Y, Z = a*a-b*b, 2*a*b, a*a+b*b
    print('a, b =', a, b, 's =', s, 'triple =', X, Y, Z)
    verify_triangle(n, Fraction(X, s), Fraction(Y, s), Fraction(Z, s))


parameter(7, 16, 9)
outputs = {}
for a in range(2, 26):
    for b in range(1, a):
        if gcd(a, b) == 1 and (a+b) % 2:
            outputs.setdefault(sfpart(a*b*(a-b)*(a+b)), (a,b))
assert list(outputs)[:12] == [6,30,15,21,210,5,330,70,231,546,14,390]
assert list(outputs.values())[:12] == [(2,1),(3,2),(4,1),(4,3),(5,2),(5,4),
                                       (6,5),(7,2),(7,4),(7,6),(8,1),(8,5)]
print('PASS I.1 #2', list(outputs)[:12])
assert outputs[41] == (25,16)
parameter(41, 25, 16)

# 与题解逐个计平方根的方法独立，先对整个立方盒的三元组作直方图。
counts = {}
for d in (8,32):
    counts[d] = Counter(2*x*x+y*y+d*z*z
                        for x in range(-4,5)
                        for y in range(-6,7)
                        for z in range(-2,3))
test = [n for n in range(1,42,2) if n%8 in (1,3) and sfpart(n) == n]
assert test == [1,3,11,17,19,33,35,41]
assert [counts[8][n] for n in test] == [2,4,12,16,12,16,24,32]
assert [counts[32][n] for n in test] == [2,4,4,4,4,12,8,16]
assert [n for n in test if counts[8][n] == 2*counts[32][n]] == [41]
print('PASS I.1 #6–7 (n, N8, N32)', [(n,counts[8][n],counts[32][n]) for n in test])

# 为什么只需两个不超过 600 的参数
# a,b,a+b,a-b 两两互素，面积为 101 乘平方，故恰有一个因子是 101 乘平方，其余均为平方。
# (1) 若例外是 a+b 或 a-b，sqrt(a),sqrt(b) 是本原勾股数组的两边。
#     若 a+b 为平方，第三边为 sqrt(a+b)，前两者是直角边。
#     若 a-b 为平方，斜边为 sqrt(a)，另两边为 sqrt(b),sqrt(a-b)。
#     斜边至多 sqrt(2*limit)，勾股参数不超过 (2*limit)^(1/4)。
# (2) 若 a+b 和 a-b 都是奇平方，设它们的正根为 P+Q 和 P-Q。
#     则 P,Q 互素、奇偶相反，a=P²+Q²，b=2PQ。
#     若 b=101v²，v 必偶。此时 (P,Q,sqrt(a)) 为本原勾股数组，面积
#     101(v/2)²，给出更小的 a 参数，故不可能是首例。
#     若 a=101u²，则 2PQ 为平方，故 P,Q 是 m²、2r²（不计次序）。
#     m,r 也不超过 (2*limit)^(1/4)。
limit = 46_000_000_000
assert 600**4 > 2*limit
candidates = set()


def candidate(a,b):
    if not (0 < b < a <= limit and (a+b)%2 and gcd(a,b)==1):
        return
    area = a*b*(a-b)*(a+b)
    if area % 101 == 0 and 101*isqrt(area//101)**2 == area:
        candidates.add((a,b))


for m in range(1,601):
    for r in range(1,601):
        p, q = m*m, 2*r*r
        candidate(p*p+q*q, 2*p*q)
        if m <= r or (m+r)%2 == 0 or gcd(m,r) > 1:
            continue
        X, Y, Z = m*m-r*r, 2*m*r, m*m+r*r
        candidate(max(X,Y)**2, min(X,Y)**2)
        candidate(Z*Z, X*X)
        candidate(Z*Z, Y*Y)
assert candidates == {(44715091781,3975302500)}
parameter(101, *min(candidates))

verify_triangle(157, Fraction(411340519227716149383203,21666555693714761309610),
                Fraction(6803298487826435051217540,411340519227716149383203),
                Fraction(224403517704336969924557513090674863160948472041,
                         8912332268928859588025535178967163570016480830))

