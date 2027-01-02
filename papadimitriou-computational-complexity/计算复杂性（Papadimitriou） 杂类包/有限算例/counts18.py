"""Enumerate the small cycle covers, count preserving maps and random subspaces of chapter 18."""
from itertools import product,permutations
from fractions import Fraction
from collections import Counter
from math import prod
def per(A):
    return sum(prod(A[i][v] for i,v in enumerate(p))for p in permutations(range(len(A))))
A=[[int(x)for x in row]for row in ('1010','1010','0101','0111')]
M=[[0,1,-1,-1],[1,-1,1,1],[0,1,1,2],[0,1,3,0]]
def minor(I,J):return per([[x for j,x in enumerate(row) if j not in J] for i,row in enumerate(M) if i not in I])
assert per(A)==4
Q=Counter()
# top, centre, left, right: the two left-to-right edges are distinct
for T,C,L,R in product(['c','l'],['t','l','r'],['c','r','r*'],['t','c','l']):
    if len({T,C,L[:1],R})==4:Q[T=='l',L=='r*',R=='t']+=1
assert len(Q)==7 and max(Q.values())==1 and Q[1,1,1]==0
assert per(M)==minor([0],[0])==minor([3],[3])==minor([0,3],[0,3])==0
assert minor([0],[3])==minor([3],[0])==4
assert per([row+[int(i in (0,3))]for i,row in enumerate(M)]+[[1,0,0,1,1]])==8
print('Cycle covers verified: Fig. 18.1: 4. Fig. 18.3: 7 distinct external patterns, each multiplicity 1. Fig. 18.4: 0,0,0,0,4,4; with g total 8.')
for lit in product([0,1],repeat=3):
    count=0
    for b in product([0,1],repeat=9):
        s=b[:3];t=b[3:6];u=iter(b[6:])
        if sum(s)!=1:continue
        if any(s[i]+1-lit[i]+t[i]!=1 for i in range(3)):continue
        if any(s[j]+lit[i]+next(u)!=1 for i in range(3) for j in range(i+1,3)):continue
        assert s[lit.index(1)]==1
        count+=1
    assert count==int(any(lit))
print('First-true witness mapping checked across 4096 assignments.')
for n in range(1,5):
    masks=[sum(1<<i for i in range(2**n)if not((j&i).bit_count()&1))for j in range(2**n)]
    candidates=range(1,1<<(2**n));m=2**n
    dp=[int(x.bit_count()==1)for x in range(1<<m)]
    lowest=Fraction(1)
    for r in range(1,n+2):
        dp=[sum(dp[x&mask]for mask in masks)for x in range(1<<m)]
        if r>=2:
            V=min(Fraction(dp[x],m**r) for x in candidates if 2**(r-2)<=x.bit_count()<=2**(r-1))
            lowest=min(lowest,V);assert V>=Fraction(1,8)
    print('n=',n, 'all',len(candidates),'nonempty sets incl. 0; min isolation probability',lowest)
