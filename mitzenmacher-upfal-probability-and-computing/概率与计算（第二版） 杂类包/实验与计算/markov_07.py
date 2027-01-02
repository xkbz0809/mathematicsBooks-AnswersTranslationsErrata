"""第7章数值题。仅使用 Python 标准库。所有判断及递推均作精确运算。"""
from fractions import Fraction as F
from decimal import Decimal, getcontext
from math import lcm
import csv
from pathlib import Path

base = Path(__file__).resolve().parent
getcontext().prec = 30

def decimal(p):
    return Decimal(p.numerator) / Decimal(p.denominator)

def solve(A, b):
    n = len(A)
    W = [[F(x) for x in row + [y]] for row, y in zip(A, b)]
    for i in range(n):
        r = next(k for k in range(i, n) if W[k][i])
        W[i], W[r] = W[r], W[i]
        W[i] = [v / W[i][i] for v in W[i]]
        for j in range(n):
            if j != i and W[j][i]:
                W[j] = [x-W[j][i]*y for x,y in zip(W[j],W[i])]
    sol = [r[-1] for r in W]
    assert all(sum(x*y for x,y in zip(r,sol)) == t for r,t in zip(A,b))
    return sol

def ex1():
    A = [[0,3,1,6],[1,1,7,1],[1,7,1,1],[9,1,0,0]]
    M = [[A[i][j]-10*(i==j) for i in range(4)] for j in range(3)]
    pi = solve(M+[[1]*4], [0,0,0,1])
    print("7.1", pi)
    def move(v):
        return [sum(x*y for x,y in zip(v,col))/10 for col in zip(*A)]
    assert move(pi)==pi
    v,u = [F(1),F(0),F(0),F(0)], [F(1,4)]*4
    for t in range(129):
        if t<35:
            d = max(abs(x-y) for x,y in zip(v,pi))
            print(t, f"{decimal(d):.12f}")
        if t in (32,128):
            val = v[-1] if t==32 else u[-1]
            print('t=',t,val,decimal(val))
        v,u=move(v),move(u)

def rumor(n=128):
    # 每个起始人数 i 的一轮总权统一成 (n-1)^n，补上 n-i 个虚拟选择。
    D=(n-1)**n
    W=[[0]*(n+1) for _ in range(n+1)]
    for i in range(1,n+1):
        row=W[i]
        row[i]=(n-1)**(n-i)
        for c in range(i):
            for j in range(min(n,i+c+1),i-1,-1):
                row[j] = (j-1)*row[j]+(n-j+1)*row[j-1]
        assert sum(row)==D
    v=[0,1]+[0]*(n-1)
    den, k = 1,0
    with open(base/'rumor_07_23.csv','w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['round','Pr_all','threshold_reached'])
        while True:
            done=10000*v[n]>=9999*den
            prob=Decimal(v[n])/Decimal(den)
            writer.writerow([k,str(prob),int(done)])
            if k>=17: print("7.23",k,prob,done)
            if done: break
            v=[sum(v[i]*W[i][j] for i in range((j+1)//2,j+1)) for j in range(n+1)]
            den*=D
            k+=1
            assert sum(v)==den
    return k

def board():
    def step(i,y):
        z=i+y
        return i if z>36 else (z-6 if z<36 and z%6==0 else z)
    A=[[6*int(i==j) for j in range(36)] for i in range(36)]
    for i in range(36):
        for y in range(1,7):
            j=step(i,y)
            if j!=36: A[i][j]-=1
    x=solve(A,[6]*36)
    with open(base/'board_07_25.csv','w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['i','E_exact','E_decimal'])
        for i,v in enumerate(x):
            writer.writerow([i,str(v),str(decimal(v))])
    print("7.25")
    for i in range(12):
        print(" & ".join(f"{j}&{decimal(x[j]):.7f}" for j in (i,i+12,i+24))+r"\\")
    print(x[0],x[35])

if __name__=='__main__':
    ex1()
    rumor()
    board()
