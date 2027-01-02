"""读取勘误 E187 的五条四元组，独立复算指定输入。
用法为 python state_bound.py 勘误源码所在目录 。
这里只检验见证机器。排除所有两状态机器的依据是勘误中的一般证明。
"""
from pathlib import Path
import re
import sys

if not __debug__:
    raise RuntimeError('请不要使用关闭断言的 -O 选项。')
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
text=(root/'records.tex').read_text(encoding='utf-8')
record=text.split(r'\entry{E187}',1)[1].split(r'\entry{',1)[0]
quads=re.findall(r'q_(\d)\\,([1B])\\,([1BLR])\\,q_(\d)',record.replace(r'\mathrm ',''))
rules={(int(q),symbol):(action,int(t)) for q,symbol,action,t in quads}
assert len(quads)==len(rules)==5

def run(n):
    tape=set(range(n))
    state=0
    head=0
    seen=[]
    for step in range(2*n+5):
        symbol='1' if head in tape else 'B'
        cmd=rules.get((state,symbol))
        if symbol=='B':
            seen.append((state,cmd[0] if cmd else '停'))
        if cmd is None:
            return step,len(tape),seen
        action,state=cmd
        if action=='B':
            tape.discard(head)
        elif action=='1':
            tape.add(head)
        elif action=='L':
            head-=1
        elif action=='R':
            head+=1
        else:
            raise ValueError(action)
    raise AssertionError(('超过预期步数',n))

signatures=set()
for number in range(101):
    steps,answer,blank=run(number)
    assert answer==(2 if number==1 else 0)
    assert steps==(0 if number==0 else 2 if number==1 else 2+2*number)
    if number in (1,2):
        signatures.update(blank)
        print(f'输入 {number}，{steps} 步后输出 {answer}。读到空白时的（状态，操作）依次为 {blank}')
assert {action for _,action in signatures}=={'1','R','停'}
assert len({q for q,_ in signatures})==3
print('E187 五条指令和输入 0 至 100 的 101 次模拟全部通过。')
