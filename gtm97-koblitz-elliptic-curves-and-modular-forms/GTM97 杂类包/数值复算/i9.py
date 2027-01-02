"""第 I.9 节习题 2、3、6。枚举原题指定的小有限域，检查阶与所列群型。
Python 3.10+。型按原书的素数幂循环因子记，G[m] 包括无穷远点。
"""
from collections import Counter
from itertools import product
from math import gcd, prod


def count(p, f, n, c):
    """在 y²=x³−n²x−c 上计点。仅用下列 26 个样例。"""
    fields = {(3, 2), (3, 3), (11, 3)}
    assert f == 1 or (p, f) in fields
    field = list(product(range(p), repeat=f))
    zero = field[0]
    # 扩域采用 X²+1 (p=3)，X³-X-1 (p=3)，X³-X-3 (p=11)。
    # 次数为 2 或 3 时，基域中无根即不可约。
    shift = 1 if p == 3 else 3
    if f == 2:
        assert all((x*x + 1) % p for x in range(p))
    if f == 3:
        assert all((x**3 - x - shift) % p for x in range(p))

    def add(*args):
        return tuple(sum(col) % p for col in zip(*args))

    def scalar(a, x):
        return tuple(a*v % p for v in x)

    def const(a):
        return (a % p,) + (0,)*(f-1)

    def mul(x, y):
        z = [0]*(2*f-1)
        for i, a in enumerate(x):
            for j, b in enumerate(y):
                z[i+j] += a*b
        if f == 2:
            z[0] -= z[2]
        if f == 3:
            for j in (4, 3):
                z[j-2] += z[j]
                z[j-3] += shift*z[j]
        return tuple(v % p for v in z[:f])

    def square(x):
        return mul(x, x)

    sizes = Counter(square(y) for y in field)
    N = N2 = N3 = N4 = 1
    xs = []
    for x in field:
        g = add(mul(square(x), x), scalar(-n*n, x), const(-c))
        v = sizes[g]
        N += v
        if v == 1:
            N2 += 1
            N4 += 1
        if v != 2:
            continue
        xs.append(x)
        # 2P 横坐标 A/B，B=4y²。若 x(2P)=x(P)，则 2P=-P。
        a = add(square(add(scalar(3, square(x)), const(-n*n))), scalar(-8, mul(x, g)))
        b = scalar(4, g)
        if a == mul(x, b):
            N3 += 2
        # 4P=O 当且仅当 (A/B)³−n²(A/B)−c=0。
        if add(mul(square(a), a), scalar(-n*n, mul(a, square(b))),
               scalar(-c, mul(square(b), b))) == zero:
            N4 += 2
    return (N, N2, N3, N4), xs


def main():
    tables = [
        (2, 1, 0, [
            (3,1,(2,2)), (5,1,(2,4)), (7,1,(2,4)), (11,1,(2,2,3)),
            (13,1,(2,4)), (17,1,(4,4)), (19,1,(2,2,5)), (23,1,(2,4,3)),
            (3,2,(4,4)), (3,3,(2,2,7)), (71,1,(2,4,9)), (11,3,(2,2,9,37))]),
        (3, 5, 0, [
            (3,1,(2,2)), (7,1,(2,4)), (11,1,(2,2,3)), (13,1,(2,2,5)),
            (17,1,(2,2,5)), (19,1,(2,2,5)), (23,1,(2,4,3))]),
        (6, 0, 1, [
            (5,1,(2,3)), (7,1,(2,2)), (11,1,(4,3)), (13,1,(2,2,3)),
            (17,1,(2,9)), (19,1,(2,2,7)), (23,1,(8,3))])]
    total = 0
    for question, n, c, table in tables:
        print(f'I.9 习题 {question}    q    #G  #G[2] #G[3] #G[4]    型')
        for p, f, parts in table:
            data, xs = count(p, f, n, c)
            expected = (prod(parts), *(prod(gcd(k, z) for z in parts) for k in (2,3,4)))
            assert data == expected, (question, p, f, data, expected)
            print(f'{p**f:17}', *(f'{k:5}' for k in data), '   ', parts)
            if p <= 23 and f == 1:
                print('    右端是非零平方的 x', [x[0] for x in xs])
            total += 1
    print('PASS I.9，共', total, '行')


if __name__ == '__main__':
    main()
