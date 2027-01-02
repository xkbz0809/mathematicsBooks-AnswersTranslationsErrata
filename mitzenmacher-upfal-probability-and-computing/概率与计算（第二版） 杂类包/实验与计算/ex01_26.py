"""习题 1.26。按等可能的终盘或落子排列精确计数。"""
from collections import Counter
from fractions import Fraction
from itertools import permutations
from math import factorial

LINES = [sum(1 << i for i in ids) for ids in
         ((0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6))]
WIN = [any(x & line == line for line in LINES) for x in range(512)]

def alternate(order):
    cells = [0, 0]
    for j, square in enumerate(order):
        cells[j % 2] |= 1 << square
        if WIN[cells[j % 2]]:
            return "XO"[j % 2], j + 1
    return "draw", 9

if __name__ == "__main__":
    a = Counter((WIN[x], WIN[511 ^ x]) for x in range(512))
    b = Counter(alternate(p) for p in permutations(range(9)))
    print("a", sorted(a.items()), Fraction(a[True, False], 512))
    print("b", sorted(b.items()))
    for winner in ["X", "O", "draw"]:
        total = sum(n for (w, _), n in b.items() if w == winner)
        print(winner, total, Fraction(total, factorial(9)))
