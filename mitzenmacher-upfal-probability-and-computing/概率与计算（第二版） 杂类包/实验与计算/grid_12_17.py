"""12.17. Python 3.10+. No external packages.
python3 grid_12_17.py sample 0.01
python3 grid_12_17.py count 0.1 0.001 --seed 1217001
python3 grid_12_17.py plan 0.1 1e-308
python3 grid_12_17.py check
"""
import argparse, csv, math, random, decimal
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).parent
Q=10

def adj(n,width=10):
    g=[[] for _ in range(n)]
    for i in range(n):
        for j in ([i-width] if i>=width else [])+([i-1] if i%width else []):
            g[i].append(j)
            g[j].append(i)
    return g

def initial(n,width=10):
    return [(i%width+i//width)%2 for i in range(n)]

def proper(g,col):
    return all(col[i]!=col[j] for i,row in enumerate(g) for j in row)

def log_steps(scale,x):
    """Conservative ceiling of scale*ln(x) for a positive rational scale, x>1."""
    scale,x=F(scale),F(x)
    assert scale>0 and x>1
    # Decimal.ln is rounded to the nearest. Use adjacent representable
    # numbers as endpoints, then form the difference and product exactly.
    # Increase precision if the enclosure straddles an integer.
    D=decimal.Decimal
    with decimal.localcontext() as ctx:
        ctx.prec=48
        while True:
            u=D(x.numerator).ln()
            v=D(x.denominator).ln()
            # ln(1) is exactly zero. Avoid constructing a subnormal bound.
            lo=scale*(F(u.next_minus())-(F(v.next_plus()) if v else 0))
            hi=scale*(F(u.next_plus())-(F(v.next_minus()) if v else 0))
            if math.ceil(lo)==math.ceil(hi) or hi-lo<F(1,10**32):
                return math.ceil(hi)
            ctx.prec*=2

def schedule(g,eta):
    eta=F(eta)
    if eta<=0:
        raise ValueError("抽样精度必须为正")
    if eta>=1:
        return 0,0
    n=len(g)
    degree=max(map(len,g))
    steps=log_steps(F(n*Q,Q-2*degree),2*n/eta)
    ratio=2*steps/eta
    # The minimal r with 2**r >= a/b, including exact powers of two.
    limit=((ratio.numerator-1)//ratio.denominator).bit_length()
    return steps,limit

def sample(g,eta,rng,width=10):
    """With independent unbiased bits, total variation at most eta."""
    n=len(g)
    steps,limit=schedule(g,eta)
    col=initial(n,width)
    size=Q*n
    bits=(size-1).bit_length()
    get=rng.getrandbits
    for t in range(steps):
        for _ in range(limit):
            z=get(bits)
            if z<size:
                break
        else:
            return initial(n,width),t,1
        i,c=divmod(z,Q)
        for j in g[i]:
            if col[j]==c: break
        else:
            col[i]=c
    assert proper(g,col)
    return col,steps,0

def conditional(g,col,width=10):
    # Next vertex has two neighbors in the prefix: up and left.
    n=len(g)
    assert n>=width and n%width!=0
    up=n-width
    forbidden={col[j] for j in g[up]}
    assert len(forbidden)<=3
    return F(0) if col[n-1] in forbidden else F(1,Q-len(forbidden))

def count_plan(eps,delta,k=81):
    eps,delta=F(eps),F(delta)
    if not (0<eps<1 and 0<delta<1):
        raise ValueError("计数参数应在 (0,1) 内")
    h=2*eps/3
    a2=2*56*55*eps/(3*k)
    m1=log_steps(k/(2*56**2*h**2),6/delta)
    m2=0 if a2>=1 else log_steps(1/(2*a2),6*k/delta)
    m=max(1,m1,m2)
    eta=delta/(3*k*m)
    return m1,m2,m,eta

def show_plan(eps,delta,k):
    m1,m2,m,eta=count_plan(eps,delta,k)
    # The short decimal is for display only.
    D=decimal.Decimal
    with decimal.localcontext() as ctx:
        ctx.prec=36
        ctx.Emin=decimal.MIN_EMIN
        approx=format(D(eta.numerator)/D(eta.denominator),'.16g')
    if 'e' in approx:
        mant,exp=approx.split('e')
        approx=f"{mant}e{int(exp):+03d}"
    print(f"m1={D(m1)}, m2={D(m2)}, m={D(m)}, eta={approx}")
    return m,eta

def count(eps,delta,rng,path):
    k=81
    m,eta=show_plan(eps,delta,k)
    value=F(10*9**18)
    calls=total=aborts=0
    with path.open('w',newline='',encoding='utf-8') as f:
        wr=csv.writer(f)
        wr.writerow(['prefix','trial','planned','steps','capped','conditional','proper_coloring_0_to_9'])
        for n in range(11,100):
            if n%10==0: continue
            g=adj(n)
            t,limit=schedule(g,eta)
            s=F(0)
            for r in range(1,m+1):
                c,actual,flag=sample(g,eta,rng)
                z=conditional(g,c)
                wr.writerow([n,r,t,actual,flag,str(z),''.join(map(str,c))])
                calls+=1
                s+=z
                total+=actual
                aborts+=flag
            value*=8+s/m
    assert calls==k*m
    print(f"calls={calls}, steps={total}, caps={aborts}")
    decimal.getcontext().prec=35
    print("estimate =",decimal.Decimal(value.numerator)/decimal.Decimal(value.denominator))
    print("exact ratio =",value)

def check(path):
    # Enumerate the 3- and 4-vertex prefixes of the 2 by 2 grid.
    import itertools
    def enum(n):
        g=adj(n,2)
        return [c for c in itertools.product(range(Q),repeat=n) if proper(g,c)]
    old,new=enum(3),enum(4)
    total=sum((8+conditional(adj(3,2),c,2) for c in old),F(0))
    assert total==len(new)
    print("2x2:",len(old),len(new),total)
    rows=list(csv.DictReader(path.open(encoding='utf-8')))
    for row in rows:
        g=adj(int(row['prefix']))
        c=list(map(int,row['proper_coloring_0_to_9']))
        assert len(c)==len(g) and proper(g,c)
        assert F(row['conditional'])==conditional(g,c)
    print('verified records =',len(rows))

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('mode',choices=('sample','count','check','plan'))
    ap.add_argument('eps',nargs='?',default='0.1')
    ap.add_argument('delta',nargs='?',default='0.001')
    ap.add_argument('--seed',type=int,help='重现实验用 1217001，省略则从系统取随机位')
    ap.add_argument('--output',type=Path,help='count 的写入文件或 check 的读取文件')
    args=ap.parse_args()
    rng=random.SystemRandom() if args.seed is None else random.Random(args.seed)
    seed='system' if args.seed is None else args.seed
    if args.mode=='sample':
        c,t,flag=sample(adj(100),args.eps,rng)
        print('seed',seed,'steps',t,'cap',flag)
        for r in range(10): print(*[x+1 for x in c[10*r:10*r+10]])
    elif args.mode=='count':
        print('seed',seed,'eps',args.eps,'delta',args.delta)
        count(args.eps,args.delta,rng,args.output or Path("grid_12_17_run.csv"))
    elif args.mode=='plan':
        m,eta=show_plan(args.eps,args.delta,81)
        plans=[schedule(adj(n),eta) for n in range(11,100) if n%10]
        print('calls',decimal.Decimal(81*m),'planned steps',
              decimal.Decimal(m*sum(t for t,_ in plans)),
              'max retries per step',max(b for _,b in plans))
    else:
        check(args.output or ROOT/'grid_12_17.csv')
