"""Check local transitions for all short cyclic words; zero is false."""
import itertools
import collections
def words(n):
    yield from itertools.product([0,1], repeat=n)
def walls(W):
    if not W: return {}
    return {i:(W[i-1],u) for i,u in enumerate(W) if W[i-1]!=u}
def transform(W,rule):
    d=collections.defaultdict(list)
    for i,wall in walls(W).items():
        d[rule(i,wall)].append(wall)
    for pair in d.values():
        assert len(pair)==1 or len(pair)==2 and pair[0]==pair[1][::-1]
    return {i:p[0] for i,p in d.items() if len(p)==1}
def check_word(W):
    assert walls(W[1:])==transform(W,lambda i,w:max(i-1,0))
    assert walls((W[0],)+W)==transform(W,lambda i,w:i+(i>0))
    if len(W)==1: return
    for op in [min,max]:
        v=op(*W[:2])
        def rule(i,wall):
            if i==0: return 0
            if i==1: return (op(*wall)==wall[0])%(len(W)-1)
            return i-1
        assert walls((v,)+W[2:])==transform(W,rule)
def check_join(X,Y):
    x,*A=X
    y,*B=Y
    W=(x,y,*B,y,x,*A)
    # A gap numbered i is the gap immediately BEFORE letter i.
    # Old X gap 0 comes before 0, others before |Y|+2+i.
    # Old Y gap 0 comes before |Y|+1, others before 1+i.
    d={i+(len(Y)+2 if i else 0):w for i,w in walls(X).items()}
    d.update({(i+1 if i else len(Y)+1):w for i,w in walls(Y).items()})
    if x!=y:
        d[1]=(x,y);d[len(Y)+2]=(y,x)
    assert walls(W)==d,(X,Y,W,d,walls(W))
if __name__=='__main__':
    c=0;j=0
    for n in range(1,14):
        for W in words(n):
            c+=1;check_word(W)
            for i in range(1,n):
                j+=1;check_join(W[:i],W[i:])
    print(c,'single circles and',j,'pairs of circles all passed.')
