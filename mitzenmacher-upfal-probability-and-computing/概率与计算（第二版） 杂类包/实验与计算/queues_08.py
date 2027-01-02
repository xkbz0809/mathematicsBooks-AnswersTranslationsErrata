"""第 8 章实验。用 Python 3 从本脚本所在目录运行：python3 queues_08.py > queues_08.txt"""
import csv
import math
import random
from decimal import Decimal as D, getcontext
from statistics import mean, median

def feedback():
    with open('feedback_08_25.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(('part','trial','seed','p','initial1','initial2','end1','end2','total','bin1wins'))
        for part, (a,b,p) in zip('abcd',[(51,49,2),(52,48,2),(102,98,2),(51,49,1.5)]):
            won = 0
            totals = []
            for i in range(100):
                seed = 8250000 + (ord(part)-97)*100 + i
                r = random.Random(seed)
                x,y = a,b
                while 5*max(x,y) < 3*(x+y):
                    if r.random()*(x**p+y**p) < x**p:
                        x += 1
                    else:
                        y += 1
                won += (x>y)
                totals.append(x+y)
                w.writerow((part,i+1,seed,p,a,b,x,y,x+y,int(x>y)))
            print('8.25',part,'mean, median, max, bin1 wins:',mean(totals),median(totals),max(totals),won)

def stages():
    getcontext().prec = 65
    rho = D('0.8')
    with open('stages_08_26.csv','w',encoding='utf-8',newline='') as f:
        w = csv.writer(f)
        w.writerow(('k','cutoff','mass','L','moment_check','tail_bound'))
        for k in (10,20,30,40,50):
            m = 180
            pi = [1-rho]
            for j in range(1,k*m+1):
                pi.append((rho/k)*sum(pi[-k:]))
            L = sum(((j+k-1)//k)*pj for j,pj in enumerate(pi))
            exact = rho+rho**2*(1+D(1)/k)/(2*(1-rho))
            bound = rho**(m+1)*(m+1+rho/(1-rho))
            assert 0 <= 1-sum(pi) <= rho**(m+1)
            assert 0 <= exact-L <= bound
            print('8.26',k,f'{L:.10f}', 'tail <',f'{bound:.4g}')
            w.writerow((k,k*m,sum(pi),L,exact,bound))

def queue_bank(n, t, rate, seed):
    # 逐队列递推，两组服务方式共用同一组到达时刻。
    if not isinstance(n, int) or n < 1:
        raise ValueError("队列数应为正整数")
    if not (math.isfinite(t) and t >= 0 and 0 <= rate < 1):
        raise ValueError("模拟时长须有限且非负，到达率须在 [0,1) 内")
    if t == 0 or rate == 0:
        return 0, 0, math.nan, 0, math.nan
    ar, sv = random.Random(seed), random.Random(seed+1)
    sum_e = sum_d = 0.0
    count_e = count_d = arrivals = 0
    for q in range(n):
        a = finish_e = finish_d = 0.0
        while True:
            a += -math.log1p(-ar.random())/rate
            if a > t:
                break
            arrivals += 1
            finish_e = max(a,finish_e)-math.log1p(-sv.random())
            finish_d = max(a,finish_d)+1.0
            if finish_e <= t:
                sum_e += finish_e-a
                count_e += 1
            if finish_d <= t:
                sum_d += finish_d-a
                count_d += 1
    # 两种服务在截止前完成的人数可能不同，按组单独检查空样本。
    mean_e = sum_e/count_e if count_e else math.nan
    mean_d = sum_d/count_d if count_d else math.nan
    return arrivals, count_e, mean_e, count_d, mean_d

def compare():
    n,t = 100,10000
    with open('bank_08_27.csv','w',encoding='utf-8',newline='') as f:
        w = csv.writer(f)
        w.writerow(('lambda','rep','seed_arrivals','seed_services','n','time','arrivals','count_exp','mean_exp','count_fixed','mean_fixed'))
        for i,r in enumerate((.5,.8,.9,.99)):
            data = []
            for rep in range(10):
                seed = 8270000+i*100+rep*2
                row = queue_bank(n,t,r,seed)
                data.append(row)
                w.writerow((r,rep+1,seed,seed+1,n,t,*row))
            print('8.27',r,'run 1:',*data[0], '10 runs averages:',mean(x[2] for x in data),mean(x[4] for x in data))

if __name__=='__main__':
    feedback()
    stages()
    compare()
