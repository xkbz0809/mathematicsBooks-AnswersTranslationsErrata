"""独立检验引理 6.15 译注反例。小规模按所有与结果有关的公平位穷举。"""
from fractions import Fraction
from itertools import product

def check(h):
    k=2*h
    C = ['c'+str(i) for i in range(h)]+['l','r']+['extra'+str(i) for i in range(h-2)]
    clauses=[C]
    schedule=C[:h]
    for u in ['l','r']:
        P=[u+'p'+str(i) for i in range(k-1)]+[u+'end']
        D=[u+'d'+str(i) for i in range(h-1)]+[u]+[u+'b'+str(i) for i in range(h)]
        A=[u+'a'+str(i) for i in range(h-1)]+[u+'end']+D[h:]
        clauses += [P,D,A]
        schedule += P[:h]+D[:h-1]+A[:h-1]
    schedule+=['l','r']+clauses[2][h:]+clauses[5][h:]+['lend','rend']
    # 剩余的私有文字只在 P、C 内，对端点无影响。
    assert all(len(set(c))==k for c in clauses)
    assert len(schedule)==len(set(schedule))
    total=[0,0,0,0]
    for bits in product([0,1],repeat=len(schedule)):
        blocked=set()
        zeros=[0]*7
        satisfied=[False]*7
        for v,b in zip(schedule,bits):
            if v in blocked: continue
            for j,c in enumerate(clauses):
                if v not in c or satisfied[j]:continue
                if b:satisfied[j]=True
                else:
                    zeros[j]+=1
                    if zeros[j]==h: blocked.update(c)
        total[(not satisfied[3])+2*(not satisfied[6])]+=1
    n=sum(total)
    a=Fraction(total[1]+total[3],n)
    b=Fraction(total[2]+total[3],n)
    joint=Fraction(total[3],n)
    q=Fraction(1,2**h)
    assert a==b==q*q+(1-q)*q*(1+q*q)
    assert joint==q*q*q+(1-q)*(q*(1+q*q))**2
    assert joint-a*b==q**7*(1-q)>0
    print('k, total, marginal, joint, covariance')
    print(k,n,a,joint,joint-a*b)
if __name__=='__main__':
    check(2)
