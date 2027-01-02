"""有限核验。对应习题 8.4.13。一般情形的证明见题解。"""
from functools import cache
from itertools import product

def val(table,x):
    return (table >> x) & 1

def monotone(d):
    for table in range(1 << (1 << d)):
        if all(val(table,x) <= val(table,x | (1 << a))
               for x in range(1 << d) for a in range(d)):
            yield table

def least(family):
    return [x for x in family if all(x & y == x for y in family)]

def pointwise():
    n=0
    for d in range(1,5):
        for t in monotone(d):
            for i in range(d):
                bit=1 << i
                valid=[x for x in range(1<<d) if bool(x & bit)==bool(val(t,x))]
                assert least(valid)==[bit if val(t,0) else 0]
                n+=1
    print('Single assignment:',n,'all passed')

def closure():
    n=0
    for d in range(1,4):
        for T in product(monotone(d),repeat=d):
            def apply(x):
                return sum(val(t,x)<<i for i,t in enumerate(T))
            fixed=[x for x in range(1<<d) if x==apply(x)]
            x=0
            for i in range(d):
                assert x & apply(x) == x
                x=apply(x)
            assert least(fixed)==[x] and x==apply(x)
            n+=1
    print('Universal closure:',n,'all passed')

@cache
def eq(q,m,n):
    if q==0 or m==n:
        return True
    def extend(a,b):
        return all(any(eq(q-1,i,j) and eq(q-1,a-i-1,b-j-1) for j in range(b))
                   for i in range(a))
    return extend(m,n) and extend(n,m)

def linear_orders():
    k=0
    for q in range(6):
        for m,n in product(range(40),repeat=2):
            assert eq(q,m,n)==(m==n or min(m,n)>=2**q-1)
            k+=1
    print('Order games:',k,'all passed')

if __name__=='__main__':
    pointwise()
    closure()
    linear_orders()
