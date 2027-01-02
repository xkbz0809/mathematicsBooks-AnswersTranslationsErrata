"""从同目录中 5.8 的 330 次试验生成解答表。仅用 Python 3 标准库。"""
import csv, math, statistics as st
from pathlib import Path
root = Path(__file__).parent
with (root/'tree_05_08.csv').open(encoding='utf-8') as f:
    data=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]
assert len(data)==len(set(d['seed'] for d in data))==330
print(r"\begin{tabular}{rrrrrrrr}\toprule")
print(r"$n$&$N$&$\bar T_1$&$\bar T_1/(N\ln N)$&$\bar T_2$&$(N-\bar T_2)/\sqrt N$&次数&$T_3$\\\midrule")
for n in range(10,21):
    N=2**n-1
    t1,t2,t3=([d['sends'] for d in data if d['depth']==n and d['process']==k] for k in range(1,4))
    assert len(t1)==len(t2)==len(t3)==10 and set(t3)=={2**(n-1)}
    x,y=st.mean(t1),st.mean(t2)
    count=sum(t>=N-2*math.sqrt(N) for t in t2)
    print(f"{n}&{N}&{x:.1f}&{x/(N*math.log(N)):.3f}&{y:.1f}&{(N-y)/math.sqrt(N):.3f}&{count}&{t3[0]}"+r"\\")
print(r'\bottomrule\end{tabular}')
