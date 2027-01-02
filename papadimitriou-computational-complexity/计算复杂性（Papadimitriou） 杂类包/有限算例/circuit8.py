"""习题 8.4.7(b) 的独立小例核算。已给出外平面次序，绝不据此断言一般情形。"""
import random, itertools, collections, math
# Python 存储图及其局部状态，仅作结果比对。空间证明见题解。
def verify(n,parents,ops,goal):
    def gate(i,a,b):
        t=ops[i]
        return t if type(t)==int else a if t=='buf' else a & b if t=='and' else a | b
    def allowed(i):
        for s in range(8):
            _,a,b=s&1,s>>1&1,s>>2&1
            if gate(i,a,b)!=s&1 or (i==goal and s%2==0):continue
            if len(parents[i])==0 and s>1:continue
            if len(parents[i])==1 and s>3:continue
            yield s
    states=[tuple(allowed(i)) for i in range(n)]
    def check(i,j,a,b):
        for u,v,x,y in ((i,j,a,b),(j,i,b,a)):
            if u in parents[v]:
                if (x&1)!=(y>>(1+parents[v].index(u)))&1:return False
        return True
    def split(i,j):
        k=i+1
        for v in range(i+1,j):
            if i in parents[v] or v in parents[i]:k=v
        left,right=(i,k),(k,j)
        return (left,right) if k-i>=j-k else (right,left)
    def leaf(i,j):
        return {(a,b) for a in states[i] for b in states[j] if check(i,j,a,b)}
    def merge(i,j,L,R):
        return {(a,b) for a,c in L for d,b in R if c==d and check(i,j,a,b)}
    def parent(i,j):
        l,r=0,n-1
        while True:
            big,small=split(l,r)
            if (i,j)==big:return l,r,False
            if (i,j)==small:return l,r,True
            if big[0]<=i and j<=big[1]:l,r=big
            else:l,r=small
    if n==1:return bool(states[0])
    i,j=0,n-1;stage=0;stack=[];count=0
    while True:
        if stage==0:
            if i+1<j:
                i,j=split(i,j)[0];continue
            table=leaf(i,j);stage=1;count+=1
        if i==0 and j==n-1:break
        l,r,done=parent(i,j)
        if done:
            if l==i:table=merge(l,r,table,stack.pop())
            else:table=merge(l,r,stack.pop(),table)
            i,j=l,r
        else:
            stack.append(table)
            assert len(stack)<=math.floor(math.log2(n-1))
            i,j=split(l,r)[1];stage=0
    assert count==n-1 and not stack
    return bool(table)

def check(n,edges,order,bits,goal):
    rank={v:i for i,v in enumerate(order)}
    parents=[[]for _ in range(n)]
    for i,j in edges:
        if rank[i]>rank[j]:i,j=j,i
        parents[j].append(i)
        if len(parents[j])>2:return 0
    ops=[(bits>>i&1) if not pp else 'buf' if len(pp)==1 else ('and' if bits>>i&1 else 'or')for i,pp in enumerate(parents)]
    a=[0]*n
    for i in order:
        p=parents[i]
        if not p:a[i]=ops[i]
        elif len(p)==1:a[i]=a[p[0]]
        elif ops[i]=='and':a[i]=all(a[v]for v in p)
        else:a[i]=any(a[v]for v in p)
    assert verify(n,parents,ops,goal)==bool(a[goal]),(n,edges,order,ops,goal)
    return 1
def all_graphs(n):
    e=list(itertools.combinations(range(n),2))
    for bits in range(1<<len(e)):
        G=[f for j,f in enumerate(e)if bits>>j&1]
        if not any(i<k<j<l for i,j in G for k,l in G):yield G
def sample():
    tests=0
    for n in range(1,5):
        for G in all_graphs(n):
            for order in itertools.permutations(range(n)):
                for b in range(1<<n):
                    for i in range(n):tests+=check(n,G,order,b,i)
    print('1 至 4 点外平面布线与各类赋值、输出位置，共核对',tests,'例')
    gen=random.Random(80407)
    count=0
    for n in range(5,75):
        for _ in range(10):
            order=gen.sample(range(n),n)
            rank={i:p for p,i in enumerate(order)}
            G=[];degree=[0]*n;L=list(range(n))
            pairs=list(zip(L,L[1:]))+[(0,n-1)]
            while len(L)>3:
                i=gen.randrange(len(L))
                pairs.append(tuple(sorted((L[i-1],L[(i+1)%len(L)]))))
                L.pop(i)
            gen.shuffle(pairs)
            for u,v in pairs:
                dest=u if rank[u]>rank[v] else v
                if degree[dest]<2 and gen.random()<0.83:
                    G.append((u,v));degree[dest]+=1
            count+=check(n,G,order,gen.getrandbits(n),gen.choice(order[-3:]))
    for n in (16,65,128):
        chain=list(zip(range(n-1),range(1,n)))
        for k in range(4):
            count+=check(n,chain+[(0,i)for i in range(2,n)],list(range(n)),gen.getrandbits(n),n-1)
            count+=check(n,chain,list(range(n)),k,n-1)
    print('5 至 128 点随机图、扇形共享与单链，共核对',count,'例')
if __name__=='__main__':sample()
