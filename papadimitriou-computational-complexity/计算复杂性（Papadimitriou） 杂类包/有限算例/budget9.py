"""Check the integer-only window criterion and examples with independent square classes."""
from itertools import combinations
from math import isqrt, factorial, prod, gcd
from sympy.ntheory.modular import crt

def check(k):
    n=2*k+2
    L=factorial(2*k)
    q=[(i*L)**2+1 for i in range(1,k+1)]
    assert all(isqrt(p)**2!=p for p in q)
    assert all(gcd(p,r)==1 for p,r in combinations(q,2))
    Q=prod(i*i for i in q)
    T=100*n**3*Q
    r=int(crt([i*i for i in q],[i*i*L for i in range(1,k+1)])[0])
    lb=((T+k)**2+3)//2
    M=lb+(r+1-lb)%Q
    assert (T+k)**2+2<=2*M<=(T+k+1)**2
    vectors=[(M-1,T+i) for i in range(1,k+1)]
    squares=[x*x+y*y for x,y in vectors]
    assert all((a-i*i*p)%(p*p)==0 for i,(a,p) in enumerate(zip(squares,q),1))
    assert all(gcd(a,p)==1 for i,a in enumerate(squares) for j,p in enumerate(q) if i!=j)
    assert all((M*n-1)**2<n*n*a<(n*M)**2 for a in squares)
    vectors.append((0,M))
    vectors=vectors+[(-x,-y) for x,y in vectors]
    x=y=0
    vertices=[]
    for u,v in vectors:
        vertices.append((x,y))
        x+=u
        y+=v
    assert x==y==0
    for i,j in combinations(range(n),2):
        x,y=vertices[i]
        u,v=vertices[j]
        if j-i not in (1,n-1):
            dx,dy=abs(x-u),abs(y-v)
            if k<=16:
                assert dx**2+dy**2>=(M+1)**2
            else:
                # For several-hundred-thousand-bit coordinates compare linear lower bounds first.
                assert max(dx,dy)>=M+1 or (max(dx,dy)>=M-1 and 2*min(dx,dy)>=M and M>=16)
    return M.bit_length()

def check_simple_triangles():
    for r in range(1,500):
        m=2*r*r+1
        M=2*m*m
        for p in range(m.bit_length()):
            Q=2**p
            a,b=m*m-1,M*M+4*r*r
            assert isqrt(Q*Q*a-1)+1+isqrt(Q*Q*b-1)+1>Q*(m+M)
            assert isqrt(Q*Q*(m*m+1))==Q*m

def check_narrow():
    # Enumerate all small test parameters and all tuples of square lengths, using rigorous rational bounds.
    from itertools import combinations_with_replacement as tuples
    total=0
    for n in range(3,7):
        for B in range(n,7*n):
            r=n-(B*B)%n
            smin=max(1,(B-3)**2//(n*n))
            for a in range(smin,B*B//(n*n)+1):
                # Check (n-1)(B-n sqrt(a))^2 < r exactly.
                d=(n-1)*(B*B+n*n*a)-r
                if d>=0 and d*d>=4*n*n*(n-1)**2*B*B*a:
                    continue
                q=2**64
                # Restrict to the only relevant range: if any edge exceeds B-(n-1)*sqrt(a), tour fails.
                bound=(B*q-(n-1)*isqrt(a*q*q))**2//q**2
                if bound-a>16:
                    continue
                for A in tuples(range(a,bound+1),n):
                    cmp=n*sum(A)<=B*B
                    if cmp:
                        assert sum(isqrt(z*q*q-1)+1 for z in A)<=B*q
                    else:
                        assert sum(isqrt(z*q*q) for z in A)>B*q
                    total+=1
    print('window tuples:',total)

if __name__=='__main__':
    print('k, M bits',[(k,check(k)) for k in (*range(2,18),32,64)])
    check_simple_triangles()
    print('Simple triangles, r=1..499 passed.')
    check_narrow()
