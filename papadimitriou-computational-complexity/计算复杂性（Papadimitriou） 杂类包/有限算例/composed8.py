"""Test composing the small cyclic phases across arbitrary splice trees."""
from compact8 import *
def make_tree(s,start=0):
    if s==1:
        parts=[]
        m=random.randint(1,7)
        S=[0];marks=set();source=start
    else:
        q=random.randint(1,s-1)
        parts=[make_tree(q,start),make_tree(s-q,start+q)]
        m=0
        marks=set()
        S=[]
        for part in parts:
            w=part['width'];cut=part['cut']
            S.extend([m+(j-cut)%w for j in part['samples']])
            marks|={(m+(j-cut)%w,p) for j,p in part['marks'] if j!=cut}
            marks|={(m,True),(m,False)}
            m+=w
        source=None
        assert S==sorted(set(j for j,p in marks))
    chain=random_chain(m,random.randint(1,12))
    M=m
    for op in chain:
        H=M+{'D':1,'R':0}.get(op[0],-1)
        marks={(lift(j,M,op,p)%H,p) for j,p in marks} if H>1 else set()
        M=H
    cut=random.randrange(M)
    samples=sorted({j for j,p in marks}|{cut},key=lambda j:(j-cut)%M)
    if len(S)>1:
        route,loc=compile_phase(m,S,chain,stats)
    else:
        route,loc=[],None
    return dict(parts=parts,m=m,S=S,source=source,chain=chain,width=M,cut=cut,samples=samples,marks=marks,route=route,loc=loc)
def compare(tree,x):
    if tree['source']!=None:
        bit=x[tree['source']]
        word=[bit]*tree['m']
        small=[bit]
    else:
        word=[];small=[]
        for p in tree['parts']:
            w,u=compare(p,x)
            j=p['cut']
            word+=w[j:]+w[:j];small+=u
    assert small==[word[i] for i in tree['S']]
    for op in tree['chain']: word=move(op,word)
    reduced=compressed(small,tree['route'],tree['loc'],len(word))
    assert reduced==word
    stats['composition checks']+=1
    return word,[reduced[i] for i in tree['samples']]
if __name__=='__main__':
    random.seed(847)
    stats=collections.Counter()
    for s in range(1,10):
        for j in range(20):
            tree=make_tree(s)
            for x in itertools.product([0,1],repeat=s): compare(tree,x)
        print(s,stats,flush=True)
