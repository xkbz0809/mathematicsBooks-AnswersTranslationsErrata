"""Finite sanity checks for the coefficient and counterexample arguments."""
from itertools import combinations
from random import Random


def mobius(vals):
    result = list(vals)
    for b in range((len(vals) - 1).bit_length()):
        z = 1 << b
        for x in range(len(vals)):
            if x & z:
                result[x] -= result[x ^ z]
    return result


def check_objective(q, vals):
    n = (len(vals)-1).bit_length()
    coef = mobius(vals)
    assert all(t == 0 for i,t in enumerate(coef) if i.bit_count() > q)
    if n >= q:
        assert sum(map(abs,coef)) * 3 ** (n-q) <= sum(
            (2 ** (n-i.bit_count()))*v for i,v in enumerate(vals))
    assert sum(map(abs,coef)) <= 3 ** q * max(vals)
    loss = [max(vals)-v for v in vals]
    if any(loss):
        assert sum(bool(t) for t in loss) * 2 ** q >= len(vals)
    pos = [(i,abs(t),t>0) for i,t in enumerate(coef) if i!=0 and t]
    score = [sum(w for i,w,b in pos if ((i & y)==i)==b) for y in range(len(vals))]
    assert max(score) <= 3 ** q * max(vals)
    assert [max(score)-s for s in score] == loss


def main():
    for q in range(1,5):
        n = q
        for mask in range(1 << (1 << n)):
            vals = [(mask >> i) & 1 for i in range(1 << n)]
            check_objective(q, vals)
        print("all local functions",q, 1 << (1 << n))
    random = Random(13414)
    for q in range(1,5):
        n = q+2
        for _ in range(100):
            tests = [(random.choice(list(combinations(range(n),q))),
                      random.randrange(1 << (1 << q))) for _ in range(random.randrange(40))]
            vals = [sum((fun >> sum(((y>>i)&1)<<j for j,i in enumerate(scope)))&1
                        for scope,fun in tests) for y in range(1 << n)]
            check_objective(q,vals)
    print('mixed tests 400')
    for n in range(2,16):
        orig = [1 + int(y != 0) for y in range(1 << n)]
        targ = [1 + ((y >> 1) & 1) for y in range(1 << n)]
        assert max(orig) == max(targ) == 2
        assert all(a>=b for a,b in zip(orig,targ))
        assert sum(((-1)**y.bit_count())*v for y,v in enumerate(orig))==-1
        assert sum(((-1)**y.bit_count())*v for y,v in enumerate(targ))==0
    print('identity decoding and parity for n=2..15')


if __name__ == '__main__':
    main()
