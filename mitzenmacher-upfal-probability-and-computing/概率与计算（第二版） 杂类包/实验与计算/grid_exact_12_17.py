"""Independent count for the 10x10 grid by inclusion-exclusion on monochromatic edges.
No simulation results are used in the recursion. Requires Python 3.10+.
python3 grid_exact_12_17.py > grid_exact_12_17.txt
"""
from collections import defaultdict
from functools import lru_cache
from fractions import Fraction
from pathlib import Path
import csv
def canonical(a):
    index={}
    return tuple(index.setdefault(x,len(index)) for x in a)

@lru_cache(None)
def detach(p,i):
    # A new isolated vertex replaces the old one in column i.
    return canonical(p[:i]+(-1,)+p[i+1:]), (p.count(p[i])==1)

@lru_cache(None)
def join(p,i):
    return canonical(tuple(p[i-1] if x==p[i] else x for x in p))

def solve(w,h,q,report=False):
    d={tuple(range(w)):1}
    for row in range(h):
        for i in range(w):
            if row:
                f=defaultdict(int)
                for p,t in d.items():
                    if t:
                        new,finished=detach(p,i)
                        f[new]+=t*q if finished else t  # omit vertical edge
                        f[p]-=t                        # include it
                d=f
            if i:
                f=defaultdict(int)
                for p,t in d.items():
                    if t and p[i-1]!=p[i]:
                        f[p]+=t                       # omit horizontal edge
                        f[join(p,i)]-=t               # include it
                d=f
        if report: print("row",row+1,"nonzero states",sum(1 for t in d.values() if t))
    return sum(t*q**len(set(p)) for p,t in d.items())

if __name__=='__main__':
    for q in range(2,11):
        assert solve(2,2,q)==(q-1)**4+q-1
        for n in [1,2,3,5,8]:
            assert solve(1,n,q)==q*(q-1)**(n-1)
            assert solve(n,2,q)==solve(2,n,q)==q*(q-1)*(q*q-3*q+3)**(n-1)
    z=solve(10,10,10,True)
    print("exact count",z)
    by=defaultdict(list)
    with Path(__file__).with_name('grid_12_17.csv').open(encoding='utf8') as f:
        for row in csv.DictReader(f):
            by[int(row['prefix'])].append(Fraction(row['conditional']))
    assert len(by)==81
    estimate=10*9**18
    for v in by.values(): estimate*=8+sum(v)/len(v)
    print("estimate",float(estimate))
    print("signed relative error",float(estimate/z-1))
    print("within 10%:",abs(estimate/z-1)<=Fraction(1,10))
