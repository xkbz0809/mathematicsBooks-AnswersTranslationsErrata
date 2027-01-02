"""8.4.7(b) 的两个特例。验证小图重排及定向分界的局部更新。
这只是有限输入的对照程序，测试器会显式保留图。空间界见解答册的证明。
"""
from itertools import combinations,product
from random import Random

def noncrossing(graph,order):
    rank={v:i for i,v in enumerate(order)}
    edges=[sorted((rank[a],rank[b])) for a,b in graph]
    return not any(i<k<j<l for i,j in edges for k,l in edges)

def edge_sets(n):
    # 逐个枚举凸 n 边形上互不交叉的边集
    all_edges=list(combinations(range(n),2))
    candidates=[]
    def visit(pos):
        if pos==len(all_edges):
            yield tuple(candidates)
            return
        yield from visit(pos+1)
        i,j=all_edges[pos]
        if not any(a<i<b<j for a,b in candidates):
            candidates.append((i,j))
            yield from visit(pos+1)
            candidates.pop()
    yield from visit(0)

def components(n,edges,deleted):
    active=set(range(n))-set(deleted)
    groups=[]
    while active:
        ready=[active.pop()]
        for v in ready:
            for a,b in edges:
                if v==a and b in active:
                    active.remove(b);ready.append(b)
                if v==b and a in active:
                    active.remove(a);ready.append(a)
        groups.append(set(ready))
    return groups

def repack(n,edges):
    # 以普通连通性作独立测试，不调用通用平面嵌入算法
    nodes=range(n)
    after={z:components(n,edges,[z]) for z in nodes}
    blocks={}
    for e in sorted(edges):
        b=set(nodes)
        for z in nodes:
            containing=next(c for c in after[z] if c.intersection(e))
            b.intersection_update(containing|{z})
        block=frozenset(b)
        blocks.setdefault(block,e)
    assert sum(len(b)-1 for b in blocks)==n-1
    incidence={v:sorted((b for b in blocks if v in b),key=blocks.get) for v in nodes}
    for b in blocks:
        if len(b)==2:
            incidence[b]=sorted(b);continue
        cycle={v:[]for v in b}
        for i,j in edges:
            if i in b and j in b and any(b-{i,j}<=c for c in components(n,edges,[i,j])):
                cycle[i].append(j);cycle[j].append(i)
        assert all(len(c)==2 for c in cycle.values())
        seq=[min(b)]
        seq.append(min(cycle[seq[0]]))
        while len(seq)<len(b):
            nxt=next(x for x in cycle[seq[-1]] if x!=seq[-2])
            assert nxt not in seq
            seq.append(nxt)
        assert seq[0] in cycle[seq[-1]]
        incidence[b]=seq
    order=[0]
    start=(0,incidence[0][0])
    a,b=start
    for step in range(2*sum(len(z)for z in blocks)):
        if isinstance(b,int) and b not in order:order.append(b)
        row=incidence[b]
        a,b=b,row[(row.index(a)+1)%len(row)]
    assert (a,b)==start and sorted(order)==list(nodes)
    assert noncrossing(edges,order),(n,edges,order)

def check_blocks():
    rng=Random(80408);counts=[]
    for n in range(2,8):
        c=0
        for edges in edge_sets(n):
            if len(edges)<n-1 or len(components(n,edges,[]))!=1:continue
            p=rng.sample(range(n),n)
            shuffled=[tuple(sorted([p[i],p[j]])) for i,j in edges]
            repack(n,shuffled);c+=1
        counts.append(c)
    print('8.4.7(b) 在凸多边形上的连通不交叉边集，点数从 2 到 7，重编号后还原',counts)
    assert counts==[1,4,23,156,1162,9192]
    return counts

def transitions(t):
    return [(i,t[i]) for i in range(len(t)-1) if t[i]!=t[i+1]]

def step_marks(data,x,op):
    # 间隙 i 位于第 i、i+1 个字符之间，记住它左侧为零还是一
    ret=[]
    for i,left in transitions(data):
        if op=='copy':target=i+(i>=x)
        elif op=='erase':target=i-(i>=x)
        else:
            if i!=x:target=i-(i>x)
            else:
                new=1 if op=='or' else 0
                target=x if new==left else x-1
        if ret and ret[-1][0]==target:
            assert left!=ret[-1][1]
            ret.pop()
        else:ret.append((target,left))
    return ret

def check_marks():
    count=0
    for m in range(1,13):
        for raw in product([0,1],repeat=m):
            t=(0,)+raw+(0,)
            for x in range(1,m+1):
                ops={'erase':t[:x]+t[x+1:]}
                ops['copy']=t[:x]+(t[x],)+t[x:]
                if x<m:
                    ops['or']=t[:x]+(t[x]|t[x+1],)+t[x+2:]
                    ops['and']=t[:x]+(t[x]&t[x+1],)+t[x+2:]
                for op,expected in ops.items():
                    result=step_marks(t,x,op)
                    assert transitions(expected)==result,(t,x,op,expected,result)
                    count+=1
    print('8.4.7(b) 枚举长度至 12 的位串，用直接运算核对分界的复制、删除、与、或，共',count,'例。')

if __name__=='__main__':
    check_blocks();check_marks()
