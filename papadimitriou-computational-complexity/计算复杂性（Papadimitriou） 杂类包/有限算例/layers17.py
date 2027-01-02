"""Independent finite checks of the three reductions in the write-up.
Bit positions denote vertices or variables, depending on context. No external packages.
"""
from functools import cache
from itertools import combinations, product
from random import Random


def bits(mask):
    while mask:
        b = mask & -mask
        yield b
        mask ^= b


def mincover(U, sets):
    if not U:
        return 0, 0
    good = {}
    for s, cost in sets:
        s &= U
        if s:
            good[s] = min(good.get(s, cost), cost)
    buckets = {b: [(s, k) for s, k in good.items() if b & s] for b in bits(U)}
    @cache
    def solve(u):
        if not u:
            return 0, 0
        rows = min((buckets[b] for b in bits(u)), key=len)
        return min(solve(u & ~s)[0]+1 for s, _ in rows), min(solve(u & ~s)[1]+k for s, k in rows)
    return solve(U)


def contains(s, t):
    return (s | t) == s


def isind(s, edges):
    return all(not contains(s, e) for e in edges)


def maximal(S):
    return [s for s in S if not any(r != s and contains(r, s) for r in S)]


def unary_graph(N):
    # V: label anchors, leaves, two flags.
    K = 2*N
    edges = [1 << u | 1 << v for u, v in combinations(range(K), 2)]
    edges += [1 << u | 1 << (u+K) for u in range(K)] + [3 << (2*K)]
    return 2*K+2, edges


def unary_checks():
    random = Random(444)
    ncases = 0
    for N in range(1, 4):
        V, edges = unary_graph(N)
        K = 2*N
        IS = [s for s in range(1 << V) if isind(s, edges)]
        MIS = maximal(IS)
        assert len(MIS) == 2*(K+1)
        assert all(m.bit_count() == K+1 for m in MIS)
        def I(T):
            return (((1 << K)-1) ^ T) << K
        def flag(w):
            return 1 << (2*K+w)
        for v in range(K):
            M = (1 << v) | I(1 << v)
            assert {s for s in MIS if s >> v & 1} == {M | flag(0), M | flag(1)}
            for T in range(1, 1 << K):
                assert contains(M, I(T)) == bool(T >> v & 1)
        for p, q in product(range(V), repeat=2):
            if p==q:
                continue
            for bp, bq in product(range(2), repeat=2):
                required, excluded = (bp << p) | (bq << q), ((1-bp) << p) | ((1-bq) << q)
                restricted = maximal([s for s in IS if contains(s, required) and not s & excluded])
                assert len(restricted) <= 3*(K+1)
                assert len({(s & ((1 << K)-1), s >> (2*K)) for s in restricted}) == len(restricted)
        W = list(range(1 << N))
        rows = [1 << v for v in range(K)]
        rows += [I(3 << (2*a)) | flag(w) for a in range(N) for w in range(2)]
        for failbits in range(1 << len(W)):
            failures = [u for u in W if failbits >> u & 1]
            rows1 = rows+[I(sum(1 << (2*i+1-(u >> i & 1)) for i in range(N))) | flag(1) for u in failures]
            cover = [(sum(1 << j for j, S in enumerate(rows1) if contains(m, S)), V-m.bit_count()) for m in MIS]
            opt, wt = mincover((1 << len(rows1))-1, cover)
            assert (opt <= 2*N) == (len(failures) < len(W))
            assert wt == (K+1)*opt
            ncases += 1
    print("Unary: all counterexample families through N=3:", ncases)


def binary_checks():
    count = 0
    for d in range(5):
        # integer code with 8*(d+1)^3 bits, ordered triples of positions
        K = 8*(d+1)**3
        mask = (1 << K)-1
        E = []
        for v in range(2 << d):
            code = 0
            for i, pos in enumerate(product(range(d+1), repeat=3)):
                pattern = sum(((v >> j) & 1) << l for l, j in enumerate(pos))
                code |= 1 << (8*i+pattern)
            E.append(code)
        for size in range(1, 4):
            for T in combinations(range(len(E)), size):
                yes, no = mask, mask
                for t in T:
                    yes &= E[t]
                    no &= ~E[t]
                members = tuple(i for i, e in enumerate(E) if contains(e, yes) and not e & no)
                assert T == members
                count += 1
    print("Binary: all subcubes spanned by <=3 words through d=4:", count)


def cube_test(n, ones):
    # Compute minimum number and literal-weight minimum by direct all cubes.
    mask = (1 << (1 << n))-1
    pos = [sum(1 << a for a in range(1 << n) if a >> i & 1) for i in range(n)]
    zero = [mask ^ b for b in pos]
    def rec(i, z, weight):
        if not z & ones:
            return
        if z & ~ones == 0:
            yield z, weight
        elif i<n:
            yield from rec(i+1, z, weight)
            yield from rec(i+1, z & pos[i], weight+1)
            yield from rec(i+1, z & zero[i], weight+1)
    # discard nonprime implicants without using graph structure
    cubes = sorted(rec(0, mask, 0), key=lambda x:x[1])
    prime = []
    for z, w in cubes:
        if not any(contains(t, z) for t,_ in prime):
            prime.append((z,w))
    return mincover(ones, prime)


def layer_test():
    rnd = Random(7212)
    count = 0
    for V, edges in [(2,[3]), (4,[3,12]), unary_graph(1), (4,[3,6,12,9])]:
        for _ in range(60):
            h = rnd.randrange(0, 2)
            nv = V+h
            m = rnd.randrange(1, min(4,10-nv))
            H = []
            for j in range(m):
                p = q = 0
                for k in range(rnd.randrange(1, 4)):
                    bit = 1 << rnd.randrange(nv)
                    if rnd.randrange(2):p |= bit
                    else:q |= bit
                H.append((p, q))
            IS = [s for s in range(1 << V) if isind(s, edges)]
            MIS = maximal(IS)
            Z = H
            def satisfied(a, j):
                p, q = Z[j]
                return contains(a, p) and not (a & q)
            # The proof requires only the points satisfying A and P on the zero layer.
            # Intersecting with A here also exercises cases without P => A.
            P = [a for a in range(1 << nv) if isind(a,edges) and not any(satisfied(a,j) for j in range(m))]
            sets = [(sum(1 << k for k,a in enumerate(P) if contains(M, a & ((1 << V)-1))),m+V-M.bit_count()) for M in MIS]
            target, cost = mincover((1 << len(P))-1,sets)
            ones = 0
            for a in range(1 << nv):
                if isind(a, edges):
                    ones |= 1 << a
                    for j in range(m):
                        if satisfied(a, j):ones |= 1 << (a | (1 << (nv+j)))
            for p, q in H:
                if p & q:
                    continue
                restricted = maximal([s for s in IS if contains(s, p & ((1 << V)-1)) and not s & q])
                for M in restricted:
                    target += 1
                    cost += m-1+(p|q).bit_count()+V-M.bit_count()-(q & ((1 << V)-1)).bit_count()
            actual = cube_test(nv+m, ones)
            assert actual == (target,cost), (V,h,m,edges,H,actual,target,cost)
            count += 1
    print("Exact layer checks on full truth tables, term and literal minima:", count)


if __name__ == '__main__':
    binary_checks()
    unary_checks()
    layer_test()
