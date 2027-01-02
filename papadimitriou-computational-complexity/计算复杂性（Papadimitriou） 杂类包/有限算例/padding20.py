"""习题 20.2.3 的长度检验、逐点时间反例和相邻块图分组。"""
from itertools import product,combinations,combinations_with_replacement
from math import ceil

def interval_search():
    tests=0
    # 枚举小非递减函数及每次允许的近似回答
    for vals in combinations_with_replacement(range(1,12),6):
        f=(1,)+vals
        if any(y<i for i,y in enumerate(f)):continue
        for n in range(1,7):
            for T in range(f[n],7):
                for A,B in product((1,2,3),repeat=2):
                    w=[i for i in range(n,T+1) if T<=A*f[i] and f[i]<=A*T]
                    if not w:continue
                    v=[i for i in range(n,T+1) if T<=A*f[i] and (i==n or A*f[i-1]<T)]
                    assert v==w[:1]
                    a=v[0]
                    t=(T+A-1)//A
                    pending=[(n-1,T)]
                    while pending:
                        l,h=pending.pop()
                        if h==l+1:
                            assert n<=h<=a and T<=A*B*f[h] and f[h]<=A*T
                            tests+=1
                        else:
                            m=(l+h)//2
                            if f[m]*B>=t:pending.append((l,m))
                            if f[m]<t:pending.append((m,h))
    return tests

def encoded_set(r,S):
    moves=[]
    def visit(word):
        if len(word)==r:
            moves.append('*' if word in S else '.')
        else:
            for bit in '01':
                moves.append(bit)
                visit(word+bit)
                moves.append('-')
    visit('')
    return moves+['#']

def marks(moves):
    stack=[];seen=set()
    for act in moves:
        if act in '01':stack.append(act)
        if act=='-':stack.pop()
        if act=='*':seen.add(''.join(reversed(stack)))
        if act=='#':assert not stack
    return seen

def traces():
    runs=0
    for r in range(1,5):
        words=[''.join(x) for x in product('01',repeat=r)]
        for subset in combinations(words,len(words)//2):
            P=encoded_set(r,subset)
            assert marks(P)=={w[::-1] for w in subset}
            assert 3*len(P)+r==15*2**r+r-9
            runs+=1
    return runs

def graphs():
    checked=0
    for n in range(1,10):
        for steps in product((-1,0,1),repeat=n-1):
            p=[1]
            for step in steps:p.append(p[-1]+step)
            if min(p)<0:continue
            last={}
            groups=[[],[]]
            for i,s in enumerate(p):
                for k in range(max(0,s-1),s+2):
                    if k in last and last[k]+1<i:
                        a=last[k]
                        side=p[a+1]>k+1
                        assert all((u>k+1 if side else u<k-1) for u in p[a+1:i])
                        groups[side].append((a,i))
                    last[k]=i
            for g in groups:
                for (a,c),(b,d) in combinations(g,2):
                    assert not (a<b<c<d or b<a<d<c)
            checked+=1
    return checked

def composition_tests():
    # 20.2.3 的两个增长范围。先独立求逆，再核对逐层截断。
    from bisect import bisect_right
    from functools import lru_cache
    def lam(y):
        return (y+1)*(y+1).bit_length()
    checked=0
    for d in (1,2,3,4,6,10):
        def step(y):
            inc=1
            while inc**d<(y+1).bit_length():
                inc+=1
            return (y+1)*inc
        @lru_cache(None)
        def H(j,y):
            return step(H(j-1,y)) if j else y
        def v(j,y):
            lo=0
            hi=y+1
            while hi>lo+1:
                mid=(lo+hi)//2
                if H(j-1,mid)<=y:
                    lo=mid
                else:
                    hi=mid
            return lo
        for y in range(1025):
            assert H(d,y)>=lam(y) and H(d,y+1)>H(d,y)
        for j in range(1,d+1):
            a=[H(j-1,n) for n in range(100)]
            for y in range(100):
                assert v(j,y)==max(0,bisect_right(a,y)-1)
            for n,u in enumerate(a):
                assert v(j,u)==n
        for vals in combinations_with_replacement(range(9),5):
            if any(y<i for i,y in enumerate(vals)):continue
            def g(u):
                return vals[u] if u<len(vals) else vals[-1]+u
            def clipped(j,y):
                return max(y,min(step(y),g(v(j,y))))
            for n in range(5):
                scores=[max(lam(n),g(n))]
                for j in range(1,d+1):
                    y=H(j-1,n)
                    x=clipped(j,y)
                    assert x==max(y,min(H(j,n),g(n)))
                    assert y<=x<=step(y) and x<=clipped(j,y+1)
                    scores.append(x)
                assert g(n) in scores
                checked+=1
    return checked

if __name__=='__main__':
    print('20.2.3 近似门槛搜索的终点数',interval_search())
    print('压栈指令表示的集合数',traces())
    print('三邻块分组不交叉的头位置轨迹数',graphs())
    print('两种增长范围的截断及选择',composition_tests())
