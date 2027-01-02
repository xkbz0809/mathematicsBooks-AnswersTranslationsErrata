"""核验第 4 章第 10 题 (d)。只用 Python 3 标准库。"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations

A = ((2,-1,0), (-1,2,-1), (0,-1,2))
zero = (0,0,0)
# 以 0、1、2 编码 f_1、f_2、f_3。下面的字典给出根向量的字展开。
def multiply(p, q):
    z = {}
    for u,a in p.items():
        for v,b in q.items():
            z[u+v] = z.get(u+v,0) + a*b
    return {w:a for w,a in z.items() if a}

def bracket(p,q):
    z = multiply(p,q)
    for w,a in multiply(q,p).items():
        z[w]=z.get(w,0)-a
    return {w:a for w,a in z.items() if a}

f,g,h = ({(i,):1} for i in range(3))
roots = (f,g,h,bracket(g,f),bracket(h,g),bracket(h,bracket(g,f)))

def subtract(u,v):
    return tuple(x-y for x,y in zip(u,v))

def leq(u,v):
    return all(x<=y for x,y in zip(u,v))

@lru_cache(None)
def basis(degree):
    # 有序单项式 f_1^i f_2^j f_3^k f_21^u f_32^v f_321^w
    a,b,c=degree
    out=[]
    for w in range(min(a,b,c)+1):
        for u in range(min(a-w,b-w)+1):
            for v in range(min(c-w,b-w-u)+1):
                exps = (a-w-u,b-w-u-v,c-w-v,u,v,w)
                p={():1}
                for X,n in zip(roots,exps):
                    for _ in range(n):
                        p=multiply(p,X)
                out.append(p)
    return out

@lru_cache(None)
def pair(lam,u,v):
    # 返回 e_{i_r}...e_{i_1} f_{j_1}... f_{j_r} 在最高权线上的系数。
    if not u:
        return int(not v)
    i=u[0]
    return sum((lam[i]-sum(A[i][k] for k in v[b+1:]))
               *pair(lam,u[1:],v[:b]+v[b+1:])
               for b,j in enumerate(v) if j==i)

def rank(M):
    D=[[Q(x) for x in row] for row in M]
    r=0
    for col in range(len(D)):
        pivot=next((i for i in range(r,len(D)) if D[i][col]),None)
        if pivot is None:
            continue
        D[r],D[pivot]=D[pivot],D[r]
        for j in range(r+1,len(D)):
            t=D[j][col]/D[r][col]
            if t:
                D[j]=[x-t*y for x,y in zip(D[j],D[r])]
        r+=1
    return r

@lru_cache(None)
def simple_weight_dim(a,b):
    # a,b 为 rho-w rho 的简单根坐标。最高权 -a 在简单余根上的值如下。
    lam=tuple(-sum(r*s for r,s in zip(a,row)) for row in A)
    words=basis(subtract(b,a))
    M=[[sum(x*y*pair(lam,u,v) for u,x in p.items() for v,y in q.items())
        for q in words] for p in words]
    assert M==list(map(list,zip(*M)))
    return rank(M)

def orbit():
    # rho 的四个分量同时加常数后为 3,2,1,0。
    for v in permutations((3,2,1,0)):
        yield tuple(sum((3,2,1,0)[:i])-sum(v[:i]) for i in (1,2,3))

def verify(start=(0,1,0), stop=(2,4,2)):
    pts=sorted((d for d in orbit() if leq(start,d) and leq(d,stop)),key=lambda d:(sum(d),d))
    mult={}
    print("a      P(a-start)   旧成分贡献   单模重数   该单模在目标权的维数")
    for a in pts:
        dim=len(basis(subtract(a,start)))
        old=sum(m*simple_weight_dim(b,a) for b,m in mult.items() if m and leq(b,a))
        mult[a]=dim-old
        print("".join(map(str,a)),f"{dim:9d} {old:11d} {mult[a]:12d} {simple_weight_dim(a,stop):12d}")
        assert mult[a]>=0
    return mult

if __name__=="__main__":
    m=verify()
    assert m[2,4,2]==2
