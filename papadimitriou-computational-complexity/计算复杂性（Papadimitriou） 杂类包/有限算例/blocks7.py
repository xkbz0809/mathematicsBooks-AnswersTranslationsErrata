"""7.4.17(e) 的越界记录模拟。只对有限步的单头单串确定机作独立验算。
枚举记录时不保存全局带。普通 Python 容器用于核对结果，不用于实测理论空间。
"""
from collections import Counter
from itertools import product
from math import isqrt
import random

# 真首符在格 0。停机态 Y/N，非停机态以小写字母命名。
def original(machine,word,limit):
    cell={i:c for i,c in enumerate(word,1)}
    cell[0]='#'
    q,pos='a',0
    history=[]
    for t in range(limit):
        q,c,d=machine[q,cell.get(pos,'_')]
        cell[pos]=c
        history.append((pos,pos+d,q))
        pos+=d
        if q in 'YN':return q,t+1,history
    return None,limit,history

def replay(machine,word,T,b,u,moves,outcome):
    # 首块为 [0,u)，以后的块长度都是 b。
    def left(j):
        return 0 if j==0 else u+(j-1)*b
    def initial(pos):
        if pos==0:return '#'
        return word[pos-1] if pos<=len(word) else '_'
    j=last=0
    for d,q in moves:
        j+=d
        if j<0:return None
        last=max(last,j)
    total=0
    for part in range(last+1):
        l,h=left(part),left(part+1)
        cells=[initial(v) for v in range(l,h)]
        j=0
        for k in range(len(moves)+1):
            if part==j:
                entry='a' if k==0 else moves[k-1][1]
                pos=l if k==0 or moves[k-1][0]>0 else h-1
                q=entry
                while l<=pos<h and q not in 'YN':
                    if total==T:return None
                    q,c,d=machine[q,cells[pos-l]]
                    cells[pos-l]=c
                    total+=1
                    pos+=d
                if k==len(moves):
                    if not l<=pos<h or q!=outcome:return None
                else:
                    if l<=pos<h:return None
                    if (1 if pos==h else -1,q)!=moves[k]:return None
            if k<len(moves):j+=moves[k][0]
    return outcome,total

def test():
    rng=random.Random(70417)
    tallies=Counter()
    types=list(product((-1,1),'abYN'))
    for trial in range(160):
        M={}
        for q in 'ab':
            M[q,'#']=(rng.choice('ab'),'#',1)
            for x in '01_':
                M[q,x]=rng.choice('aaabbbYN'),rng.choice('01_'),rng.choice((-1,0,1))
        for n in range(5):
            T=(3,5,9)[(trial+n)%3];b=isqrt(T-1)+1
            w=''.join(rng.choices('01',k=n))
            value,steps,hist=original(M,w,T)
            # 真实轨迹上的每次移动只跨一组。最省的一组可被枚举。
            crossing=Counter(max(i,j)%b for i,j,q in hist if i!=j)
            assert sum(crossing.values())<=T
            assert min(crossing[j] for j in range(b))<=T//b
            tallies['trials']+=1
            tallies['halts']+=int(value is not None)
            valid=set()
            for u in range(1,b+1):
                for length in range(T//b+1):
                    for rec in product(types, repeat=length):
                        for answer in 'YN':
                            result=replay(M,w,T,b,u,rec,answer)
                            tallies['records']+=1
                            if result is not None:
                                valid.add(result)
                                tallies['pass']+=1
                                if rec and rec[-1][1] in 'YN':
                                    tallies['haltOnBoundary']+=1
            assert valid==({(value,steps)} if value else set()),(trial,w,value,steps,valid)
    assert tallies['haltOnBoundary']>0
    print('7.4.17(e) 机器与输入共',tallies['trials'],'组，限时内停机',tallies['halts'],'组')
    print('枚举',tallies['records'],'份记录，通过',tallies['pass'],'份，其中在越界步停机',tallies['haltOnBoundary'],'份。结果与整带直接模拟一致。')
if __name__=='__main__':test()
