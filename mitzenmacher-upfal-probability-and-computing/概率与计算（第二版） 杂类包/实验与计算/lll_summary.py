"""读取 lll_06_22.csv，汇总 100 个公式的修正次数。"""
import csv, statistics
from pathlib import Path
from collections import Counter

with (Path(__file__).parent/'lll_06_22.csv').open(encoding='utf-8') as stream:
    rows=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(stream)]
assert len(rows)==100==len(set(r['seed'] for r in rows))
for r in rows:
    assert r['final_false']==0
    assert r['corrections']==r['main_calls']+r['recursive_calls']
    assert r['main_calls']<=r['initial_false']
print('variable,mean,stdev,min,q25,median,q75,max')
for k in ['swaps','initial_false','main_calls','corrections','recursive_calls','max_depth']:
    data=[r[k] for r in rows]
    print(k,statistics.mean(data),statistics.stdev(data),min(data),
          *statistics.quantiles(data,n=4,method='inclusive'),max(data),sep=',')
print('decade (left endpoint),count')
for k,v in sorted(Counter(r['corrections']//10*10 for r in rows).items()):
    print(k,v,sep=',')
