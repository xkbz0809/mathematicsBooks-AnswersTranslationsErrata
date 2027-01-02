"""第 II.2 节习题 5、7、23 的有限表格验算。Python 3.10+。"""
from math import gcd, prod


def jacobi(q, k, g):
    """q=9 时，a+bi 记作 a+3b，0≤a,b<3。"""
    def mul(x, y):
        if q != 9:
            return x*y % q
        a, b = x % 3, x // 3
        c, d = y % 3, y // 3
        return (a*c-b*d) % 3 + 3*((a*d+b*c) % 3)

    def complement(x):
        if q != 9:
            return (1-x) % q
        return (1-x % 3) % 3 + 3*((-(x//3)) % 3)

    exponents = {}
    elem = 1
    for j in range(q-1):
        exponents[elem] = j
        elem = mul(elem, g)
    assert len(exponents) == q-1 and elem == 1
    table = [0]*k
    for x in range(2, q):
        u, v = exponents[x], exponents[complement(x)]
        table[((2 if k == 4 else 1)*u + v) % k] += 1
    return tuple(table)


# 习题 23 的两张表。第三列给循环因子的阶，按素数幂拆开。
TABLES = {
    5: [
        (1,1,(2,4)), (1,-1,(2,2)),
        (3,1,(2,4,13)), (3,-1,(2,2,37)),
        (5,1,(2,4,401)), (5,-1,(2,2,761)),
        (7,1,(2,4,29,337)), (7,-1,(2,2,29,673)),
        (2,1,(4,8)), (4,1,(8,16,5)), (6,1,(4,8,13,37)),
        (8,1,(16,32,3,3,5,17)), (10,1,(4,8,401,761)),
        (12,1,(8,16,5,13,13,37,61)), (14,1,(4,8,29,29,337,673))],
    13: [
        (1,1,(2,4)), (1,-1,(2,2,5)),
        (3,1,(2,4,277)), (3,-1,(2,2,5,109)),
        (5,1,(2,4,101,461)), (5,-1,(2,2,25,3701)),
        (2,1,(4,8,5)), (4,1,(8,16,3,3,5,5)), (6,1,(4,8,5,109,277)),
        (8,1,(16,32,3,3,5,5,73,97)), (10,1,(4,8,25,101,461,3701))]}


def table_check(p):
    """独立的整数核算。将乘以 α^r−1 的两个不变因子与所列群型比较。
    这项数值核对不替代题解中逐个判定群型的论证。
    """
    a, b = {5: (-1, 2), 13: (3, 2)}[p]
    for r, sign, parts in TABLES[p]:
        A, B = 1, 0
        for _ in range(r):
            A, B = A*a - B*b, A*b + B*a
        A, B = sign*A, sign*B
        assert A*A+B*B == p**r
        N = p**r + 1 - 2*A
        assert N == prod(parts) == (A-1)**2 + B**2
        d = gcd(A-1, B)
        # 列表中相邻同底的素数幂成对，较小者计入第一个不变因子。
        lower = 1
        for x, y in zip(parts, parts[1:]):
            if gcd(x, y) > 1:
                lower *= min(x, y)
        assert lower == d and (N//d) % d == 0
        kind = '同' if r % 2 == 0 else ('余' if sign == 1 else '非')
        print(f'{p:2} {r:2} {kind}   {N:15}   {parts}')


if __name__ == '__main__':
    for q, k, g, counts in [
            (5,4,2,(1,2,0,0)), (9,4,4,(3,2,0,2)),
            (13,4,2,(1,4,4,2)), (17,4,3,(3,6,4,2)),
            (7,3,3,(2,0,3)), (13,3,2,(2,3,6))]:
        assert jacobi(q,k,g) == counts
        print(f'II.2 习题 {5 if k == 4 else 7}   q={q:2}   {counts}')
    print('II.2 习题 23')
    for p in TABLES:
        table_check(p)
    print('PASS II.2，6 组特征标计数与 26 行群型')

