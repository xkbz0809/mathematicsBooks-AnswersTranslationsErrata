"""Check cyclic mask projection and the two-round recursion for 8.4.7(b)."""
import random
import itertools
import collections

def make_program(m):
    nodes=[]
    def add(op,args,places):
        i=len(nodes)
        nodes.append((op,args,places))
        return i
    def length(i): return len(nodes[i][2])
    def grow(m):
        if m==1:
            v=add('source',[],[random.randint(0,1)]*random.randint(1,3))
        else:
            j=random.randint(1,m-1)
            u,v=grow(j),grow(m-j)
            # output order, each entry is a tuple of one or two child slots
            A=[((u,p),) for p in range(length(u))];B=[((v,p),) for p in range(length(v))]
            a,b=random.randrange(len(A)),random.randrange(len(B))
            v=add('splice',[u,v],A[a:]+A[:a]+B[b:]+B[:b])
        for _ in range(random.randint(0,6)):
            a=random.randrange(length(v)); A=[((v,p),) for p in range(length(v))]
            A=A[a:]+A[:a]
            op=random.choice(['duplicate','delete','AND','OR']) if len(A)>1 else 'duplicate'
            if op=='duplicate': A.insert(0,A[0])
            if op=='delete': A.pop(0)
            if op in ('AND','OR'): A=[A[0]+A[1]]+A[2:]
            v=add(op,[v],A)
        return v
    grow(m)
    return nodes

def compute(A,stats):
    roots=range(len(A))
    def length(r): return len(A[r][2])
    def apply(r,W):
        op,args,rows=A[r]
        if op=='source': return rows[:]
        f=min if op=='AND' else max
        return [f(W[c][i] for c,i in row) for row in rows]
    parent={v:i for i,(_,args,_) in enumerate(A) for v in args}
    sizes={}
    exact={}
    for v in roots:
        sizes[v]=sum(sizes[u] for u in A[v][1]) or 1
        exact[v]=apply(v,exact)
    desc={}
    direct={}
    for h in roots:
        p=h; path=[]
        while True:
            desc[p,h]=path[:]
            if not p in parent: break
            p=parent[p];path.append(p)
        for b in (0,1):
            X=exact.copy()
            X[h]=[b]*length(h)
            direct[h,h,b]=X[h]
            for v in path:
                X[v]=apply(v,X)
                direct[v,h,b]=X[v]
    def projection(a,h,x):
        stats['projections']+=1
        previous=h
        old=x
        for v in desc[a,h]:
            lo,hi=B[v,h,0],B[v,h,1]
            positions=[i for i in range(len(lo)) if lo[i]!=hi[i]]
            a0,a1=B[previous,h,0],B[previous,h,1]
            ids={i:j for j,i in enumerate(i for i in range(len(a0)) if a0[i]!=a1[i])}
            vop=A[v][0]
            f=min if vop=='AND' else max
            new=[]
            for i in positions:
                source=[ids[j] for c,j in A[v][2][i] if c==previous and j in ids]
                assert len(source) in (1,2)
                if len(source)==2: assert source[1]==(source[0]+1)%len(old)
                new.append(f(old[j] for j in source))
            previous,old=v,new
        it=iter(old)
        return [l if l==u else next(it) for l,u in zip(B[a,h,0],B[a,h,1])]
    def weight(a,h): return sizes[a]-sizes[h]
    W={i:exact[i] for i in roots if sizes[i]<=1}
    B={(a,h,b):X for (a,h,b),X in direct.items() if weight(a,h)<=1}
    L=1
    while L<sizes[len(A)-1]:
        D=(3*L+1)//2
        for a in roots:
            if L<sizes[a]<=D:
                h=a
                while sizes[h]>L: h=max(A[h][1],key=sizes.get)
                assert weight(a,h)<=L
                W[a]=projection(a,h,W[h])
                assert W[a]==exact[a]
                stats['tree']+=1
        for a,h in desc:
            if L<weight(a,h)<=D:
                w=h
                for v in desc[a,h]:
                    if 2*(sizes[v]-sizes[h])>=weight(a,h): break
                    w=v
                assert weight(a,v)<=L and weight(w,h)<=L
                F=next(u for u in A[v][1] if u!=w)
                for b in (0,1):
                    Z=apply(v,{w:B[w,h,b],F:W[F]})
                    Y=projection(a,v,Z)
                    assert Y==direct[a,h,b]
                    B[a,h,b]=Y
                    stats['context']+=1
        L=D
    assert W==exact and B==direct
if __name__=='__main__':
    random.seed(847)
    stats=collections.Counter()
    for m in [1,2,3,4,5,6,8,12,16,24]:
        for i in range(20):
            compute(make_program(m),stats)
        print(m,stats,flush=True)
