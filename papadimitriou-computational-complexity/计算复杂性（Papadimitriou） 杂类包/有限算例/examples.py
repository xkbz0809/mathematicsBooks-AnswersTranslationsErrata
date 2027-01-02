"""勘误中的有限算例。用标准库精确运算。脚本独立于排版程序。"""
from fractions import Fraction as F
from itertools import product, combinations
from math import ceil, isqrt
from walk16 import hitting

def bounds():
    # E272a、E274d
    assert 6*7-4*4==26 and F(26,6)==F(13,3)
    failures=[a for a in range(1,9) if pow(a,8,9)==1 and (a==1 or any(pow(a,1<<i,9)==8 for i in range(3)))]
    assert failures==[1,8]
    assert 8-len(failures)==6 and F(3*9,4)>6
    print('E272a、E274d　第二主元 13/3，n=9 的漏检底数',failures)
    # 12.3.10：特殊短串使一般多项式长度界不足
    u='00';v='1'
    def weight(z):return F(1,1<<(2*len(z)+1))
    def w1(z):return weight(z)+(int(z==u)-int(z==''))*F(1,8)
    def S(z):return {u:v,v:u}.get(z,z)
    for n in range(7):
        for bits in product('01',repeat=n):
            y=''.join(bits)
            assert 0<w1(y)<=max(1,n)**3 *weight(y)
            assert len(y)<=len(S(y))+1 and weight(S(y))<=max(1,n)**2*weight(y)
    assert w1(S(v))==F(5,32)>weight(v)==F(1,8)
    print('E298b　短串复合的质量比',w1(S(v))/weight(v))
    # E306b，逐个检查 32 个子集
    weights=(1,1,1,1,4)
    values=(1007,15,15,15,1008)
    def score(x,y):return sum(a*b for a,b in zip(x,y))
    permitted=[x for x in product((0,1),repeat=5) if score(x,weights)<=4]
    eps=F(41,1000)
    assert 2**3<eps*max(values)/5<2**4
    for b in (3,4):
        v=tuple(x>>b<<b for x in values)
        val=max(score(x,v) for x in permitted)
        winners=[x for x in permitted if score(x,v)==val]
        assert len(winners)==1
        orig=score(winners[0],values)
        best=max(score(x,values) for x in permitted)
        err=F(best-orig,best)
        assert best==1052 and ((err<=eps)==(b==3))
        print('E306b　舍去',b,'位，原价',orig,'相对误差',err)
    # E315b，两个蕴涵圈及朴素多数解码
    def original(x,y):
        return int(x)*2+int(not x)+2*int(not x or y)
    def new(x):
        a,b,c,d,e,f,g=x
        rings=((0,1,2,3,4),(5,6))
        y=sum([a,b,1-c,(1-d) or f,(1-e) or g])
        return y+sum((not x[j]) or x[cyc[(i+1)%len(cyc)]] for cyc in rings for i,j in enumerate(cyc))
    z=(1,1,0,0,0,1,1)
    assert max(original(x,y)for x,y in product([0,1],repeat=2))==4
    assert new(z)==max(new(x)for x in product([0,1],repeat=7))==11
    assert original(sum(z[:5])>2,sum(z[5:])>1)==3
    print('E315b　目标最优 11，解码得分 3，原最优 4')
    # E403c，直接解首达时间的 47 个非平凡方程
    n=48
    g=[{i} for i in range(n)]
    for u,v in list(combinations(range(16),2))+[(0,16)]+[(u,u+1)for u in range(16,47)]:
        g[u].add(v);g[v].add(u)
    total=sum(map(len,g))
    assert total==352
    target=hitting([sorted(a)for a in g],47)[0]
    assert target==9712>48*((total+n)//2)==9600
    print('E403c　由格局方程求得期望',target)
    # 7.4.17 ：检验在任意预备时间的钟相位校正，以及输入副本的向左回扫
    count=0
    for n in range(16,5000):
        for T in (n,n*n,3*n,6*n+17):
            b=isqrt(T-1)+1
            for t0 in (n+2,T+5,7*T+9):
                delay=(-t0)%b
                start=t0+3*b+delay
                assert start%b==0
                pos=n+1
                if pos>=b:
                    wait=b-(pos%b)-1
                    for boundary in (b,pos//b*b):
                        crossing=start+wait+pos-boundary+1
                        assert crossing%b==0
                count+=1
    print('7.4.17　对齐与回扫的首末边界通过',count,'组')
if __name__=='__main__':bounds()
