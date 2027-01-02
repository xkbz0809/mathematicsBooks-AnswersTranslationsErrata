"""Small exhaustive checks of the list encoding under a given canonical cover.
This is separate from the proof and tests the orientation/ownership counting.
"""
from itertools import permutations,combinations,product

def check_real():
    nv=0
    for n in range(2,7):
        for r in range(1,min(3,n)+1):
            X=tuple(range(r))
            Y=tuple(range(r,n))
            E=[(i,j) for i in X for j in range(i+1,n)]
            # For n=6,r=3 sample with a fixed stride to limit testing time.
            for mask in range(0,2**len(E),31 if len(E)>10 else 1):
                G={e for j,e in enumerate(E) if mask&1<<j}
                def cheap(a,b):
                    return int(a is not None and b is not None and tuple(sorted([a,b])) in G)
                optimum=max(sum(cheap(a,b) for a,b in zip(p,p[1:])) for p in permutations(range(n)))
                best=0
                for order in permutations(X):
                    slots=[[None]+[y for y in Y if cheap(y,x)] for x in order]
                    for values in product(*(a for s in slots for a in (s,s))):
                        if len(set(values)-{None})!=sum(v is not None for v in values):continue
                        A=[a for i,x in enumerate(order) for a in (values[2*i],x,values[2*i+1]) if a is not None]
                        red=sum(cheap(a,b) for a,b in zip(A,A[1:]))
                        score=0
                        for i,x in enumerate(order):
                            l=values[2*i]
                            if l is None and i>0:
                                l=values[2*i-1] if values[2*i-1] is not None else order[i-1]
                            right=values[2*i+1]
                            if right is None and i+1<r:
                                right=values[2*i+2] if values[2*i+2] is not None else order[i+1]
                            score+=cheap(l,x)*int(l in Y)+cheap(x,right)
                        assert score==red,(G,order,A,score,red)
                        best=max(best,score)
                assert optimum==best,(G,n,r,best,optimum)
                nv+=1
    return nv

def check_faults():
    # All center orderings and slots for K_{2,3} with center-center edge,
    # plus deliberately malformed center and side labels.
    X={1,2};Y={3,4,5}
    def gain(a,b):
        return int(a!=b and a in X|Y and b in X|Y and not {a,b}<=Y)
    n=0
    for A in product(range(6),repeat=6):
        for mask in range(4):
            good=[i for i in range(2) if mask&1<<i]
            if len({A[3*i+1] for i in good}&X)!=len(good):continue
            S=[(a,i) for i,a in enumerate(A) if i%3==1 or a]
            retained=[]
            duplicates=0
            score=2*(2-len(good))
            valid=True
            for a,i in S:
                if i//3 not in good:continue
                if i%3!=1:
                    if a not in Y:valid=False;break
                    if a in retained:duplicates+=1;continue
                else:
                    j=S.index((a,i))
                    if j>0 and S[j-1][0] in Y:score+=gain(a,S[j-1][0])
                    if j+1<len(S):score+=gain(a,S[j+1][0])
                retained.append(a)
            if not valid:continue
            recovered=sum(gain(a,b) for a,b in zip(retained,retained[1:]))
            assert score-recovered<=8*(2-len(good))+2*duplicates,(S,A,score,retained,duplicates)
            n+=1
    return n

if __name__=='__main__':
    print("exact encoding tests",check_real())
    print("malformed table tests",check_faults())
