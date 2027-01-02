"""核算第 4 章习题 59、60 的例外型 Jacobi 行列式。仅需 Python 3。
按 (4.5.7) 至 (4.5.9) 由 Cartan 矩阵生成根，列坐标为单根基坐标。
计算点为使所有单根取值 1 的点。先按整数展开行列式，再显示其模 1009 的余数。
"""
from collections import Counter
from itertools import permutations
from math import prod

def cartan(name):
    if name == "G2":
        return [[2, -3], [-1, 2]]
    if name == "F4":
        return [[2, -1, 0, 0], [-1, 2, -2, 0], [0, -1, 2, -1], [0, 0, -1, 2]]
    if name in ("E6", "E7", "E8"):
        n = int(name[1])
        edges = [(j, j + 1) for j in range(n - 2)] + [(n - 4, n - 1)]
        a = [[2 * int(i == j) for j in range(n)] for i in range(n)]
        for i, j in edges:
            a[i][j] = a[j][i] = -1
        return a
    raise ValueError(name)

def roots(a):
    n = len(a)
    pending = [tuple(int(i == j) for i in range(n)) for j in range(n)]
    seen = set(pending)
    while pending:
        b = pending.pop()
        for j, row in enumerate(a):
            v = list(b)
            v[j] -= sum(x * y for x, y in zip(row, b))
            c = tuple(v)
            if c not in seen:
                pending.append(c)
                seen.add(c)
    assert all(tuple(-e for e in b) in seen and (min(b) >= 0 or max(b) <= 0) for b in seen)
    return sorted(seen)

def determinant(m):
    n = len(m)
    v = 0
    for perm in permutations(range(n)):
        inv = sum(perm[i] > perm[j] for j in range(n) for i in range(j))
        v += (-1)**inv * prod(row[j] for row, j in zip(m, perm))
    return v

def jacobian(delta, degrees):
    return [[d * sum(b[j] * sum(b)**(d - 1) for b in delta)
             for j in range(len(degrees))] for d in degrees]

types = {
    "G2": (2, 6),
    "F4": (2, 6, 8, 12),
    "E7": (2, 6, 8, 10, 12, 14, 18),
    "E8": (2, 8, 12, 14, 18, 20, 24, 30),
}
if __name__ == "__main__":
    for name, degrees in types.items():
        a = cartan(name)
        delta = roots(a)
        assert sum(d - 1 for d in degrees) == len(delta) // 2
        m = jacobian(delta, degrees)
        det = determinant(m)
        print(name, "roots:", len(delta), "Jacobian mod 1009:", det % 1009)
        for row in m:
            print("  ", [x % 1009 for x in row])
        assert det % 1009 != 0
        # 习题 68(g) 的独立数值核对，不作为前两题的证明前提。
        height = Counter(sum(b) for b in delta if min(b) >= 0)
        assert all(height[j] == sum(d > j for d in degrees) for j in range(1, max(degrees)+1))
