"""习题 20.2.14 的整数分块、相邻置换、互补标记和时钟检查。"""
from itertools import product
from math import comb

def lg_up(p):
    return (p-1).bit_length()

def original_integer_literal(z,m):
    if z<2:
        return bool(z)
    b=1<<lg_up((z-1).bit_length())
    assert m%b==0
    return max((z>>i)&((1<<b)-1) for i in range(0,m,b))%2
for p in range(5):
    m=1<<p
    for z in range(1<<m):
        assert original_integer_literal(z,m)==(z%2 or z in {1<<(1<<i) for i in range(p)})

def adjacent_map(i,p):
    if i >= 1<<(p-1): return i
    h=lg_up(p)
    a=p-2-h
    v=(i>>1)&((1<<h)-1)
    u=i>>(1+h)
    return i^((u>>(a-1-v))&1 if v<a else 0)
for p in range(8,18):
    h=lg_up(p)
    a=p-2-h
    B=2<<h
    perm=[adjacent_map(i,p) for i in range(1<<p)]
    assert all(perm[j]==i and abs(i-j)<=1 for i,j in enumerate(perm))
    blocks={bytes(k%2 for k in perm[i:i+B]) for i in range(0,1<<(p-1),B)}
    assert len(blocks)==1<<a

for q in range(6):
    t=lg_up(q+3)
    width=1<<t
    for answers in product(range(2),repeat=q):
        f=lambda S: int(sum(S)%3==0)
        sub=[]
        for S in product(range(2),repeat=q):
            ok=all(not s or a for s,a in zip(S,answers))
            rank=(sum(S)+1)*ok
            value=f(S)*ok
            block=tuple(int(x<rank) for x in range(width-1))+(value,)
            sub.append(block*4)
        assert max(sub)[-1]==f(answers)
# Check multiplicities of the radix clock if exact square schedule is used.
for n in range(1,10):
    M=2*(n+1)
    for d in [2,3,4]:
        digits=[0,1]+[0]*(d-2)
        elapsed=M
        while True:
            carry=1
            for k in range(d):
                carry,digits[k]=divmod(digits[k]+carry,M)
            elapsed+=1
            if carry: break
        assert elapsed==M**d
# A quick consistency check for periodicity of integer-valued polynomials.
for d in range(1,8):
    vals=[sum((i+2)*comb(n,i) for i in range(d+1)) for n in range(300)]
    for ell in [2,3]:
        mod=ell
        while mod<=d:
            mod*=ell
        assert all((x-y)%ell==0 for x,y in zip(vals,vals[mod:]))
print("OK: numeric literal through 16 bits, adjacent involution and block counts p=8..17, all answer vectors through 5 decisions, sample clocks and residues")
# For integer-valued polynomials in binomial basis, only one mod-6 tag can occur
# if all lengths satisfy the two-tag promise. A period is bounded by 6*d!.
from math import factorial
for degree in range(4):
    for coefs in product(range(6),repeat=degree+1):
        residues={sum(coef*comb(n,i) for i,coef in enumerate(coefs))%6 for n in range(6*factorial(degree))}
        assert not (residues<={0,1} and len(residues)==2)
for i in range(4,25):
    assert 2**i >= i*i
    assert ((i+1)**2*2**((i+1)**2-1)) > i*i*2**(i*i-1)
for n in range(30):
    real=n+1
    rewind=real+(n+1)+1
    assert rewind==2*n+3
    # Reachable u at time t; all transition combinations after the first step.
    for t in range(1,2*n+3):
        for u in range(min(t,2*n+2)+1):
            for du in ([1] if not u else [-1,0,1]):
                if u+du>2*n+2: continue
                dist=2*min(t,n+1)-u
                new=2*min(t+1,n+1)-u-du
                assert 0<=new and -1<=new-dist<=3
                assert abs(new//3-dist//3)<=1
for n in range(70):
    for l in range(70):
        N=2**max(l,n).bit_length()+n
        assert (N-(1<<(N.bit_length()-1)))==n and N>=l
print("OK: mod-6 polynomials through degree 3, marker counts, virtual prefix distance and carried index formula")
