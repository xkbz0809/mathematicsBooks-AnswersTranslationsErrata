"""习题 5.21。仅用 Python 3 标准库。运行 python3 connect_05_21.py。"""
import csv, math, random
from statistics import mean, stdev
from pathlib import Path

def trial(n, seed):
    """返回连通与最后一个孤立顶点消失时的边数。单点图没有第二个时刻。"""
    if n < 2:
        raise ValueError("联合模拟要求 n >= 2。单顶点图一开始就连通。")
    rng = random.Random(seed)
    roots = list(range(n))
    sizes = [1]*n
    def find(i):
        while i != roots[i]:
            roots[i] = roots[roots[i]]
            i = roots[i]
        return i
    c = isolated = n
    first = 0
    seen = set()
    while c > 1:
        # 从所有有序的不同点对均匀抽，忽略方向，拒绝已加入图的边。
        a = rng.randrange(n)
        b = rng.randrange(n-1)
        b += b >= a
        edge = (min(a,b), max(a,b))
        if edge in seen:
            continue
        seen.add(edge)
        a,b=find(a),find(b)
        if a==b:
            continue
        isolated -= (sizes[a]==1)+(sizes[b]==1)
        if not isolated and not first:
            first=len(seen)
        if sizes[a]<sizes[b]:
            a,b=b,a
        roots[b]=a
        sizes[a]+=sizes[b]
        c-=1
    assert n-1<=len(seen)<=n*(n-1)//2 and (n+1)//2<=first<=len(seen)
    return len(seen), first

def simulate(n, repeats, out):
    x,y=[],[]
    for j in range(1, repeats+1):
        seed=20261229000000+1000*n+j
        a,b=trial(n,seed)
        out.writerow([n,j,seed,a,b,a-b])
        x.append(a)
        y.append(b)
    h=n*(math.log(n)+0.5772156649015329)/2
    print(f"{n}&{mean(x):.2f}&{stdev(x)/math.sqrt(repeats):.2f}&"
          f"{mean(y):.2f}&{h:.2f}&{sum(a==b for a,b in zip(x,y))}"+r"\\")

if __name__ == '__main__':
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['n','trial','seed','connected','no_isolates','gap'])
        for n in range(100,1001,100):
            simulate(n,100,out)
