"""习题 7.4.17(a) 的单串时间、分层周期及多候选越界估计。"""
from itertools import product, combinations
from math import ceil, sqrt, lcm, gcd
# Figure 2.3 on the binary input alphabet
def palindrome(x):
    tape = list('>' + x + '_')
    state='s'
    i=t=0
    while state not in ['accept','reject']:
        c=tape[i]; t+=1
        if state=='s':
            if c=='>': i+=1
            elif c=='_': state='accept'
            else:
                tape[i]='>'; state='q'+c; i+=1
        elif state=='q':
            if c=='>': state='s'; i+=1
            else: i-=1
        elif state in ['q0','q1']:
            if c=='_': i-=1; state='r'+state[1]
            else: i+=1
        elif state in ['r0','r1']:
            if c=='>': state='accept'; i+=1
            elif c==state[1]: tape[i]='_'; i-=1; state='q'
            else: state='reject'
        assert 0<=i<len(tape)
    assert (state=='accept')==(x==x[::-1])
    return t

for n in range(14):
    actual=max(palindrome(''.join(x)) for x in product('01',repeat=n))
    assert actual==(n*n+3*n+4)//2
    assert actual<=max(16,n*n)
    assert actual<=max(49,(n-1)**2)
print("Palindrome exact worst-case checked for all 16383 binary inputs of length 0..13")

def check_periods(S,H):
    D={lcm(*comb) for k in range(1,len(S)+1) for comb in combinations(S,k)}
    D=sorted(d for d in D if d<=H)
    for i in range(1,H+1):
        p=lcm(*(d for d in S if i%d==0))
        assert i%p==0
        assert p==1 or p in D
    for e,h in enumerate(D):
        R=H if e+1==len(D) else D[e+1]-1
        for i in range(1,R+1):
            p=lcm(*(d for d in S if i%d==0))
            assert p<=h
for S in [(13,14,15),(11,15,19),(10,12,15,20),(16,17,18,19),(7,49,343)]:
    check_periods(S,1000)
print("LCM layers and clipping checked for five candidate families")
for C in [1,2,3,50]:
    for g in range(1,30):
        for B in [20,29,100,1000000]:
            js = [(B+g-1)//g+r for r in range(C*g+1)]
            assert all(lcm(g*j,g*(j+1))==g*j*(j+1) for j in js)
            assert max(C*B*B//(g*j*(j+1)) for j in js)<=C*g
print("Retreat anchor and integer-quotient bounds checked")
