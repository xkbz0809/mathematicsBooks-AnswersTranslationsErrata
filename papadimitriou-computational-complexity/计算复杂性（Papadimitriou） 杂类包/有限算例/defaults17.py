"""17.3.13 的缺省规则、扩张及固定约束的交叉检验。"""
from itertools import product,combinations

def pats(n): return list(product((0,1),repeat=n))

def subs(n):
    for bits in pats(n):
        yield frozenset(i for i,b in enumerate(bits) if b)

def ex(models, rules, separate=False):
    # A model is a tuple. Literals indexed from 1, with negative signs.
    def holds(model,l):
        return (model[abs(l)-1]==1) == (l>0)
    def active(current,x,y):
        if separate:
            return any(holds(m,x) for m in current) and any(holds(m,y) for m in current)
        return any(holds(m,x) and holds(m,y) for m in current)
    answers=[]
    for S in subs(len(rules)):
        current=[m for m in models if all(holds(m,rules[i][0]) for i in S)]
        if S==frozenset(i for i,(x,y) in enumerate(rules) if active(current,x,y)):
            answers.append(S)
    return answers

def triangle(models):
    arcs={(i,j) for i,j in product(range(3), repeat=2) if i!=j and
          any(m[i] and m[j] and m[3+j] for m in models)}
    return (all(any(a==i for a,b in arcs) for i in range(3))
            and not any((b,a) in arcs for a,b in arcs))

def test_graph():
    for n in range(1,4):
        counts=0
        abstract=[]
        for i in range(n):
            others=[k for k in range(n) if k!=i]
            ordered=[frozenset(others[k] for k in S) for S in subs(len(others))]
            choices=[{ordered[k] for k in T} for T in subs(len(ordered))]
            abstract.append([C for C in choices if all(not s<=t or s in C for t in C for s in ordered)])
        for rules in product(*abstract):
            fixed=[S for S in subs(n) if all((i in S)==(S-{i} in r) for i,r in enumerate(rules))]
            if n<3: assert fixed
            else:
                arcs={(i,j) for i in range(n) for j in range(n) if i!=j and {i} in rules[j]}
                cycle=all(any(a==i for a,b in arcs) for i in range(3)) and not any((b,a) in arcs for a,b in arcs)
                assert cycle==(not fixed)
            counts+=1
        print(f'checked all {counts} antitone independent systems on {n} rules')
    for fv,gv in product((s for s in subs(2) if s),repeat=2):
        models=[]
        for f,g in product(fv,gv):
            for x0,x1,x2,y0,y1,y2 in pats(6):
                if y1 and (x2 or not f):continue
                if y2 and x0:continue
                if y0 and (x1 and not g):continue
                models.append((x0,x1,x2,y0,y1,y2))
        assert models and triangle(models)==(not ex(models,[(1,4),(2,5),(3,6)]))==(1 in fv and 1 not in gv)
    print('three-rule DP reduction verified on all 9 output ranges')

def test_unary():
    lits=[1,2,-1,-2]
    N=0
    for S,L in product(subs(4),repeat=2):
        mod0=[pats(2)[i] for i in S]
        models=[u+v for u in mod0 for v in pats(3)]
        target=not any(all((m[abs(lits[i])-1]==1)==(lits[i]>0) for i in L) for m in mod0)
        # Fresh t_i occurs only in the compatibility test, so eliminating t_i amounts to testing the head twice.
        rules=[(lits[i],lits[i]) for i in L]+[(3,-4),(4,-5),(5,-3)]+[(3,-lits[i]) for i in L]
        for separate in (False,True):assert bool(ex(models,rules,separate))==target
        N+=1
    print(f'unit-refutation reduction verified on {N} cases in both semantics')

def test_qbf():
    for ff in pats(4):
        models=[]
        for x,y,t,u,p,q,r in pats(7):
            g=ff[2*x+y]
            models.append((x,1-x,t,u,p,q,r,(1-q)*(1-g),1-r,1-p))
        target=sum(ff[i]==ff[i+1]==1 for i in (0,2))
        rules=[(1,3),(2,4),(5,8),(6,9),(7,10)]
        for separate in (False,True):
            assert len(ex(models,rules,separate))==target
    print('positive disjoint QBF reduction verified on all 16 matrices in both semantics')
    mod=[(p,q) for p,q in pats(2) if not(p and q)]
    assert ex(mod,[(1,2)]) and not ex(mod,[(1,2)],True)
    print('one-rule semantics example verified')

def test_clause():
    lits=[1,2,-1,-2]
    for c in product(lits,repeat=3):
        target=sum(any((m[abs(l)-1]==1)==(l>0) for l in c) for m in pats(2))
        rules=[(l,l) for l in lits]+[(3,-4),(4,-5),(5,-3)]+list({(3,l) for l in c})
        assert len(ex(pats(5),rules))==target
        pair_rules=[(1,-2),(2,-1),(3,-4),(4,-3),(5,-6),(6,-7),(7,-5)]
        pos_rules=pair_rules+list({(5,-(2*abs(l)-(l<0))) for l in c})
        # Candidates have only positive heads. Set F contains their indices.
        def returns(F):
            return {head for head,neg in pos_rules if -neg not in F}
        possible=[{x+1 for x in s} for s in subs(7)]
        assert sum(returns(F)==F for F in possible)==target
    print('empty-background clause reductions verified on 64 ordered clauses (both direct and paired positive heads)')

def test_csp():
    e={(1,0,0),(0,1,0),(0,0,1)}
    upper=[(1,1,0),(1,0,1),(0,1,1)]
    nand={(0,0),(0,1),(1,0)}
    for S in subs(4):
        T=e|{(upper+[(0,0,0)])[i] for i in S}
        assert (1,1,1) not in T
        ok=False
        for i,j,k in ((0,1,2),(1,2,0),(2,0,1)):
            for c in (0,1,None):
                proj={(t[i],t[j]) for t in T if c==None or t[k]==c}
                if proj==nand or {(1-x,1-y) for x,y in proj}==nand:
                    ok=True
        assert ok
    print('nonaffine ternary extraction verified for all 16 tables')

if __name__=='__main__':
    test_graph()
    test_unary()
    test_qbf()
    test_clause()
    test_csp()
