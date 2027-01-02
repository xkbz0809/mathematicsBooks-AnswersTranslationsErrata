"""9.5.15(d)。用整数系数多项式判断指定巡回是否超过预算。
为独立检查正确性，直接存储小例的全部系数。一般空间上界的重算方法见题解。
"""
from math import isqrt,lcm
from collections import Counter
from itertools import combinations_with_replacement
from random import Random

def multiply(P,Q):
    out=[0]*(len(P)+len(Q)-1)
    for i,u in enumerate(P):
        for j,v in enumerate(Q):out[i+j]+=u*v
    return out

def shift(P,a):
    # 由 Horner 法求 P(X+Y)=E(X)+Y O(X)，Y²=a
    E=[P[-1]];O=[0]
    for c in reversed(P[:-1]):
        E,O=([c]+E,[0]+O)
        for j in range(len(E)-1):
            E[j]+=a*O[j+1];O[j]+=E[j+1]
    return E,O
def within(A,B):
    a=Counter(x for x in A if x)
    P=[B,1]
    for x,r in a.items():
        # 依次消去一个根式。其全部正负组合与文中相同
        t=x*r*r
        e,o=shift(P,t)
        P=[u-t*v for u,v in zip(multiply(e,e),multiply(o,o))]
        while not P[-1]:P.pop()
    assert P[-1]==1 and len(P)==(1<<len(a))+1
    H=1+abs(B)+sum(x*r for x,r in a.items())
    assert max(map(abs,P))<=pow(H,1<<len(a))
    return min(P)>=0

def independent(A,B):
    # 独立地取有理上下界。有理整数相等时上下界相同
    for exponent in (8,16,32,64,128,256,512):
        scale=1<<exponent
        low=high=0
        for a in A:
            target=a*scale*scale
            q=isqrt(target)
            low+=q
            high+=q+(q*q!=target)
        if low>scale*B:return False
        if high<=scale*B:return True
    raise ArithmeticError('The chosen sample straddles a comparison threshold.')

def dyadic(A,B):
    H=1+abs(B)+sum(A)
    d=1<<len(set(A)-{0})
    p=d*H.bit_length()+len(A).bit_length()
    return sum(isqrt(a<<(2*p)) for a in A)<=B<<p

def basis(A):
    # 子集按位掩码记录，D[mask] 为相应乘积
    D=[1];terms=[]
    for a in A:
        if not a:continue
        for mask,d in enumerate(D):
            u=isqrt(a*d)
            if u*u==a*d:
                terms.append((mask,u,d))
                break
        else:
            terms.append((len(D),1,1))
            D=D+[a*d for d in D]
    return D,terms

def compressed(A,B):
    D,T=basis(A)
    scale=lcm(*(v for _,u,v in T))
    # 键 (次幂, 位掩码) 代表 X^i 乘相应根式的积
    P={(0,0):1}
    for signs in range(len(D)):
        Q=Counter({(1,0):1,(0,0):scale*B})
        for j,u,v in T:
            Q[0,j]-=(-1)**((j&signs).bit_count())*u*(scale//v)
        R=Counter()
        for (i,j),x in P.items():
            for (k,m),y in Q.items():
                R[i+k,j^m]+=x*y*D[j&m]
        P={k:x for k,x in R.items() if x}
    assert P[len(D),0]==1 and all(m==0 for i,m in P)
    return min(P.values())>=0

def more():
    gen=Random(91453)
    checks=0
    for family in ([1],[1,2],[1,2,3,6],[1,2,3,5,6,10,15,30]):
        for _ in range(80):
            A=[gen.choice(family)*gen.randrange(1,28)**2 for _ in range(gen.randrange(12,25))]
            A.extend(family);A.append(0)
            D,_=basis(A)
            assert len(D)==len(family)
            gen.shuffle(A)
            assert len(basis(A)[0])==len(D)
            lo=sum(isqrt(a*2**80) for a in A)>>40
            for B in (lo-1,lo,lo+1):
                assert compressed(A,B)==independent(A,B)
                checks+=1
    # 预算等于一项带负号的共轭和，但不等于原和
    assert not within([1,4],1)
    assert not within([2,8,18,1],1)
    print('9.5.15(d) 以至多三个基本根式表示多种边长，重排及消元另检验',checks,'例。')

def test():
    count=equal=0
    for n in range(5):
        for A in combinations_with_replacement(range(0,12),n):
            for B in range(-1,3*n+4):
                assert within(A,B)==dyadic(A,B)==independent(A,B),(A,B)
                count+=1
                if all(isqrt(a)**2==a for a in A)and B==sum(map(isqrt,A)):equal+=1
    gen=Random(90515)
    for n in range(2,7):
        for _ in range(37):
            points=[(gen.randrange(-8,9),gen.randrange(-8,9)) for i in range(n)]
            A=[(x-u)**2+(y-v)**2 for (x,y),(u,v) in zip(points,points[1:]+points[:1])]
            lo=sum(isqrt(a) for a in A)
            for B in range(lo,lo+n+1):
                assert within(A,B)==dyadic(A,B)==independent(A,B)
                count+=1
    print('9.5.15(d) 根式和的正负号乘积判据与整数区间法对比',count,'例，其中第一组精确相等',equal,'例。')
if __name__=='__main__':
    test()
    more()
