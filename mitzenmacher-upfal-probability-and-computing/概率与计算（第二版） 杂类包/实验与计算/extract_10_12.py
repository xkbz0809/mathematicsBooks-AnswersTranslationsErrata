"""Exercise 10.12(g). Python 3. Simulate the actual output bits. Use NumPy
and scipy to check the simulated mean against an independent finite-size
recursion. True means heads. All odd trailing bits are dropped locally."""
from collections import Counter
from itertools import product
from statistics import mean,stdev
from random import Random
from math import log2,sqrt,comb
import csv

def extract(x):
    if len(x)<2: return []
    o,y,z=[],[],[]
    for a,b in zip(x[::2],x[1::2]):
        z.append(a==b)
        if a==b: y.append(a)
        else: o.append(int(b))
    return o+extract(y)+extract(z)

def check():
    # Enumerate short inputs; compare the exact multiplicities under every
    # type (input H-count, output length) without assuming a bias.
    for n in range(13):
        groups={}
        for x in product([False,True],repeat=n):
            y=tuple(extract(x))
            groups.setdefault((sum(x),len(y)),Counter())[y]+=1
        for (h,l),c in groups.items():
            assert len(c)==2**l and len(set(c.values()))==1

def estimates(n,p):
    # Return E[L_t] for each input size t = 0,...,n.
    import numpy as np
    from scipy.stats import binom
    if n<2 or p==0 or p==1:
        return np.zeros(n+1)
    m=n//2
    s=p*p+(1-p)*(1-p)
    ey=estimates(m,p*p/s)
    ez=estimates(m,s)
    # Given count r of equal pairs, the mark string is uniform over
    # strings of weight r, not i.i.d.  Thus E[L_Z|r] is needed for the
    # variance. Only compute the unconditional mean; skip the variance.
    k=np.arange(m+1)
    pm=binom.pmf(k[None,:],k[:,None],s)
    E=k*(1-s)+pm@ey+ez
    return np.repeat(E,2)[:n+1]

def H(p):return -p*log2(p)-(1-p)*log2(1-p)
if __name__=='__main__':
    check()
    n=1024
    p=.7
    r=Random(1012007)
    counts=[]
    with open('extract_10_12.csv','w',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['trial','heads','length','ones'])
        for i in range(1,1001):
            x=[r.randrange(10)<7 for _ in range(n)]
            y=extract(x)
            counts.append(len(y))
            w.writerow([i,sum(x),len(y),sum(y)])
    freq=Counter(counts)
    with open('lengths_10_12.csv','w',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['length','frequency'])
        w.writerows(sorted(freq.items()))
    print('exhaustive checks n=0..12 passed')
    print('nH(p) =', n*H(p),'mean =',mean(counts),'sd =',stdev(counts),
          'range =',min(counts),max(counts),'ratio =',mean(counts)/(n*H(p)))
    print('bins of width 20',sorted(Counter(i//20*20 for i in counts).items()))
    print('independent analytic mean via recursion',estimates(n,p)[-1])
    for a in [2,3]:
        S=sum(k**-a for k in range(1,11))
        print('ex10.1',a,S,log2(S)+(a/S)*sum(k**-a*log2(k) for k in range(1,11)))
    for k in range(1,7):
        n=2*k+1
        print('ex10.18',k,sum(comb(n,j)*9**(n-j) for j in range(k+1,n+1))/10**n)
