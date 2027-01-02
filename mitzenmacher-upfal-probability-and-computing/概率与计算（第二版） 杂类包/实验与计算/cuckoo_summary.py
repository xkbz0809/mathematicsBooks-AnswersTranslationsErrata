"""Exercises 17.17 & 17.20–21: audit trial records and compare with the corrected
threshold in Theorem 17.11. Save all three raw CSV files in the working directory.
Run: python3 cuckoo_summary.py > cuckoo_summary.txt. Needs Python 3, SciPy.
"""
from collections import Counter,defaultdict
from csv import DictReader
from math import ceil, fsum, log, exp, sqrt
from statistics import mean, median, stdev
from scipy.special import gammainc
from scipy.optimize import brentq

N = 2**20
def read(name):
    with open(name, encoding='ascii', newline='') as f:
        yield from DictReader(f)
def stash():
    cnt, opt, joint = Counter(), Counter(), Counter()
    replay = {}
    audited = 0
    for j,row in enumerate(read("stash_17_17.csv")):
        x = {k:int(v) for k,v in row.items()}
        assert x['trial']==j and x['seed']==17170000000+j
        k, h = x['stash'], x['optimal_if_audited']
        assert 0<=k<=514000 and 0<=x['self_loops']<=514000
        assert x['longest_chain']<=x['cap']==200
        assert x['evictions']>=max(x['longest_chain'], k*x['cap'])
        assert k==0 or (x['longest_chain']==200 and h>=0)
        if h==-1:
            assert k==0
            h=0      # An actual placement without a stash proves optimality.
        else:
            audited+=1
        assert 0<=h<=k
        cnt[k]+=1; opt[h]+=1; joint[k,h]+=1
        if k: replay[j]=(k,h)
    n=sum(cnt.values())
    assert n==100000 and sum(opt.values())==n
    print('n =', n, 'replayed and audited =', audited)
    for label,a in (('200 evictions',cnt),('optimal',opt)):
        print(label,'histogram =', sorted(a.items()))
        print('required / 1 suffices / 2 suffice =',
              n-a[0],a[0]+a[1],a[0]+a[1]+a[2])
        print('among runs using a stash, 1 / 2 suffice =',
              a[1]/(n-a[0]),(a[1]+a[2])/(n-a[0]))
        print('mean items =', sum(k*v for k,v in a.items())/n)
    print('avoidable use =',opt[0]-cnt[0])
    more = Counter({0:cnt[0]})
    for row in read('stash_more_17_17.csv'):
        x = {k:int(v) for k,v in row.items()}
        assert x['cap']==1000
        assert replay.pop(x['trial'])==(x['stash200'],x['optimum'])
        assert x['stash1000']>=x['optimum']>=0 and x['longest_chain']<=1000
        assert x['stash1000']==0 or x['longest_chain']==1000
        more[x['stash1000']]+=1
    assert not replay and sum(more.values())==n
    print('1000 evictions histogram =',sorted(more.items()))
    print('required / 1 suffices / 2 suffice =',n-more[0],more[0]+more[1],more[0]+more[1]+more[2])
    print('joint histogram (observed,optimum) =', sorted(joint.items()))

def threshold(k,l):
    # P[Po(z)>=j] is the regularized lower incomplete gamma.
    def q(j,z): return gammainc(j,z)
    z = brentq(lambda z: z*q(l,z)/q(l+1,z)-k*l, 0.001, 2*k*l, xtol=1e-14)
    c = z/(k*q(l,z)**(k-1))
    assert abs(z*q(l,z)-l*k*q(l+1,z))<2.e-12
    # Cross-check by the finite complement sum.
    def pois(j):
        terms=[1.]
        for i in range(1,j): terms.append(terms[-1]*z/i)
        return 1.-exp(-z)*fsum(terms)
    assert abs(z/(k*pois(l)**(k-1))-c)<2.e-12
    assert abs(z*pois(l)/k/pois(l+1)-l)<2.e-12
    # This root is on the increasing branch z/Q_l(z)^(k-1).
    assert q(l,z)>(k-1)*l*(q(l,z)-q(l+1,z))
    assert 0<c/l<1
    return z,c,c/l

def walk():
    loads=defaultdict(list)
    for row in read('walk_17_20.csv'):
        x = {k:int(v) for k,v in row.items() if k!='load'}
        k,l=x['choices'],x['slots_per_bucket']
        j=x['trial']; m=x['placed']
        assert x['total_slots']==N and x['cap']==200 and 0<m<=N
        assert j==len(loads[k,l])
        assert x['seed']==17200000000+10000000*k+100000*l+j
        assert abs(m/N-float(row['load']))<=5.1e-14
        assert 0<=x['longest_success']<=x['cap']<=x['evictions']
        loads[k,l].append(m)
    assert set(loads)=={(4,1),(3,1),(6,1),(2,2),(2,4),(3,2),(4,2)}
    for (k,l), v in loads.items():
        assert len(v)==1000
        z,c,thr=threshold(k,l)
        v.sort()
        print(f'k={k} l={l} beta={z:.10f} c={c:.10f} c/l={thr:.10f}')
        print('  placed: mean={:.10f} sd={:.10f} min={:.10f} median={:.10f} max={:.10f}'.format(
            mean(v)/N, stdev(v)/N,v[0]/N, median(v)/N, v[-1]/N))
        print('  placed order stats 10/50/500/950 =',[v[t-1]/N for t in (10,50,500,950)])
        print('  failed request 1/5/50/95 pct =',[(v[t-1]+1)/N for t in (10,50,500,950)])
        if (k,l)==(4,1):
            print('  failures per 1000 at requested load:')
            for bp in (9000,9100,9200,9250,9300,9350,9400,9450,9500):
                target=(bp*N+9999)//10000
                print('   ',bp/10000,target,sum(m<target for m in v))
            print('  one-sided 95% upper limit for 0 failures =',1-0.05**(1/len(v)))

def custom_walk(name):
    """Report first failed request loads (nearest-rank quantiles) for custom runs."""
    loads = defaultdict(list)
    for row in read(name):
        x = {key:int(v) for key,v in row.items() if key!='load'}
        k,l,n,d=x['choices'],x['slots_per_bucket'],x['total_slots'],x['cap']
        index=x['trial']
        record=loads[k,l,n,d]
        if not (k>0 and l>0 and n>=l and n%l==0 and d>=0):
            raise ValueError("invalid parameters")
        if index!=len(record) or x['seed']!=17200000000+10000000*k+100000*l+index:
            raise ValueError("missing or duplicate trial, or unexpected seed")
        m=x['placed']
        if not (1<=m<=n and abs(m/n-float(row['load']))<=5.1e-14
                and 0<=x['longest_success']<=d<=x['evictions']):
            raise ValueError("inconsistent counts or loads")
        record.append(m)
    if not loads: raise ValueError("empty trial file")
    for (k,l,n,d),ms in sorted(loads.items()):
        ms.sort()
        ratios=[(ms[(p*len(ms)-1)//100]+1)/n for p in (1,5,50,95)]
        print(f"k={k} l={l} slots={n} cap={d} trials={len(ms)}")
        print(f"  mean placed load = {mean(ms)/n:.10f}")
        print("  failed request 1/5/50/95 pct =",ratios)
        if k<2 or (k,l)==(2,1):
            print("  outside the stated range of Theorem 17.11")
            continue
        # The conditional Poisson mean at z=l is below k*l in this range.
        # Starting here avoids dividing by tiny tails when l is large.
        z=brentq(lambda t:t*(gammainc(l,t)/gammainc(l+1,t))-k*l,
                 float(l),2.*k*l)
        level=z/(k*l*gammainc(l,z)**(k-1))
        print(f"  Theorem 17.11 c/l (rounded) = {level:.10f}")

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('--walk',metavar='CSV',help='summarize a custom walk_17_20 trial file')
    opt=ap.parse_args()
    if opt.walk:
        custom_walk(opt.walk)
    else:
        stash()
        walk()
