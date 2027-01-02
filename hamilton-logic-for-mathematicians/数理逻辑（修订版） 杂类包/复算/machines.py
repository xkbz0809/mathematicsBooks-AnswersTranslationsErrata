"""核对第 7 章例 7.12 至 7.17 的四元组和纸带图。
用法为 python machines.py 译本源码所在目录 。不依赖第三方包。
每个输入从最左边的非空白格开始。全空白带从坐标 0 开始。
有限测试验证了指定的算例、图示和边界，不代替一般证明。
"""
import sys
if not __debug__:
    raise RuntimeError('请不要使用关闭断言的 -O 选项。')
import re
from pathlib import Path
from itertools import product
from collections import Counter

tex=(Path(sys.argv[1] if len(sys.argv)>1 else '.')/'chapters'/'ch07.tex').read_text(encoding='utf-8')
examples={int(n):s for n,s in re.findall(r'\\begin\{example\}\\label\{n:7\.(\d+)\}(.*?)\\end\{example\}',tex,re.S) if 12<=int(n)<=17}
assert list(examples)==list(range(12,18))
table={}; tapes={}; num=Counter()
for n,s in examples.items():
    tab={}; tpl=s.split(r'\enote')[0]
    for i,x,y,j in re.findall(r'q_\{?([0-9]+)\}?\\,([ABXY01])\\,([ABXY01LR])\\,q_\{?([0-9]+)\}?',tpl.replace('\\mathrm ','')):
        k=(int(i),x)
        if k in tab:
            assert n==16 and k==(5,'X') and tab[k]==(y,int(j))
            continue
        tab[k]=(y,int(j))
    table[n]=tab
    ts=[(data.replace(',',''),int(head)-1 if head else None,int(q) if q else None) for data,head,q in re.findall(r'\\bseventwotape(?:\[\\ldots\])?\{([01ABXY,]+)\}\{(\d*)\}\{(\d*)\}',s)]
    tapes[n]=ts
    print(f'7.{n}: {len(tab)} quadruples, {len(ts)} diagrams')
assert [len(u) for u in table.values()]==[2,4,4,4,26,22]
assert [len(t) for t in tapes.values()]==[4,10,0,0,25,2]
assert sum(len(t) for t in tapes.values())==41

def run(n,src,trace=False,custom=None):
    num[n]+=1
    tab=table[n] if custom is None else custom
    tape={i:c for i,c in enumerate(src) if c!='B'}
    state=0; pos=min(tape,default=0); frames=[]
    for step in range(100000):
        if trace: frames.append((state,pos,tape.copy()))
        rd=tape.get(pos,'B')
        if (state,rd) not in tab:
            if trace: return frames
            return state,pos,''.join(tape.get(i,'B') for i in range(min(tape,default=0),max(tape,default=-1)+1)),step
        action,state=tab[state,rd]
        if action=='L': pos-=1
        elif action=='R': pos+=1
        elif action=='B': tape.pop(pos,None)
        else: tape[pos]=action
    raise RuntimeError(f'Too many steps with input {src}')

def diagram(d,origin):
    symbols,head,q=d
    return q,head-origin,{i-origin:c for i,c in enumerate(symbols) if c!='B'}

a=run(12,'11111',True)
assert [a[0],a[1],a[2],a[-1]]==[diagram(t,2) for t in tapes[12]]
a=run(13,'111111',True)
assert a==[diagram(t,2) for t in tapes[13][:7]]
a=run(13,'11111',True)
assert a[-3:]==[diagram(t,2) for t in tapes[13][7:]]
a=run(16,'01',True)
assert tapes[16][0]==('01',None,None)
assert a==[diagram(t,1) for t in tapes[16][1:]]
print(f'7.16: all {len(a)} tape diagrams agree, {len(a)-1} steps')
a=run(17,'11B111',True)
assert tapes[17][0]==('B11B111B',None,None)
assert a[-1]==diagram(tapes[17][1],-6)
print(f'7.17: 2 x 3 stops after {len(a)-1} steps, final state/head/tape {a[-1]}')
old=table[17].copy();old[5,'q']=old.pop((5,'1'))
broken=run(17,'11B111',True,old)
assert broken[-1][0]==5 and broken[-1][2][broken[-1][1]]=='1'
print(f'7.17: uncorrected table stops after {len(broken)-1} steps, final state/head/tape {broken[-1]}')
for n in range(201):
    unit='1'*n
    assert run(12,unit)==(0,n,'',2*n)
    assert run(13,unit)==((2,n+1,unit+'B1',n+2) if n%2 else (0,n,unit,n))
for n in range(10):
    for digits in product('01',repeat=n):
        src=''.join(digits)
        assert run(14,src)[2]==src.translate(str.maketrans('01','YX'))
        assert run(16,src)[:3]==(6,-1,src+'B'+src if n else '')
augmented=dict(table[15]);augmented[0,'A']=('B',2)
for m,n in product(range(51),repeat=2):
    src='1'*m+'A'+'1'*n
    assert run(15,src)[2]==('1'*(m+n) if m else 'A'+'1'*n)
    assert run(15,src,custom=augmented)[2]=='1'*(m+n)
for m,n in product(range(18),repeat=2):
    src='1'*m+'B'+'1'*n
    q,pos,out,_=run(17,src)
    assert q==9 and out=='1'*(m*n)
    if m>0 and n>0: assert pos==m+n+1
print('Per-example simulation counts',dict(sorted(num.items())),'total',sum(num.values()))
assert sum(num.values())==7980
print('所有指定测试通过。')
