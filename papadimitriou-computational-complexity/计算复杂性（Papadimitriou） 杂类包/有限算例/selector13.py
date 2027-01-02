"""Checks the selector and cycle-repair parts independently."""
from itertools import product

def check_selector():
    paths={1:[0,-1,2,-3,3,-2,1],2:[0,-1,1,-2,3,-3,2],3:[0,-2,1,-1,2,-3,3]}
    e={(0,-1),(0,-2),(1,-1),(1,-2),(2,-1),(2,-3),(3,-2),(3,-3)}
    E=e.copy()
    P={k:v[:] for k,v in paths.items()}
    t=0
    for p in range(3,101):
        assert len(E)==8*(p-2)
        V={x for a in E for x in a}
        assert len(V)==7+6*(p-3)
        assert len(P)==p
        counts={v:0 for v in V}
        for i,j in E:
            counts[i]+=1
            counts[j]+=1
        assert max(counts.values())==3
        assert all(counts[v]==2 for v in P.keys()|{0})
        for k,path in P.items():
            assert len(path)==len(V) and set(path)==V and path[0]==0 and path[-1]==k
            assert all((max(i,j),min(i,j)) in E for i,j in zip(path,path[1:]))
            t+=1
        off=(p-3)*4
        cur=off+1
        right=-(off+2)
        left=-(off+1)
        assert P[cur][-2]==right
        E.remove((cur,right));E.remove((cur,left))
        off+=4
        def shift(x):return x+off if x>=0 else x-off
        E|={(shift(i),shift(j)) for i,j in e}
        E|={(shift(0),right),(shift(3),left)}
        Q={}
        for k,path in P.items():
            i=path.index(cur)
            for j in ((1,2) if k==cur else (3,)):
                sub=[shift(v) for v in paths[j]]
                if path[i-1]==left:sub=sub[::-1]
                Q[shift(j) if k==cur else k]=path[:i]+sub+path[i+1:]
        P=Q
    return t

def get_cycles(n,E):
    nxt=dict(E)
    cycles=[]
    for i in range(n):
        P=[i]
        while P[-1] in nxt:
            j=nxt[P[-1]]
            if j in P:
                assert j==i
                if i==min(P):cycles.append(P)
                break
            P.append(j)
    return cycles

def check_repair(n):
    arcs=[(a,b) for a in range(n) for b in range(n) if a!=b]
    count=0
    for mask in range(1<<len(arcs)):
        E={e for i,e in enumerate(arcs) if mask>>i&1}
        choices={(k,v):sorted(e for e in E if e[k]==v) for k in (0,1) for v in range(n)}
        extra=sum(max(len(a)-1,0) for a in choices.values())
        ok={e: [(choices[k,e[k]][0]==e) for k in (0,1)] for e in E}
        F={e for e in E if all(ok[e])}
        for _ in range(2):
            C=get_cycles(n,F)
            G=F.copy()
            double={}
            slack=0
            for cycle in C:
                candidates=[(a,k) for v in cycle for k in (0,1) for a in choices[k,v][1:]]
                if not candidates:
                    a=next(e for e in F if e[0]==cycle[0])
                    G.remove(a)
                    slack+=1
                    continue
                a,k=candidates[_%len(candidates)]
                victim=next(e for e in F if e[k]==a[k])
                G.remove(victim)
                if ok[a][1-k]:G.add(a)
                else:
                    if a in double:G.add(a)
                    else:double[a]=1
            assert len(G)>=len(E)-extra-slack
            assert G<=E and len(dict(G))==len(G)==len({v for u,v in G})
            assert not get_cycles(n,G)
            count+=1
    return count

print("selector paths",check_selector())
print("directed repairs",check_repair(4))
