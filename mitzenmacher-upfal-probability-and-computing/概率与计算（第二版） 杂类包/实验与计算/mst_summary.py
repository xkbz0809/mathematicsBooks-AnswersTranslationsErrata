"""读取同目录下的 MST 原始试验记录，打印答案表，并校验随机种子和小图双算法结果。"""
from collections import defaultdict
from pathlib import Path
import math, csv, statistics as st
a=defaultdict(list)
seeds=set()
with Path(__file__).with_name('mst_11_06.csv').open(encoding='utf8') as f:
    for row in csv.DictReader(f):
        n,rep,seed=(int(row[x]) for x in ['n','rep','seed'])
        w,peak,draws=map(float,[row['weight'],row['max_edge'],row['events']])
        assert seed==110600000000+10000*n+rep and seed not in seeds
        seeds.add(seed)
        assert 0<peak<=w<=(n-1)*peak and draws>=n-1
        if n<=32: assert abs(w-float(row['prim_weight']))<1e-12
        a[n].append((w,peak,draws))
assert sorted(a)==[2**k for k in range(4,19)]
print(r'\begin{tabular}{rrrrrr}\toprule')
print(r'$n$&试验次数&平均总权重&均值标准误&平均最大边权&平均抽边次数\\\midrule')
for n in a:
    w,peak,draws=map(list,zip(*a[n]))
    t=len(w)
    assert t==min(4096,max(32,4194304//n))
    print(f'{n}&{t}&{st.mean(w):.6f}&{st.stdev(w)/math.sqrt(t):.6f}&{st.mean(peak):.7f}&{st.mean(draws):.1f}'+r'\\')
print(r'\bottomrule\end{tabular}')
