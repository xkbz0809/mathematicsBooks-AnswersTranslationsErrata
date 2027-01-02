"""13.4.8(d) 与 13.4.9(a) 的扩展核算。输入正负整数表示文字，点编号从零起。
只做有限例的独立对照，枚举和最小生成树计算均未用于代替空间证明。
"""
from itertools import product,combinations
from random import Random

def make(cnf):
    H=[]
    def vertex():
        H.append(set());return len(H)-1
    def join(a,b):
        assert a!=b and b not in H[a]
        H[a].add(b);H[b].add(a)
    def chain(a,b):
        v,w=vertex(),vertex()
        join(a,v);join(v,w);join(w,b)
    start=vertex();occ={}
    for clause in cnf:
        gadgets=[]
        for lit in clause:
            a,b,c,d=[vertex()for _ in range(4)]
            join(a,b);join(c,d);join(a,c);join(b,d)
            gadgets.append((c,d))
            occ.setdefault(lit,[]).append((a,b))
        for i,(c,d) in enumerate(gadgets):
            chain(gadgets[i-1][1],c)
    for i in sorted({abs(v) for v in occ}):
        u=vertex();v=vertex();chain(start,u)
        for k in [i,-i]:
            cur=u
            for a,b in occ.get(k,[]):
                join(cur,a);cur=b
            join(cur,v)
        start=v
    chain(start,vertex())
    return H

def recover(H):
    def follow(a,b):
        # 每条跨框或跨变量三边链有两个二度内点
        for _ in range(2):
            assert len(H[b])==2
            a,b=b,next(iter(H[b]-{a}))
        assert len(H[b])!=2
        return b
    def J(u):return {v for v in H[u] if len(H[v])==3}
    interface={v for v,N in enumerate(H) if len(N)==3 and len(J(v))==2}
    def external(v):
        linked=H[v]-J(v)
        assert len(linked)==1
        return follow(v,next(iter(linked)))
    start=next(i for i,N in enumerate(H)if len(N)==1)
    entry=external(start);seen=set();pair={};name={};num=0
    while len(H[entry])==3:
        num+=1;block={entry};todo=[entry]
        for v in todo:
            for w in J(v)-block:
                block.add(w);todo.append(w)
        assert not seen&block and len(block)<=14
        seen.update(block)
        ends=J(entry)&interface
        if not ends:
            ends={v for v in block&interface-{entry} if not J(v)&interface}
        assert len(ends)==1
        end=next(iter(ends))
        for sign,s in zip([1,-1],sorted(J(entry))):
            u,v=entry,s
            while v!=end:
                a=v
                b=next(iter(J(a)-interface-{u}))
                c=next(iter((J(a)&interface)-{entry,end}))
                d=next(iter((J(b)&interface)-{entry,end}))
                assert c in H[d] and c not in pair and d not in pair
                pair[c],pair[d]=d,c
                name[c],name[d]=sign*num,sign*num
                u,v=b,next(iter(J(b)-{a,d}))
        entry=external(end)
    assert len(H[entry])==1 and start!=entry
    assert seen=={i for i,g in enumerate(H)if len(g)==3}
    done=set();out=[]
    for i in sorted(pair):
        if i in done:continue
        v=i;row=[]
        while v not in done:
            row.append(name[v])
            done.update((v,pair[v]));v=external(pair[v])
        assert v==i and 1<=len(row)<=3
        out.append(row)
    return out

def scoretable(cnf):
    n=max(abs(lit) for c in cnf for lit in c)
    return sorted(sum(any(b[abs(l)-1]==(l>0)for l in c) for c in cnf) for b in product([0,1],repeat=n))

def test_tsp():
    rng=Random(130408)
    raw=[[(1,)],[(1,),(-1,)],[(1,1,-1)],[(1,2,3),(-1,-2,-3),(-1,),(-2,),(-3,)]]
    for i in range(1600):
        letters=[]
        for v in range(1,rng.randint(2,8)):
            letters.extend(v*rng.choice([1,-1]) for _ in range(rng.randint(1,3)))
        rng.shuffle(letters)
        c=[]
        while letters:
            n=rng.randint(1,3)
            c.append(letters[:n]);letters=letters[n:]
        raw.append(c)
    count=0
    for cnf in raw:
        h=make(cnf);a=scoretable(cnf)
        for j in range(3):
            p=rng.sample(range(len(h)),len(h));H=[None]*len(h)
            for i,g in enumerate(h):
                H[p[i]]={p[v] for v in g}
            y=recover(H)
            assert scoretable(y)==a,(cnf,y)
            count+=1
    print('13.4.8(d) 城市重编号后仅由单位边恢复公式，共',count,'例。全部赋值的得分分布一致。')

def tree_value(weight,nodes):
    # 以增长树算法独立求最小值
    S={min(nodes)};rest=nodes-S;cost=0
    while rest:
        w,x=min((weight[i][j],j)for i in S for j in rest)
        S.add(x);rest.remove(x);cost+=w
    return cost

def test_steiner():
    count=0
    for m in range(1,5):
        for k in range(4):
            n=m+1+k
            options=set(range(m+1,n));terms=set(range(m+1))
            for bits in range(1<<(m*k)):
                if bits.bit_count()>2*m:continue
                for addon in product((1,2),repeat=k*(k-1)//2):
                    w=[[2]*n for _ in range(n)]
                    for v in options:
                        w[0][v]=w[v][0]=1
                        for u in range(1,m+1):
                            w[u][v]=w[v][u]=2-(1&(bits>>((v-m-1)*m+u-1)))
                    for (u,v),val in zip(combinations(sorted(options),2),addon):
                        w[u][v]=w[v][u]=val
                    rows={i:{u for u in options if w[i][u]==1} for i in terms-{0}}
                    active=set.union(*rows.values())
                    for chosen in range(1<<k):
                        X={x for j,x in enumerate(sorted(options))if (chosen>>j)&1}
                        v=tree_value(w,X|terms)
                        h=sum(not bool(X&N)for N in rows.values())
                        assert v==m+len(X)+h
                        # 直接计作逻辑式，忽略没有单位关联的多余点
                        if X<=active:
                            score=sum(bool(X&N)for N in rows.values() if N)+len(active-X)
                            assert score==m+len(active)-(len(X)+h)
                        count+=1
    print('13.4.9(a) 单位关联数至多 2m 的一、二距离实例，按可选点集核算',count,'棵树。')
if __name__=='__main__':
    test_tsp();test_steiner()
