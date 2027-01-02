"""Construct and check the reduced pure cyclic transducers for 8.4.7(b).
Gap p is immediately BEFORE letter p. The gap maps lift equivariantly to Z.
"""
import bisect
import itertools
import collections
import random

def move(op, word):
    kind,u=op
    if kind=='D': return word[:u]+word[u:u+1]+word[u:]
    if kind=='X': return word[:u]+word[u+1:]
    if kind=='R': return word[u:]+word[:u]
    f=min if kind=='A' else max
    return word[:u]+[f(word[u:u+2])]+word[u+2:]
def lift(z,M,op,positive):
    d,i=divmod(z,M)
    kind,u=op
    if kind=='D': return d*(M+1)+i+(i>u)
    if kind=='X': return d*(M-1)+i-(i>u)
    if kind=='R': return z-u
    return d*(M-1)+i-(i>u+1 or (i==u+1 and positive!=(kind=='A')))
def first_index(locs,M,y):
    k=len(locs); q=(y-locs[0]-1)//M
    return q*k + bisect.bisect_left(locs,y-q*M)
def order(locs):
    M,P,Q=locs
    return [first_index(Q,M,p) for p in P]
def slots(locs):
    M,P,Q=locs
    k=len(P)
    W=[None]*(2*k)
    for i in range(k):
        x=i+first_index(Q,M,P[i])
        y=i+first_index(P,M,Q[i]+1)
        assert W[x%(2*k)] is None
        W[x%(2*k)]=i+1
        assert W[y%(2*k)] is None
        W[y%(2*k)]=-i-1
    return W

def signature(locs,y):
    M,P,Q=locs
    return (first_index(P,M,y+1)+first_index(Q,M,y+1))%(2*len(P))
def swap_labels(sigma,route):
    n=len(sigma)
    for x,pos in route:
        a=x%n;b=(x+1)%n
        if (sigma[a]>0)!=pos or (sigma[b]>0)==pos:
            raise ValueError((sigma,x,pos,route))
        sigma[a],sigma[b]=sigma[b],sigma[a]

def exchange(x,a,b,positive):
    return [(x+r+j,positive) for r in range(b) for j in reversed(range(a))]
def undo(route):
    return [(x,not pos) for x,pos in reversed(route)]
def clash(locs,g,positive):
    M,P,Q=locs
    f=lambda L,d:first_index(L,M,g+d)
    a,c=[f(P,d+1)-f(P,d) for d in range(2)]
    b,e=[f(Q,d+1)-f(Q,d) for d in range(2)]
    x=f(P,0)+f(Q,0)
    if positive:
        route=exchange(x,a,b,True)+exchange(x+a+b,c,e,True)+exchange(x+b,a,e,True)
    else:
        route=exchange(x+a,b,c,False)
    return route+undo(route)
def route_to(p,q):
    A=order(p); B=order(q)
    def dec(H):
        moves=[(i-r,i,i+r) for i,h in enumerate(H) for r in range(min(A[i],B[i]),h)]
        return [(x,False) for _,_,x in sorted(moves)]
    return dec(A)+undo(dec(B))
def compile_phase(m,S,ops,stats):
    k=len(S)
    M=m; P=list(S); Q=list(S)
    start=(m,P,Q)
    sigma=slots(start)
    prev=start
    met={(i,i) for i in range(k)}
    out=[]
    assert k>1
    for t,op in enumerate(ops):
        old=(M,P,Q)
        P=[lift(p,M,op,True) for p in P]
        Q=[lift(q,M,op,False) for q in Q]
        M+= {'D':1,'R':0}.get(op[0],-1)
        cur=(M,P,Q)
        contacts=set()
        for i,p in enumerate(P):
            for j,q in enumerate(Q):
                if (i,j) not in met and (p-q)%M==0:
                    met.add((i,j))
                    # lift N_j to the same target as P_i
                    v=old[1][i];w=old[2][j]+((p-q)//M)*old[0]
                    assert abs(v-w)==1
                    contacts.add((min(v,w)%old[0],v<w))
        if contacts:
            stats['events']+=1
            r=route_to(prev,old)
            swap_labels(sigma,r); assert sigma==slots(old)
            out+=r
            for g,pos in contacts:
                r=clash(old,g,pos);swap_labels(sigma,r);assert sigma==slots(old)
                out+=r
            if len(met)==k*k:
                stats['uniform']+=1
                return out,None
            r=route_to(old,cur);swap_labels(sigma,r);assert sigma==slots(cur)
            out+=r
            prev=cur
        H=order(cur)
        assert min(H)>=-2*k and max(H)<=3*k
    r=route_to(prev,cur);swap_labels(sigma,r);assert sigma==slots(cur)
    out+=r
    return out,cur

def compressed(x,route,end,length):
    W=[v for i,b in enumerate(x) for v in (x[i-1],max(x[i-1],b))]
    n=len(W)
    for j,pos in route:
        W[(j+1)%n]=(min if pos else max)(W[j%n],W[(j+2)%n])
    if end is None:
        assert len(set(W))==1
        return [W[0]]*length
    return [W[signature(end,y)] for y in range(length)]

def check(m,S,ops,stats):
    assert m>=len(S)>=2 and ops
    route,end=compile_phase(m,S,ops,stats)
    stats['phases']+=1
    stats['swaps']+=len(route)
    assert len(route)<=100*len(S)**4
    for x in itertools.product([0,1],repeat=len(S)):
        W=[x[bisect.bisect_right(S,i)-1] for i in range(m)]
        for op in ops: W=move(op,W)
        U=compressed(x,route,end,len(W))
        assert W==U, (m,S,ops,x,route,end,W,U)
        stats['inputs']+=1

def random_chain(m,L,padded=False):
    chain=[];w=m
    for _ in range(L):
        choices=['D','R']
        if w>1: choices+=['A','O','X'] if not padded else ['A','O']
        c=random.choice(choices)
        i=random.randrange(w-(c in ('A','O')))
        chain.append((c,i))
        w+={'D':1,'R':0}.get(c,-1)
    return chain
def all_chains(m,L):
    if L==0:
        yield []
        return
    for c in ['D','R']+(['A','O','X'] if m>1 else []):
        for i in range(m-(c in ('A','O'))):
            for rest in all_chains(m+{'D':1,'R':0}.get(c,-1),L-1):
                yield [(c,i)]+rest
if __name__=='__main__':
    rng=random.Random(847); random.seed(847)
    stats=collections.Counter()
    for m in range(2,5):
        for chain in all_chains(m,3):
            for k in range(2,m+1):
                for S in itertools.combinations(range(m),k): check(m,S,chain,stats)
        print('exhaustive',m,stats,flush=True)
    for m in (2,3,4,6,8,16,30):
        for r in range(1000):
            k=rng.randint(2,min(m,8))
            S=sorted(rng.sample(range(m),k))
            check(m,S,random_chain(m,rng.randint(10,125),r%2),stats)
        print('random',m,stats,flush=True)
