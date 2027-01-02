"""第 16 章 16.4.3(c)(d) 的电路变换、最早层与否例递归检查。"""
import itertools
import random
from collections import Counter, defaultdict
rng = random.Random(406)

def add(G,op,*P):
    assert len(P)==len(set(P))
    key=len(G)
    G.append((op,P))
    return key

def serialize(n,G,o):
    H=[(i,()) for i in range(n)]
    uses=Counter(u for _,P in G for u in P)
    uses[o]+=1
    copies=defaultdict(list)
    t=0
    for i,(op,P) in enumerate(G):
        if i:
            z=add(H,'&',t,add(H,'~',t))
            if op in ['F','T']:
                t= z if op=='F' else add(H,'~',z)
            elif op in ['~','&','|']:
                p=add(H,'|',z,copies[P[0]].pop(0))
                t=add(H,'~',p) if op=='~' else add(H,op,p,copies[P[1]].pop(0))
            else:
                t=add(H,'|',z,i)
        for _ in range(uses[i]):
            copies[i].append(t)
            t=add(H,'~',add(H,'~',t))
    z=add(H,'&',t,add(H,'~',t))
    add(H,'|',z,copies[o].pop(0))
    assert all(not c for c in copies.values())
    fan=Counter(u for _,P in H for u in P)
    assert all(1<=fan[i]<=2 for i in range(len(H)-1))
    assert all(i-1 in H[i][1] for i in range(n+1,len(H)))
    return H

def val(op,P,x,V):
    if isinstance(op,int): return x[op]
    if op in ['F','T']: return op=='T'
    if op=='~': return not V[P[0]]
    if op=='|': return V[P[0]] or V[P[1]]
    if op=='&': return V[P[0]] and V[P[1]]
    raise ValueError(op)

def direct(G,x):
    V={}
    for i,(op,P) in enumerate(G): V[i]=val(op,P,x,V)
    return V

def check_frontiers(G):
    D={}
    for i,(_,P) in enumerate(G): D[i]=max((D[j] for j in P),default=-1)+1
    uses=Counter(u for _,P in G for u in P)
    V={}
    for j in range(1,max(D.values())+1):
        S={i for i,(_,P) in enumerate(G) if P and all(not G[p][1] or p in V for p in P)
           and (j==1 or any(p in V and V[p][0]==j-1 for p in P))}
        assert S=={i for i in D if D[i]==j}
        for i in S:
            for p in G[i][1]:
                if p in V: V[p][1]-=1
        for i in S: V[i]=[j,uses[i]]
        V={i:rec for i,rec in V.items() if rec[1]}
        assert set(V)=={p for i,(_,P) in enumerate(G) for p in P if 0<D[p]<=j<D[i]}
    assert not V
    return D

def check_window(H,D):
    b=max([1]+[D[i]-D[p] for i,(_,P) in enumerate(H) for p in P if D[p]])
    order=list(range(len(H)))
    rng.shuffle(order)
    P=[tuple(rng.sample(t,len(t))) for _,t in H]
    prev=None
    bits=[]
    for j in range(1,max(D.values())+1):
        W=[]
        u=prev
        for k in range(min(b,j-1)):
            W.append(u)
            if k+1<min(b,j-1): u=P[u][bits[k]]
        C=[i for i in order if P[i] and (prev==None or prev in P[i])
           and all(not P[p] or p in W for p in P[i])]
        assert len(C)==1 and D[C[0]]==j
        if prev!=None: bits=([P[C[0]].index(prev)]+bits)[:b]
        prev=C[0]

def savitch(n,E,x,y,h):
    if h==0: return (x==y or (x,y) in E),1
    cnt=0
    for z in range(n):
        left,c=savitch(n,E,x,z,h-1)
        cnt+=c
        if left:
            right,c=savitch(n,E,z,y,h-1)
            cnt+=c
            if right:return True,cnt
    return False,cnt

tests=0
for case in range(200):
    n=rng.randint(1,5)
    G=[(i,()) for i in range(n)]+[('F',()),('T',())]
    for _ in range(rng.randint(0,20)):
        op=rng.choice(['&','|','~'])
        add(G,op,*rng.sample(range(len(G)),1 if op=='~' else 2))
    o=rng.randrange(len(G))
    H=serialize(n,G,o)
    check_frontiers(G)
    check_window(H,check_frontiers(H))
    for x in itertools.product([False,True],repeat=n):
        assert direct(G,x)[o]==direct(H,x)[len(H)-1]
        tests+=1
print('200 circuits passed serialization, fan-out and frontier checks,',tests,'truth-table rows')
neg=0
for n in range(2,5):
    h=(n-1).bit_length()
    E=[(i,j) for i in range(n) for j in range(n) if i!=j]
    for mask in range(1<<len(E)):
        ok,c=savitch(n,{e for i,e in enumerate(E) if mask>>i&1},0,n-1,h)
        assert c<=(2*n)**h
        if not ok:
            assert c>=n**h
            neg+=1
print(neg,'negative graph instances passed leaf bounds for all loopless graphs on 2 to 4 vertices')
