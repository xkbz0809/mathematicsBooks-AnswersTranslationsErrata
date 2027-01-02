"""用上三角幺幂群上的多项式复核习题 4.10(d)。只依赖 Python 3 标准库。
先独立计算权空间和重数，再与同目录 verify_verma.py 的配对秩比较。
运行 python verify_verma_dual.py --csv 可另存 127 行明细。
用到的六个变量依次为 n_12, n_13, n_14, n_23, n_24, n_34。
"""
from collections import defaultdict
import csv
from functools import reduce
from itertools import product
from math import gcd
import sys

START, END = (0, 1, 0), (2, 4, 2)
ZERO = (0, 0, 0)
ONE = {(0,)*6: 1}
PAIRS = [(i, j) for i in range(4) for j in range(i+1, 4)]
VAR = {p: r for r, p in enumerate(PAIRS)}
ROOTS = [tuple(int(i <= k < j) for k in range(3)) for i, j in PAIRS]
UNIT = [tuple(int(i == j) for i in range(3)) for j in range(3)]


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def between(a, p, b):
    return all(x <= y <= z for x, y, z in zip(a, p, b))


def label(a):
    return ''.join(map(str, a))


def points(top):
    return sorted(product(*(range(r+1) for r in top)), key=lambda v:(sum(v), v))


def cartan_value(a, k):
    """权 -a 在第 k 个单余根上的值，内部下标为 0,1,2。"""
    return -2*a[k] + (a[k-1] if k else 0) + (a[k+1] if k != 2 else 0)


def orbit():
    """用单反射闭包生成 δ-wδ 的全部简单根坐标。"""
    found, todo = {ZERO}, [ZERO]
    while todo:
        a = todo.pop()
        for k in range(3):
            b = list(a)
            b[k] += 1+cartan_value(a, k)
            b = tuple(b)
            if b not in found:
                found.add(b)
                todo.append(b)
    assert len(found) == 24
    return sorted((a for a in found if between(START, a, END)),
                  key=lambda a: (sum(a), a))


def partitions(top):
    """逐个乘以六个几何级数，在长方体内精确截断。"""
    dim = defaultdict(int, {ZERO: 1})
    ordered = points(top)
    for root in ROOTS:
        for v in ordered:
            r = sub(v, root)
            if min(r) >= 0:
                dim[v] += dim[r]
    return dim


def cleaned(p):
    return {m: c for m, c in p.items() if c}


def operate(p, k, highest, lower=True):
    """D_X p = η(diag B)p + Σ(nX-Bn)_ij ∂_ij p。
    这里 B 是 n X n^(-1) 的下三角部分（含对角线）。对 X=f_k，
    B 只有三个可能的非零元 x, 1, -x，其中 x=n[k,k+1]。
    对 X=e_k，B=0。幂指数、系数始终为整数。
    """
    x = VAR[k, k+1]
    r = defaultdict(int)
    for exp, coeff in p.items():
        def emit(scale, cut, *extra):
            f = list(exp)
            if cut is not None:
                scale *= f[cut]
                f[cut] -= 1
            if not scale:
                return
            for j in extra:
                f[j] += 1
            r[tuple(f)] += coeff*scale

        if not lower:
            emit(1, x)
            for i in range(k):
                emit(1, VAR[i,k+1], VAR[i,k])
        else:
            emit(cartan_value(highest, k), None, x)
            for i in range(k):
                emit(1, VAR[i,k], VAR[i,k+1])
            for j in range(k+1, 4):
                emit(-1, VAR[k,j], x, VAR[k,j])
            for j in range(k+2, 4):
                emit(1, VAR[k+1,j], x, VAR[k+1,j])
                emit(-1, VAR[k+1,j], VAR[k,j])
    return cleaned(r)


def combine(p, a, q, b):
    """返回 a p + b q。"""
    return cleaned({m: a*p.get(m,0)+b*q.get(m,0) for m in p.keys() | q.keys()})


def span(polys):
    """以词典序首项为主元，按整数交叉消元求有理线性张成的基。"""
    basis = {}
    for p in polys:
        while p:
            m = max(p)
            if m not in basis:
                g = reduce(gcd, map(abs,p.values()))
                basis[m] = {e: c//g for e, c in p.items()}
                break
            q = basis[m]
            p = combine(p, q[m], q, -p[m])
    return list(basis.values())


def weight(exp):
    return tuple(sum(r[i]*j for r, j in zip(ROOTS, exp)) for i in range(3))


def check_actions(p, high, a):
    """在保留下来的各基向量上检验 [e_i,f_j]=δ_ij H_i。"""
    for i, j in product(range(3), repeat=2):
        ef = operate(operate(p,j,high),i,high,False)
        fe = operate(operate(p,i,high,False),j,high)
        rhs = cartan_value(a,i) if i == j else 0
        assert combine(ef,1,fe,-1) == cleaned({v:rhs*c for v,c in p.items()})


def weight_spaces(high):
    """常数 1 是最高权为 -high 的向量，降算子的像生成简单模。"""
    bases = {ZERO:[ONE]}
    for delta in points(sub(END,high)):
        if delta != ZERO:
            bases[delta] = span(operate(p,i,high) for i in range(3)
                                for p in bases.get(sub(delta,UNIT[i]), []))
        a = tuple(x+y for x,y in zip(high, delta))
        for p in bases[delta]:
            assert all(weight(exp)==delta for exp in p)
            check_actions(p, high, a)
        yield a, len(bases[delta])


def main():
    candidates = orbit()
    table = {(b,a): d for b in candidates for a,d in weight_spaces(b)}
    partition = partitions(sub(END,START))
    assert len(table) == 127
    multiplicities = {}
    print("a       分拆数   旧成分贡献   重数    在目标权的维数")
    for a in candidates:
        dim = partition[sub(a, START)]
        old = sum(m*table.get((b,a),0) for b,m in multiplicities.items())
        multiplicities[a] = dim - old
        print(label(a),f"{dim:10d}{old:11d}{dim-old:8d}{table[a,END]:13d}")
    assert multiplicities[END] == 2 and min(multiplicities.values()) >= 0

    # 到此为止未使用配对矩阵或 PBW 基的实现。以下才交叉核验。
    import verify_verma as pbw
    rows = []
    for (b,a), value in table.items():
        delta = sub(a,b)
        count = partition[delta]
        deg = len(pbw.basis(delta))
        rank = pbw.simple_weight_dim(b,a)
        assert (count,value) == (deg,rank), (b,a,count,deg,value,rank)
        rows.append([str(b),str(a),str(delta),count,deg,value,rank,'一致'])
    print('逐个核对通过，共',len(rows),'个权空间。目标成分重数为',multiplicities[END])
    if '--csv' in sys.argv:
        with open('4.10d-权空间验算.csv','w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f)
            w.writerow(['b（最高权为 −b）','a（待查权为 −a）','a−b','几何级数分拆数',
                        'PBW 基元数','多项式模型维数','配对矩阵秩','比较'])
            w.writerows(rows)


if __name__ == '__main__':
    main()
