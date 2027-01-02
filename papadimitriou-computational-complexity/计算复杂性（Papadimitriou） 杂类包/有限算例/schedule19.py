"""Exact dynamic program for the OR precedence instances in Theorem 19.7.
Run with Python 3, no non-standard libraries. A signed integer denotes a literal.
"""
from fractions import Fraction as F
from itertools import combinations,product
from functools import lru_cache
from math import prod

def graph(q,clauses,wrong_arcs=False):
    preds=[];lit={}
    def layer(p,k):
        s=len(preds);preds.extend([p]*k)
        return ((1<<k)-1)<<s
    top=0
    for i,quant in enumerate(q,1):
        top=layer(top,2)
        r=2 if quant=='E' else 1
        lit[i]=layer(top,r)
        lit[-i]=layer(top,r)
        top=lit[i]|lit[-i]
    mand=bottom=layer(top,1)
    abandon=layer(0,2)
    for c in clauses:
        p=abandon|(bottom if wrong_arcs else 0)
        for x in c:p|=lit[x]
        mand|=layer(p,1)
    return preds,mand

def opt(q,clauses,wrong_arcs=False):
    pred,M=graph(q,clauses,wrong_arcs)
    @lru_cache(None)
    def solve(done):
        if not M&~done:return F(0)
        vals=[]
        for i,p in enumerate(pred):
            if (done>>i)&1 or p and not done&p:continue
            vals.append(solve(done|(1<<i)))
        if len(vals)==1:return 1+vals[0]
        a,b=sorted(vals)[:2]
        return (1+a+b)/2
    a=solve(0)
    return a,len(pred),solve.cache_info().currsize
def truth(q,clauses):
    def test(bits):
        i=len(bits)
        if i==len(q):return all(any(bits[abs(x)-1]==(x>0) for x in c) for c in clauses)
        return (all if q[i]=='A' else any)(test(bits+[b]) for b in (False,True))
    return test([])

def check(q,c,show=False):
    h=F(2*len(q)+len(c)+2,2)
    v,n,H=opt(q,c)
    y=truth(q,c)
    assert v>=h and ((v==h)==y)
    assert y or v>=h+F(1,4*2**n)
    assert (v<h+F(1,8*2**n))==y
    if show:print(q,c,y,'states',H,'lower bound',h,'opt',v,'gap',v-h)
    return H
if __name__=='__main__':
    c=((1,2),(-1,-2))
    check('EA',c,True)
    print('figure as printed',opt('EA',c,True)[0], 'old threshold',F(4*2+2*2+7,4))
    check('EAE',((1,2),(-1,-2),(3,-2)),True)
    testcases=[]
    for n in (1,2):
        options=[tuple(i*x for i,x in enumerate(signs,1) if x) for signs in product([-1,0,1],repeat=n)]
        for q in map(''.join,product('EA',repeat=n)):
            for m in range(3):
                for clauses in combinations(options,m):
                    testcases.append((q,clauses))
    print(len(testcases),'additional instances,',sum(check(q,c) for q,c in testcases),'states')
