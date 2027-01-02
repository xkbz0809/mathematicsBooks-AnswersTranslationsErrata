"""六点集逐个实现 64 个子集。闭正方形的坐标全用整数作比较。"""
from itertools import combinations
from math import gcd
from pathlib import Path
import csv

P = [(-5, 0), (-4, 3), (-2, 4), (2, 4), (4, 3), (5, 0)]
points = set(range(1,7))

def witness(S):
    if not S:
        return 1,0,8,8,1
    directions = [(a,b) for a in range(1,6) for b in range(1-a,a+1) if gcd(a,b)==1]
    for a,b in sorted(directions, key=lambda t: (t[0]**2+t[1]**2,t)):
        u,v = zip(*[(a*x+b*y, a*y-b*x) for x,y in P])
        x = [u[i-1] for i in S]
        y = [v[i-1] for i in S]
        L = max(max(x)-min(x),max(y)-min(y),1)
        for l in range(max(x)-L,min(x)+1):
            for d in range(max(y)-L,min(y)+1):
                if all(not (l<=u[i-1]<=l+L and d<=v[i-1]<=d+L) for i in points-S):
                    return a,b,l,d,L
    raise ValueError(S)

def cut(w):
    a,b,l,d,L = w
    assert a*a+b*b>0 and L>0
    return {i for i,(x,y) in enumerate(P,1)
            if 0<=a*x+b*y-l<=L and 0<=a*y-b*x-d<=L}

def reps(S):
    consecutive = any(S=={1+(i+j)%6 for j in range(len(S))} for i in range(6))
    return not consecutive and sorted(S)<=sorted(7-i for i in S)

def name(S):
    return ''.join(map(str,sorted(S))) or 'empty'

if __name__=='__main__':
    rows = []
    with Path(__file__).with_suffix('.csv').open('w', encoding='utf-8', newline='') as f:
        out=csv.writer(f)
        out.writerow(['subset','a','b','l','d','L'])
        for n in range(7):
            for group in combinations(range(1,7),n):
                S=set(group)
                w=witness(S)
                assert cut(w)==S
                out.writerow([name(S),*w])
                if reps(S):
                    rows.append((name(S),w))
    assert len(rows)==17
    for r in rows:
        print(r)
