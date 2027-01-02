"""习题 4.59、4.60(a) 的独立数值复算，仅用 Python 3 标准库。
从 Euclid 坐标中的显式根表出发。换到本书单根坐标后，直接对每对相反根
累加导数并用无分数消元求行列式。最后才与 verify_invariants.py 交叉比较。
运行 python verify_roots_coordinates.py --csv 另存矩阵和行列式明细。
"""
from fractions import Fraction
from itertools import combinations, product
import csv
import sys

DATA = {
    "G2": ((2,6),12,703),
    "F4": ((2,6,8,12),48,431),
    "E7": ((2,6,8,10,12,14,18),126,936),
    "E8": ((2,8,12,14,18,20,24,30),240,893)
}


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def sparse(n, pairs):
    v = [0]*n
    for pos, value in pairs:
        v[pos] = value
    return tuple(v)


def roots_in_space(name):
    """F4、E 系统一把长度放大两倍以便使用整数坐标。"""
    if name == "G2":
        simple = [(1,-1,0),(-2,1,1)]
        roots = set()
        for i in range(3):
            for j in range(3):
                if i!=j:
                    roots.add(sparse(3,[(i,1),(j,-1)]))
            for sign in (-1,1):
                roots.add(tuple(sign*(2 if k==i else -1) for k in range(3)))
        return simple, roots
    n = 4 if name == "F4" else 8
    roots = {sparse(n,[(i,a),(j,b)]) for i,j in combinations(range(n),2)
             for a,b in product((-2,2),repeat=2)}
    for v in product((-1,1),repeat=n):
        if name=="F4" or v.count(-1)%2==0:
            roots.add(v)
    if name=="F4":
        roots.update(sparse(n,[(i,a)]) for i in range(n) for a in (-2,2))
        simple = [(1,-1,-1,-1),(0,0,0,2),(0,0,2,-2),(0,2,-2,0)]
    else:
        # 第五个节点分支，依次删去首节点得到 E7、E6。
        simple = [sparse(8,[(j,2),(j-1,-2)]) for j in range(6,0,-1)]
        simple += [(1,-1,-1,-1,-1,-1,-1,1),(2,2,0,0,0,0,0,0)]
        simple = simple[8-int(name[1]):]
    return simple,roots


def inverse(m):
    n=len(m)
    a = [[Fraction(x) for x in row]+[Fraction(i==j) for j in range(n)]
         for i,row in enumerate(m)]
    for k in range(n):
        j = next(j for j in range(k,n) if a[j][k])
        a[j],a[k] = a[k],a[j]
        a[k] = [x/a[k][k] for x in a[k]]
        for j in range(n):
            if j!=k:
                t=a[j][k]
                a[j] = [x-t*y for x,y in zip(a[j],a[k])]
    return [row[n:] for row in a]


def integral_coordinates(name):
    simple, roots = roots_in_space(name)
    gram=[[dot(a,b) for b in simple] for a in simple]
    dual=inverse(gram)
    result=set()
    for v in roots:
        b=[dot(a,v) for a in simple]
        c=[dot(row,b) for row in dual]
        # E7、E6 取 E8 与剩余单根张成的子空间之交。
        if any(dot(col,c)!=t for col,t in zip(zip(*simple),v)):
            continue
        assert all(x.denominator==1 for x in c)
        w=tuple(map(int,c))
        assert min(w)>=0 or max(w)<=0
        result.add(w)
    assert all(tuple(-x for x in u) in result for u in result)
    return gram,result


def bareiss(m):
    """Bareiss 消元。中间每次除法都检查是否整除。"""
    a=[row[:] for row in m]
    sign=1
    prev=1
    for i in range(len(a)-1):
        k=next((s for s in range(i,len(a)) if a[s][i]),None)
        if k is None:
            return 0
        if k!=i:
            a[k],a[i]=a[i],a[k]
            sign=-sign
        for j in range(i+1,len(a)):
            for k in range(i+1,len(a)):
                x=a[j][k]*a[i][i]-a[j][i]*a[i][k]
                a[j][k],r=divmod(x,prev)
                assert not r
            a[j][i]=0
        prev=a[i][i]
    return sign*a[-1][-1]


def dual_check():
    data={}
    for key in (*DATA, 'E6'):
        gram,roots=integral_coordinates(key)
        if key=='E6':
            assert len(roots)==72 and bareiss(gram)==3*(4**6)
            print("E6，根数 72，Cartan 矩阵行列式为 3")
            continue
        deg,number,rem=DATA[key]
        positive=[u for u in roots if min(u)>=0]
        assert len(roots)==number and sum(d-1 for d in deg)==len(positive)
        assert all(d%2==0 for d in deg)
        matrix=[]
        for d in deg:
            row=[0]*len(gram)
            for v in positive:
                coeff=2*d*sum(v)**(d-1)
                for j,x in enumerate(v):
                    row[j]+=coeff*x
            matrix.append(row)
        det=bareiss(matrix)
        assert det%1009==rem
        data[key]=(roots,deg,matrix,det)
    return data


if __name__=="__main__":
    results=dual_check()
    import verify_invariants as ref
    rows=[]
    for name,(roots,deg,matrix,det) in results.items():
        assert deg == ref.types[name]
        assert roots == set(ref.roots(ref.cartan(name)))
        assert matrix == ref.jacobian(roots,deg)
        assert det == ref.determinant(matrix)
        print(name, "根数",len(roots),"行列式余数",det%1009,"逐项与反射闭包法一致")
        for d,row in zip(deg,matrix):
            # 用单元格内的文字前缀保留 16 位以上整数的全部有效数字。
            rows.append([name,len(roots),d,', '.join(str(x) for x in row),
                         ', '.join(str(x%1009) for x in row),"det = "+str(det),det%1009])
    if "--csv" in sys.argv:
        with open('4.59-60-雅可比矩阵.csv','w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f)
            w.writerow(['类型','根数','行对应的次数','矩阵行（按书中单根次序）','该行模 1009',
                        '行列式（精确整数）','行列式模 1009'])
            w.writerows(rows)
