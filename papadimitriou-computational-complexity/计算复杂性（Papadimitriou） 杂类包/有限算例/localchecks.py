"""树的三点划分、投票差、并发读互斥写及对称计算的有限核对。
只用 Python 3 标准库。计时和空间结论请参看解答中的一般证明。
"""
from itertools import product,combinations

def partition(U):
    # 每个三点连通块有一个中心，穷举按块分割的可能性
    n=len(U)
    triples=[frozenset([v,i,j]) for v in range(n)for i,j in combinations(U[v],2)]
    def valid(rest):
        if not rest:return True
        key=min(rest)
        return any(valid(rest-e) for e in triples if key in e and e<=rest)
    exists=valid(set(range(n))) if n%3==0 else False
    # 独立地按子树阶数模 3 选择边
    for root in range(n):
        order=[root];parent={root:-1}
        for v in order:
            for j in U[v]:
                if j!=parent[v]:
                    assert j not in parent
                    parent[j]=v
                    order.append(j)
        size=[1]*n;block=[1]*n;ok=True
        for v in reversed(order):
            if v!=root:size[parent[v]]+=size[v]
            if v!=root and size[v]%3:block[parent[v]]+=block[v]
            elif block[v]!=3:ok=False
        assert exists==ok,(U,root,exists)
    return exists
def trees():
    # 依次加叶，穷举含重复标号等价情形的全部递增树
    count=success=0
    for n in range(1,10):
        for labels in product(*(range(j)for j in range(1,n))):
            U=[set()for _ in range(n)]
            for j,v in enumerate(labels,1):
                U[j].add(v);U[v].add(j)
            count+=1
            success+=partition(U)
    print('9.5.30(a) 逐个根检验',count,'棵递增树，可分作三点路径的有',success,'棵。')
def vote():
    # +1、-1 是完整赋值的两种票，0 表示弃权
    count=0
    for n in range(1,8):
        for group in product((-1,1),repeat=n):
            for altered in product((-1,0,1),repeat=n):
                missing=sum(v==0 for v in altered)
                repairs=2*sum(v==-w for v,w in zip(group,altered))
                base=min(group.count(-1),group.count(1))
                for sign in (-1,1):
                    if sign*sum(altered)>=0:
                        assert group.count(-sign)<=base+missing+repairs
                        count+=1
    print('13.4.9(a) 全长指示表的多数票差，含缺票、反票及两种平局规则，核对',count,'例。')
def parallel_or():
    # 不复用组内的处理器，检查每个时刻只写专属单元
    prog=[];next_id=[0,0,0]
    def reserve(typ):
        i=next_id[typ];next_id[typ]+=1
        return (typ,i)
    def build(t,want_mem):
        if t==1:
            reg=reserve(0)
            private=reserve(1)
            target=reserve(2) if want_mem else None
        else:
            private=build(t-1,False)
            reg=build(t-1,True)
            target=build(t-1,True) if want_mem else None
        prog.append((t,private,reg,target))
        return target if want_mem else private
    result=build(4,True)
    assert next_id[0]==21
    def run(value):
        mem={(0,j):(value>>j)&1 for j in range(21)}
        for k in range(1,5):
            tasks=[item for item in prog if item[0]==k]
            writes={}
            for t,private,reg,cell in tasks:
                bit=mem.get(reg,0)|mem.get(private,0)
                assert private not in writes
                writes[private]=bit
                if cell and bit:
                    assert cell not in writes
                    writes[cell]=1
            mem.update(writes)
        return mem.get(result,0)
    assert not run(0) and all(run(1<<j) for j in range(21))
    assert run(2**21-1)
    print('15.5.9(b) 四个规范步的互斥写构造，输出单元在全零处受 21 位影响。')
def closure(adj,source):
    now=[source];found=set(now)
    for x in now:
        for y in adj.get(x,()):
            if y not in found:
                now.append(y);found.add(y)
    return found
def symmetric(n):
    # 16.4.10. 首行的编号头坐标从 1 开始。矩阵行末有一个分隔符。
    graph={}
    def pair(x,y):
        graph.setdefault(x,set()).add(y);graph.setdefault(y,set()).add(x)
    marks=range(1,n+1)
    # side=1 时行、列计数器交换身份。阶段 0 选号，1 行首，2 扫行，3 扫列
    def st(s,t,a,b,i=1,j=1):return (s,t,a,b,i,j)
    for side in range(2):
        for a in marks:
            pair(a,st(side,0,a,1))
            for b in marks:
                if b<n:pair(st(side,0,a,b),st(side,0,a,b+1))
                x,y=(a,b)if not side else (b,a)
                pair(st(side,0,a,b),st(side,1,x,y))
                for i in marks:
                    pair(st(side,1,x,y,i),st(side,2,x,y,i))
                    for j in marks:
                        pair(st(side,2,x,y,i,j),st(side,2,x,y,i,j+1))
                    if x>1 and i<n:pair(st(side,2,x,y,i,n+1),st(side,1,x-1,y,i+1))
                    if x==1:
                        pair(st(side,1,1,y,i),st(side,3,1,y,i))
                        if y>1:
                            for j in range(1,n):pair(st(side,3,1,y,i,j),st(side,3,1,y-1,i,j+1))
    # 在未衔接两类核查端时，检验每个核查端反走后只连到正确的一个点
    for i,j in product(marks,repeat=2):
        for side,want in enumerate([i,j]):
            key=st(side,3,1,1,i,j)
            assert closure(graph,key)&set(marks)=={want}
    edges=list(combinations(marks,2));checked=0
    for word in range(1<<len(edges)):
        g={j:set() for j in marks};inserted=[]
        for k,(a,b) in enumerate(edges):
            if word>>k&1:
                g[a].add(b);g[b].add(a)
                for i,j in [(a,b),(b,a)]:
                    u,v=st(0,3,1,1,i,j),st(1,3,1,1,i,j)
                    pair(u,v);inserted.append((u,v))
        for vertex in marks:
            assert closure(graph,vertex)&set(marks)==closure(g,vertex)
        for u,v in inserted:
            graph[u].remove(v);graph[v].remove(u)
        checked+=1
    return checked
def counts():
    # 未附带出现次数时，同一中间答案对应不同满足数
    F=[(1,-1,2),(3,-3,4),(5,-5,6)]
    G=[(j,j,j)for j in range(1,5)]
    def solve(A):
        n=max(abs(x)for c in A for x in c)
        val=sum(all(any(b[abs(x)-1]==(x>0)for x in c) for c in A)for b in product([0,1],repeat=n))
        return val,val*4**sum(map(len,A))
    assert solve(F)==(64,2**24) and solve(G)==(1,2**24)
    print('E447 两个公式的满足数为 64 和 1，中间值都为',2**24)
if __name__=='__main__':
    trees()
    vote()
    parallel_or()
    print('16.4.10 检验局部可逆规则及两两可达性，共',sum(symmetric(n)for n in range(1,6)),'张简单无向图。')
    counts()
