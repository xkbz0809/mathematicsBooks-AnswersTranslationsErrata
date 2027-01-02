"""Finite, independently solved graph instances for chapter 15."""
from random import Random
from itertools import combinations,product
from collections import Counter,defaultdict
import networkx as G
from math import prod
def circuits(n,tests=50):
    rng=Random(n)
    for t in range(tests):
        nodes={i:rng.randrange(2) for i in range(n-1,n+3)}
        avail=[i for i in nodes for _ in [0,1]]
        for v in reversed(range(n-1)):
            i=avail.pop(rng.randrange(len(avail)))
            j=avail.pop(rng.randrange(len(avail)))
            nodes[v]=(rng.choice(('AND','OR')) if v else 'OR',i,j)
            avail.extend([v]*2)
        yield nodes
def value(c):
    d={}
    for i in sorted(c,reverse=True):
        f=c[i]
        if type(f)==int:d[i]=f
        else:
            op,j,k=f
            d[i]=(d[j] & d[k]) if op=='AND' else (d[j] | d[k])
    return d
def build(c,odd=False):
    n=G.DiGraph()
    s,t='S','T';n.add_nodes_from((s,t))
    def arc(a,b,w):
        assert w>=0
        if w:n.add_edge(a,b,capacity=n.get_edge_data(a,b,{}).get('capacity',0)+w)
    inputs={i:f for i,f in c.items() if type(f)==int}
    demand=0
    if odd:
        d=Counter()
        for i,f in c.items():
            if i in inputs:continue
            op,j,k=f
            for u in j,k:arc(u,i,2**u);d[u]+=2**u
        arc(0,t,1);d[0]+=1
        for i,f in c.items():
            if i not in inputs:
                op,j,k=f;arc(i,t if op=='AND' else s,2**j+2**k-d[i])
            elif f:arc(s,i,d[i])
    else:
        used=Counter()
        for i,f in c.items():
            q=4**i
            if i in inputs:
                arc(s,(i,f),q)
                demand+=q
                continue
            op,j,k=f
            for a,b in product([0,1],repeat=2):
                v=i,a,b
                arc((j,a),v,q);arc((k,b),v,q);arc(v,t,q)
                arc(v,(i,a&b if op=='AND' else a|b),q)
            used[j]+=2*q;used[k]+=2*q
        for i in c:
            for a in [0,1]:
                if (i,a)!=(0,0):arc((i,a),t,4**i-used[i])
    M=G.maximum_flow_value(n,s,t)
    return M if odd else M-demand
def amplifier_graph(c):
    B=G.Graph()
    outgoing=defaultdict(list)
    def support(signal,gate):outgoing[signal].append(gate)
    for i,f in c.items():
        if isinstance(f,int):
            if f:support(0,i);support(0,i)
        else:
            op,j,k=f;support(j,i);support(k,i)
            if op=='OR':support(0,i)
    extras=[(i,k)for i in c if i for k in range(3)]
    def port(i,k):return ('leaf',i,2*k)
    for i in c:
        d=max(3,len(outgoing[i])+(3 if i else len(extras)))
        r=('sub',i);a=('inner',i,0);b=('inner',i,1)
        B.add_edges_from(((r,i),(a,r),(r,b)))
        # caterpillar binary tree with 2d leaves and 2d-2 internal vertices
        for j in range(1,2*d-3):B.add_edge(('inner',i,j),('inner',i,j+1))
        for j in range(2*d):
            B.add_edge(('leaf',i,j),('leaf',i,(j+1)%(2*d)))
            B.add_edge(('leaf',i,j),('inner',i,min(2*d-3,max(j-1,0))))
        for h,g in enumerate(outgoing[i]):B.add_edge(port(i,h),g)
    for h,(i,k) in enumerate(extras):
        B.add_edge(port(0,h+len(outgoing[0])),port(i,k+len(outgoing[i])))
    return B
if __name__=='__main__':
    count=test3=0
    for n in (2,3,5,8,12,15):
        for j,c in enumerate(circuits(n,90)):
            d=value(c)
            assert build(c,True)%2==d[0]
            assert build(c)==d[0]-1
            count+=1
            if j<27:
                H=amplifier_graph(c); C=G.k_core(H,k=3)
                assert bool(C)==bool(d[0]),(c,d)
                if C:
                    assert G.node_connectivity(C)>=3
                    test3+=1
    z={0:('OR',1,2),1:('AND',3,4),2:('OR',4,5),3:1,4:0,5:1}
    assert build(z,True)==9
    print('15.2/3: flow=9; parity theorem and new threshold construction agree for',count,'circuits.')
    print('15.5.17: tested 162 graph 3-cores; nonempty iff circuit accepts, all',test3,'nonempty cores are 3-connected.')
