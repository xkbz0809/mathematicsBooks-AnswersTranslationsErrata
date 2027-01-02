"""习题 15.10 的四次蒙特卡罗实验。每次从整个参数集独立有放回抽取。"""
from pathlib import Path
import random
import csv
from math import isqrt
rng=random.Random(15102017)
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    out=csv.writer(f)
    out.writerow(['p','k','trial','a','b','min_1_to_k','is_strict_min_at_0'])
    for p in (5023309,10570849):
        assert all(p%i for i in range(2,isqrt(p)+1))
        for k in (32,128):
            hits=0
            for trial in range(1,10001):
                a,b=rng.randrange(p),rng.randrange(p)
                values=[(a*x+b)%p for x in range(k+1)]
                lo=min(values[1:])
                flag=values[0]<lo
                hits+=flag
                out.writerow([p,k,trial,a,b,lo,int(flag)])
            print(p,k,hits,hits/10000,1/(k+1))
