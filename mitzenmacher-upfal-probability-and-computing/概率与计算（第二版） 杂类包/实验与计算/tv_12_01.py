"""Exact TV for binomials. python3 tv_12_01.py n1 n2 p1 p2 (decimal or p/q)."""
from fractions import Fraction as F
import math,sys
def weights(n,p):
    """Stream the numerators, with the common denominator b**n for p=a/b."""
    a,b=p.numerator,p.denominator
    if a==b:
        for _ in range(n):
            yield 0
        yield 1
        return
    w=(b-a)**n
    yield w
    for j in range(n):
        w=w*(n-j)*a//((j+1)*(b-a))
        yield w

def tv(n1,n2,p1,p2):
    from itertools import zip_longest
    p1,p2=F(p1),F(p2)
    if n1<1 or n2<1 or not (0<=p1<=1 and 0<=p2<=1):
        raise ValueError("输入两个正整数和两个 [0,1] 内的概率")
    d1,d2=p1.denominator**n1,p2.denominator**n2
    den=math.lcm(d1,d2)
    a,b=den//d1,den//d2
    s=positive=total1=total2=0
    for x,y in zip_longest(weights(n1,p1),weights(n2,p2),fillvalue=0):
        diff=x*a-y*b
        s+=abs(diff)
        positive+=max(0,diff)
        total1+=x
        total2+=y
    assert (total1,total2)==(d1,d2) and s==2*positive
    return F(positive,den)

def report(n1,n2,p1,p2,details=False):
    v=tv(n1,n2,p1,p2)
    k=math.floor(1000*v+F(1,2))
    if details:
        print(n1,n2,p1,p2,v, "%.12f"%float(v),end=" ")
    print(f"{k//1000}.{k%1000:03d}")

if __name__=='__main__':
    if len(sys.argv)>1:
        a,b,c,d=sys.argv[1:]
        report(int(a),int(b),c,d)
    else:
        assert tv(1,1,0,1)==1 and tv(2,4,0,0)==0
        for row in [(20,20,'0.5','0.49'),(20,21,'0.5','0.5'),(21,21,'0.5','0.49')]:
            report(*row,details=True)
