"""Exact finite checks of the Taylor construction, with no floating-point roots."""
from itertools import combinations
from math import isqrt, gcd, comb, factorial
from functools import reduce
from sympy import Matrix

def instance_parameters(k,sign,M0):
    a=[j*M0 for j in range(1,k+1)]
    b=[4 if sign*(-1)**i==1 else 4-4*x for i,x in enumerate(a)]
    def column(u,v):
        h=[0,1]
        for j in range(1,k):
            h.append(u*h[-1]-v//4*sum(h[p]*h[j-p] for p in range(1,j)))
        return h[1:]
    H=Matrix([column(u,v) for u,v in zip(a,b)]).T
    F=H[:-1,:]
    m=[int(F[:,[j for j in range(k) if j!=i]].det()) for i in range(k)]
    if min(m)<=0 or H.det()<=0:
        return None
    d=reduce(lambda x,y:x*y//gcd(x,y),[abs(v)//2 for v in b],1)
    w=[2*d*r//abs(v) for r,v in zip(m,b)]
    vals=[sum(w[i]*(b[i]//2)*(-1)**p*H[p,i] for i in range(k)) for p in range(k)]
    assert vals==([0]*(k-1)+[sign*d*H.det()])
    return a,b,w,abs(int(vals[k-1]))

def check(k,sign):
    M0=2
    while not (data:=instance_parameters(k,sign,M0)):
        M0*=2
    a,b,w,lead=data
    t=2**256
    M=t*t
    edges=[(z*(M+u),2*z) if v==4 else (z*(M+u-2),2*t*z) for u,v,z in zip(a,b,w)]
    assert all(x*x+y*y==z*z*((M+u)**2+v) for (x,y),z,u,v in zip(edges,w,a,b))
    edges=sorted(edges,key=lambda v:sum(v[1]*u[0]>u[1]*v[0] for u in edges))
    X=sum(x for x,y in edges)
    Y=sum(y for x,y in edges)
    B=X+Y+sum(z*(M+u) for z,u in zip(w,a))
    edges.extend([(-X,0),(0,-Y)])
    x,y=0,0
    poly=[]
    for u,v in edges:
        poly.append((x,y))
        x+=u
        y+=v
    assert x==y==0
    n=k+2
    for j in range(n):
        x,y=poly[j]
        u,v=edges[j]
        for i in range(n):
            if i!=j and i!=(j+1)%n:
                p,q=poly[i]
                assert (p-x)*v<(q-y)*u
    D2=max((x-X1)**2+(y-Y1)**2 for (x,y),(X1,Y1) in combinations(poly,2))
    rad=[u*u+v*v for u,v in edges]
    Q=2**(512*k+160)
    low=sum(isqrt(j*Q*Q) for j in rad)-Q*B
    high=low+n
    assert sign*low>0 and sign*high>0
    assert max(abs(low),abs(high))*M**k*100<=101*lead*Q
    assert min(abs(low),abs(high))*M**k*100>=99*lead*Q
    gap_ok=4*max(abs(low),abs(high))*(isqrt(D2)+1)**3<Q
    def threshold(p):
        l=2**p
        if sign==1:
            return sum(isqrt(j*l*l) for j in rad)>l*B
        return sum(isqrt(j*l*l-1)+1 for j in rad)<=l*B
    assert gap_ok
    a0=-1
    p=512*k+160
    assert threshold(p)
    while p-a0>1:
        mid=(p+a0)//2
        if threshold(mid):
            p=mid
        else:
            a0=mid
    assert threshold(p) and not threshold(p-1)
    print(f'k={k:2d}, sigma={sign:+d}, N={M0:3d}, gap_lt_detour={gap_ok}, perimeter_min_p={p}')
    if k==4:
        print(' a,b,w,lead =',data)
    # Check the finite difference coefficient for a positive-b edge.
    i=b.index(4)
    r=2*k-2
    h=1
    while 2*w[i]*factorial(r+1)*h**r<=2**(r+2)*lead:
        h*=2
    diff=sum((-1)**(r-j)*comb(r,j)*w[i]*isqrt(Q*Q*(((t+j*h)**2+a[i])**2+4)) for j in range(r+1))
    factor=2*w[i]*factorial(r+1)*h**r
    assert abs(diff*t**(2*k)-factor*Q)*100<factor*Q

if __name__=='__main__':
    for k in range(4,13):
        for sign in [-1,1]:
            check(k,sign)
