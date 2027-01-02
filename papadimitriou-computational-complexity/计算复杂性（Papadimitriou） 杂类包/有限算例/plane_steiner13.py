"""13.4.9(a)　费用一图的筛选、森林得分和误差。只检验有限规模。"""
from itertools import combinations, product
from random import Random
import networkx as nx
from tour13 import getfaces

def subs(s):
    for i in range(len(s)+1):
        yield from map(frozenset,combinations(sorted(s),i))

def comps(vs, g):
    seen=set()
    for v in sorted(vs):
        if v in seen:
            continue
        c={v}
        stack=[v]
        while stack:
            cand=(g[stack.pop()]&vs)-c
            c.update(cand)
            stack.extend(cand)
        seen.update(c)
        yield c

def kernel(g, M):
    # 先缩必经分量，只把不同的邻点算一次。
    T=set()
    rep={v:v for v in g}
    for c in comps(M,g):
        T.add(min(c))
        for v in c:
            rep[v]=min(c)
    A=g.keys()-M
    J={v:set() for v in T|A}
    for v in A:
        for w in g[v]:
            u=rep[w]
            J[v].add(u)
            J[u].add(v)
    # 删只连一两个必经分量的部分，再作一次低度删除。
    keep=set(T)
    for c in comps(A,J):
        if len(T&set().union(*(J[v] for v in c)))>=3:
            keep|=c
    keep=T|{v for v in (keep-T) if len(J[v]&keep)>=3}
    W={v:J[v]&keep for v in keep}
    U=T|{v for v in keep if len(W[v])>=4}
    X=set(U)
    for c in comps(keep-U,W):
        ports=[u for v in c for u in W[v]&U]
        if (all(len(W[v])==3 for v in c)
                and sum(len(W[v]&c) for v in c)==2*(len(c)-1)
                and len(set(ports))==len(ports)):
            assert len(ports)==len(c)+2
            X|=c
    return T,{v:W[v]&X for v in X},len(U)

def check_graph(H):
    V=frozenset(H)
    G={u:set(H[u]) for u in H}
    planar=nx.check_planarity(H)[0]
    costs={}
    for A in subs(V):
        # 原图的最优树由完整费用矩阵上的 Kruskal 求出。
        K=nx.Graph()
        K.add_nodes_from(A)
        K.add_weighted_edges_from((a,b,1 if b in G[a] else 2) for a,b in combinations(sorted(A),2))
        costs[A]=sum(t['weight'] for a,b,t in nx.minimum_spanning_edges(K,data=True))
    cnt=0
    for M in subs(V):
        if not M:
            continue
        T,J,u=kernel(G,M)
        if planar:
            assert len(J)<=3*u
        opt=min(costs[M|P] for P in subs(V-M))
        best=2*len(M)
        for P in subs(J.keys()-T):
            k=sum(1 for c in comps(T|P,J))
            value=len(M)+len(P)+k-2
            assert costs[M|P]==value
            best=min(best,value)
        assert opt==best,(H.edges,M,opt,best)
        cnt+=1
    return cnt

def signs(rot, edges):
    # 与按对偶树取子树的方法交叉核对，在这里逐叶修正。
    F,look=getfaces(rot)
    assert len(F)+len(rot)==len(edges)+2
    root=0
    parent={}
    order=[root]
    arcs={(u,v):int(u<v) for u in range(len(rot)) for v in rot[u]}
    def parity(i):
        f=F[i]
        return sum(arcs[x,y]+(rot[y].index(f[(j+1)%len(f)][1])<=rot[y].index(x))
                   for j,(x,y) in enumerate(f))%2
    for i in order:
        for a,b in F[i]:
            j=look[b,a]
            if j!=root and j not in parent:
                parent[j]=(a,b)
                order.append(j)
    for i in reversed(order[1:]):
        if not parity(i):
            a,b=parent[i]
            arcs[a,b]^=1
            arcs[b,a]^=1
    assert all(parity(i) for i in order)
    return arcs

def fail(v, row, out, r, X, theta):
    # 对固定的点势和方向，按两个扫描状态精确求最少失败数。
    # 边的到达势只用于它的边检查和终点的入边检查，故可以就地消去。
    best=[0,1]
    for u in row:
        if (v,u) in out:
            # 正确的离开只能是 0→1。任意错误转移均只罚一次。
            best=[min(best)+1,min(best[0],best[1]+1)]
        elif (u,v) in out and {u,v}<=X:
            want=r[v]^r[u]^theta[u,v]
            best=[min(best[s]+int(s!=want),best[1-s]+1) for s in (0,1)]
        else:
            pen=int((u,v) in out)
            best=[min(best[s],best[1-s]+1)+pen for s in (0,1)]
    return min(best)

def cert(H, exhaustive, rng):
    V=set(H)
    ok,emb=nx.check_planarity(H)
    assert ok
    rot=[list(emb.neighbors_cw_order(i)) for i in range(len(V))]
    edges=sorted(H.edges())
    theta=signs(rot,edges)
    f={X:len(X)-nx.number_connected_components(H.subgraph(X)) for X in subs(V)}
    cnt=0
    hit=set()
    def check(X,ways,r):
        out={(u,v) if w==1 else (v,u) for (u,v),w in zip(edges,ways) if w}
        h=sum(fail(v,row,out,r,X,theta) for v,row in enumerate(rot))
        assert len(out)-3*h<=f[X]
        if len(out)==f[X] and h==0:
            hit.add(X)
    if exhaustive:
        for X in f:
            for ways in product(range(3),repeat=len(edges)):
                for r in product(range(2),repeat=len(V)):
                    check(X,ways,r)
                    cnt+=1
        assert set(f)==hit
    else:
        for _ in range(2000):
            X=frozenset(v for v in V if rng.randrange(4)!=0)
            check(X,[rng.randrange(3) for e in edges],[rng.randrange(2) for v in V])
            cnt+=1
    return cnt

if __name__=='__main__':
    total=0
    for n in range(1,6):
        for E in subs(set(combinations(range(n),2))):
            H=nx.Graph()
            H.add_nodes_from(range(n))
            H.add_edges_from(E)
            total+=check_graph(H)
    atlas=nx.graph_atlas_g()
    extended=sum(check_graph(H) for H in atlas if len(H)==6)
    print('筛选与最小树费，至五点全部标号图及六点各同构类',total,extended)
    rng=Random(1389)
    tests=sum(cert(H,True,rng) for H in atlas if 2<=len(H)<=4 and nx.is_connected(H))
    stress=sum(cert(H,False,rng) for H in [nx.star_graph(8),nx.wheel_graph(8),
               nx.circular_ladder_graph(4),nx.complete_bipartite_graph(2,7)])
    print('逐一核验局部得分与最优分可达性',tests,'另验星、轮、棱柱和二分图',stress)
