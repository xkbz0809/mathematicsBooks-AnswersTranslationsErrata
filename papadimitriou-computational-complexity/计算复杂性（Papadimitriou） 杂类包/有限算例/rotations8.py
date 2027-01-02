"""Finite independent check of the cyclic-word reduction for 8.4.7(b).

Vertices numbered 0,...,n-1. Edges are pairs (source,target).
No external packages. The rotation is spherical iff the Euler test holds.
"""
import collections
import itertools
import math
import random
import sys

allpairs=itertools.combinations
def component(rot, start, lo, hi):
    stack=[start]; visited={start}
    for v in stack:
        for w in rot[v]:
            if lo<=w<hi and w not in visited:
                stack.append(w); visited.add(w)
    return visited
def planar(rot):
    n=len(rot)
    left=set(range(n))
    while left:
        K=component(rot,min(left),0,n)
        left.difference_update(K)
        if len(K)==1: continue
        darts={(v,w) for v in K for w in rot[v]}
        m=len(darts)//2
        f=0
        while darts:
            v,w=min(darts)
            while (v,w) in darts:
                darts.remove((v,w))
                v,w=w,rot[w][(rot[w].index(v)+1)%len(rot[w])]
            f+=1
        if len(K)-m+f!=2: return False
    return True
def canon(R):
    if not R: return ()
    j=R.index(min(R))
    return tuple(R[j:]+R[:j])
def face_step(e,rot,i):
    u,v=e
    w=rot[u][(rot[u].index(v)+1)%len(rot[u])]
    if w>=i: return (u,w)
    return (w,u)
def rings(orig,i):
    n=len(orig)
    kept=set(range(i,n))|{g for g in range(i) if g in component(orig,n-1,g,n)}
    rot=[[w for w in orig[v] if w in kept] if v in kept else [] for v in range(n)]
    T=component(orig,n-1,i,n)
    live={(u,v) for u in range(i) for v in rot[u] if v in T}
    result=set()
    while live:
        e=min(live)
        K=component(rot,e[0],0,i)
        todo={a for a in live if a[0] in K}
        word=[e]
        f=face_step(e,rot,i)
        while f!=e:
            if f in live: word.append(f)
            f=face_step(f,rot,i)
        assert set(word)==todo, (rot,i,K,T,word,todo)
        live.difference_update(todo)
        result.add(canon(word))
    return result,T
def transitions(rot,stats):
    n=len(rot)
    for i in range(n-1):
        W,T=rings(rot,i); nextW,U=rings(rot,i+1)
        if i not in T:
            stats['skip']+=1
            assert W==nextW,(rot,i,W,nextW)
            continue
        V=set()
        for R in W:
            keep=[e for e in R if e[1]==i or e[1] in U]
            if keep: V.add(canon(keep))
            stats['dropped']+=len(R)-len(keep)
        assert any(v in U for v in rot[i]), (rot,i,U)
        ins=[u for u in rot[i] if u<i]
        if not ins:
            stats['fresh']+=1
            out=[(i,v) for v in rot[i] if v in U]
            if out: V.add(canon(out))
            assert V==nextW, (rot,i,V,nextW)
            continue
        a,b=ins
        x,y=(a,i),(b,i)
        Rx,Ry=(next(R for R in V if e in R) for e in [x,y])
        V.discard(Rx); V.discard(Ry)
        def cut(R,e):
            j=R.index(e)
            return list(R[j+1:]+R[:j])
        z=rot[i]
        F=[(i,v) for v in z[z.index(a)+1:z.index(b)] if v in U]
        G=[(i,v) for v in z[z.index(b)+1:]+z[:z.index(a)] if v in U]
        if Rx==Ry:
            stats['same']+=1
            temp=cut(Rx,x)
            A=temp[:temp.index(y)]
            B=temp[temp.index(y)+1:]
            assert not ((F+B) and (G+A)), (rot,i,W,V,nextW,x,y,A,B,F,G)
            result=F+B+G+A
        else:
            stats['join']+=1
            if F and G: stats['nonbimodal-join']+=1
            result=F+cut(Ry,y)+G+cut(Rx,x)
        if result: V.add(canon(result))
        assert V==nextW, (rot,i,W,V,nextW,x,y,F,G)
    W,T=rings(rot,n-1)
    assert sum(map(len,W))==len(rot[-1]) in (0,2)

def enumerate_all(n):
    choices=[[()]+list(allpairs(range(j),2)) for j in range(n)]
    for D in itertools.product(*choices):
        neighbors=[[] for _ in D]
        for i,parents in enumerate(D):
            for p in parents:
                neighbors[p].append(i);neighbors[i].append(p)
        loops=[([()] if not v else [(v[0],)+tail for tail in itertools.permutations(v[1:])]) for v in neighbors]
        yield from itertools.product(*loops)
def enumerate_random(n,trials):
    for _ in range(trials):
        neighbors=[[] for _ in range(n)]
        for i in range(2,n):
            if random.random()<.6:
                for p in random.sample(range(i),2):
                    neighbors[p].append(i);neighbors[i].append(p)
        for v in neighbors: random.shuffle(v)
        yield neighbors

def assess(systems):
    stats=collections.Counter()
    for rot in systems:
        stats['total']+=1
        if not planar(rot): continue
        stats['planar']+=1
        transitions(rot,stats)
    print(dict(stats),flush=True)
if __name__=='__main__':
    random.seed(28407)
    for n in range(1,(int(sys.argv[1]) if len(sys.argv)>1 else 7)+1):
        print('exhaustive',n,flush=True)
        assess(enumerate_all(n))
    for n in [8,12,18]:
        print('random',n,flush=True)
        assess(enumerate_random(n,(int(sys.argv[2]) if len(sys.argv)>2 else 20000)))
