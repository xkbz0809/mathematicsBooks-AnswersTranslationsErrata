"""检查原书第 7 章部分提示的有限实例及不变量。
用法为 python hint_checks.py 译本源码所在目录 。不依赖第三方包。
"""
import sys
import re
import itertools
from pathlib import Path
if not __debug__:
    raise RuntimeError('请不要使用关闭断言的 -O 选项。')
path=Path(sys.argv[1] if len(sys.argv)>1 else '.')/'chapters'/'hints.tex'
text=path.read_text(encoding='utf-8').split(r'\solchapter{7}')[1]
ans = dict(re.findall(r'\\ans\{(\d+)\}(.*?)(?=\\ans\{|\\end\{answers\})',text,re.S))
assert list(map(int,ans))==[1,2,3,4,5,6,7,9,10,11,12,15,16,17,18,19,20,22,24,26,27]
print('书末第 7 章原有提示题号核对通过。')
def groups(n):
    t=ans[str(n)].split(r'\enote')[0].replace(r'\mathrm ','').replace(r'\,',' ')
    return re.findall(r'\(q_(\d) (.) (.) q_(\d)\)', t)
def mapping(quads):
    ret={(s,x):(a,t) for s,x,a,t in quads}
    assert len(ret)==len(quads)
    return ret
def run(machine,tape,limit=12000):
    cells={i:x for i,x in enumerate(tape) if x!='B'}
    i=min(cells,default=0)
    s='0'
    for j in range(limit+1):
        x=cells.get(i,'B')
        if (s,x) not in machine:
            return j,''.join(cells.get(k,'B') for k in range(min(cells,default=0),max(cells,default=-1)+1)), s, i
        a,s=machine[s,x]
        if a=='L':i-=1
        elif a=='R':i+=1
        elif a=='B':cells.pop(i,None)
        else:cells[i]=a
    return None
def words(alphabet,length):
    return map(''.join,itertools.chain.from_iterable(itertools.product(alphabet,repeat=k) for k in range(length+1)))
m7=mapping([('0','1','B','1'),('1','B','R','0')]+groups(7))
for w in words('1B',9):
    assert run(m7,w+'M')[1:3]==('','2')
print('7: checked marked words of length 0–9.')
m9a=mapping(groups(9)[:2]);m9b=mapping(groups(9)[2:])
for m in (m9a,m9b):
    assert all((s,x) in m for s in set(i for i,x in m) for x in ('B','1'))
    assert all(run(m,w,100) is None for w in words('1B',7))
print('9: total transition maps; nontermination also tested for 100 steps on lengths 0–7.')
m10=mapping(groups(10))
assert len(m10)==13
for n in range(1,64):
    w='1'*n
    assert run(m10,w)[1:]==(w+'X'+w,'5',-1),n
print('10: verified duplicate and separator on lengths 1–63.')
t=groups(11)
assert len(t)==8 and t[2]==t[3]==t[4]
m11=mapping(t[:3]); m11p=mapping(t[:2]+t[-3:])
for n in range(128):
    w='1'*n
    out=run(m11,w,512)
    if n%2: assert out[1:3]==(w,'1')
    else: assert out is None
    assert run(m11p,w)[1]==(w if n%2 else '')
print('11: both T and T\' verified on 0–127 including zero.')
count=0
for opts in itertools.product([None,*itertools.product('1BR','01')],repeat=4):
    m={p:v for p,v in zip(itertools.product('01','B1'),opts) if v}
    for w in words('1B',4):
        p=len(w.strip('B'))
        lim=(p+2+1)*(2*2+1)
        out=run(m,w,lim*2)
        assert out is None or out[0]<=lim,(w,m,lim,out)
        count+=1
print('12: verified bound over',count,'two-state two-symbol simulations.')
def nfa(w):return re.sub('1+','1',w)
def nfb(w):return re.sub('12+','3',re.sub('32+','3',re.sub('2+','2',w)))
for alphabet,rels,nf in [('12',[('11','1')],nfa),('123',[('22','2'),('12','3')],nfb)]:
    count=0
    for w in words(alphabet,8):
        assert '11' not in nf(w) if len(alphabet)==2 else '2' not in nf(w)[1:]
        for rel in rels:
            for lhs,rhs in (rel,rel[::-1]):
                for i in range(len(w)):
                    if w.startswith(lhs,i):
                        assert nf(w)==nf(w[:i]+rhs+w[i+len(lhs):])
                        count+=1
    print('19:',count,'single rewrites checked over alphabet',alphabet)
def expv(s):
    r=[0,0,0]
    for k,inv in re.findall(r'a_(\d)(\^\{-1\})?',s):
        r[int(k)-1]+= -1 if inv else 1
    return r
for block in re.findall(r'\\begin\{align\*\}(.*?)\\end\{align\*\}',ans['20'],re.S):
    for expr in re.split(r'\\Rightarrow|\\\\',block):
        if r'\sim^*' not in expr:continue
        args=expr.split(r'\sim^*')
        assert len({tuple(expv(s)) for s in args})==1
print('20: exponent sums preserved in each displayed equivalence.')
def c(i):return '0'+'1'*i
assert c(1)+c(5)+c(2)=='01011111011'
for m in range(1,100):
    assert (c(m)+c(m+3)).replace(c(m)+c(m+2),c(m))==c(m+1)
    assert not (c(m)+c(m+3)+'0').startswith(c(m)+c(m+2)+'0')
print('22: original false match and corrected terminal zero both confirmed.')
