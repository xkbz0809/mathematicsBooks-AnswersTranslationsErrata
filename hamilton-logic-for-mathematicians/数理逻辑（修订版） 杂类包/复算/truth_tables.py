"""从译本第 1 章的排版源码读出所有真值表，按各列公式逐格计算。
用法为 python truth_tables.py 译本源码所在目录 。不依赖第三方包。
"""
import sys
import re
from itertools import product
from pathlib import Path

if not __debug__:
    raise RuntimeError('请不要使用关闭断言的 -O 选项。')
root = Path(sys.argv[1] if len(sys.argv)>1 else '.')
tex = (root/'chapters'/'ch01.tex').read_text(encoding='utf-8')
blocks = re.findall(r'\\begin\{array\}\{[|c]+\}(.*?)\\end\{array\}',tex,re.S)
tables = []
arrows = []
for block in blocks:
    rows = []
    for line in block.split('\\\\'):
        row = re.sub(r'\s+|\\hline|\\cline\{1-9\}','',line)
        if not re.match('[TF]&',row):
            continue
        vals = row.split('&')
        if len(vals)==10 and vals[-1] in ['',r'\leftarrow']:
            arrows.append(bool(vals.pop()))
        assert all(v in ('T','F') for v in vals),row
        rows.append(tuple(v=='T' for v in vals))
    if rows:tables.append(rows)
assert len(tables)==16

def imp(x,y):
    return (not x) or y

def check(start,name,n,fun):
    actual = tables[start]
    expected = [fun(*args) for args in product([True,False],repeat=n)]
    assert len(actual)==len(expected),(name,len(actual),len(expected))
    for i,(a,e) in enumerate(zip(actual,expected),1):
        assert a==e,(name,i,a,e)
    print(f'{name}，{len(actual)} 行，{len(actual[0])} 列，通过')

check(0,'否定',1,lambda p:(p,not p))
check(1,'合取',2,lambda p,q:(p,q,p and q))
check(2,'析取',2,lambda p,q:(p,q,p or q))
check(3,'条件式',2,lambda p,q:(p,q,imp(p,q)))
check(4,'双条件式',2,lambda p,q:(p,q,p==q))
check(5,'例 1.4(a)',2,lambda p,q:(p,q,not p,(not p) or q))
check(6,'例 1.4(b)',3,lambda p,q,r:(p,q,r,q or r,imp(p,q or r)))
check(7,'合取消去',2,lambda p,q:(p,p and q,q,imp(p and q,p),p))
check(8,'德摩根律',2,lambda p,q:(not(p and q),p,p and q,q,not(p and q)==((not p) or (not q)),not p,p,(not p) or (not q),not q,q))
check(9,'例 1.19',3,lambda p,q,r:(p,q,r,(p and q and r) or (p and q and not r) or (not p and not q and not r)))
check(10,'例 1.22',3,lambda p,q,r:(not imp((not p) or q,r),not p,p,(not p) or q,q,imp((not p) or q,r),r))
check(11,'或非',2,lambda p,q:(p,q,not(p or q)))
check(12,'与非',2,lambda p,q:(p,q,not(p and q)))
check(13,'论证与条件式',2,lambda p,q:(p,q,imp(p,q)))
check(14,'例 1.29',3,lambda p,q,r:(p,imp(p,q),q,not q,q,imp(not q,r),r,r,p))
assert arrows==[row[1] and row[5] and row[7] for row in tables[14]]
assert not tables[14][-1][5]   # E006，第八行第六格
assert tables[15]==[(False,)*4]
p,q,r,s=tables[15][0]
assert ((not p) or q) and imp(p,r and s) and imp(s,q) and not (q or r)
print('例 1.30 的单行反例通过')
print(f'共核对 {len(tables)} 张表、{sum(map(len,tables))} 行、{sum(len(row) for t in tables for row in t)} 格和 {sum(arrows)} 个箭头。')
