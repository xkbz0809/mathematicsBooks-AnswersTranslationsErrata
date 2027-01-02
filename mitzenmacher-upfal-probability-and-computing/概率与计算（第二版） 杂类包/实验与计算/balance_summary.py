"""Read balance_17.cpp output. Write text summaries and the unbinned histograms."""
import csv, statistics as stats
from collections import Counter,defaultdict
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.ticker import MaxNLocator
mpl.rcParams.update({'pdf.fonttype':42,'font.family':'DejaVu Serif','mathtext.fontset':'cm',
                     'font.size':9,'axes.linewidth':.6,'text.color':'#142f41',
                     'axes.edgecolor':'#476879'})
def read(name):
    with open(name,newline="") as f:yield from csv.DictReader(f)
def group(name,keys,value):
    d=defaultdict(list)
    for row in read(name):
        key=tuple(int(row[k]) for k in keys)
        assert len(d[key])==int(row['trial'])
        d[key].append(int(row[value]))
    return d
for k,v in group("peel_17_07.csv",('n','k'),'remaining').items():
    assert len(v)==200
    print('peel',k,v[:5],v.count(0),stats.mean(v))
res=group("maxima_17_10_13.csv",('n','d','split'),'max')
assert len(res)==15
for k,v in res.items():
    assert len(v)==256
    print(k,'mean %.7f var %.7f'%(stats.mean(v),stats.variance(v)),dict(sorted(Counter(v).items())))
lines=defaultdict(list)
for row in read('queues_17_11.csv'):
    key=float(row['lambda']),int(row['d'])
    assert int(row['trial'])==len(lines[key])
    assert float(row['waiting_sum'])<=float(row['found_sum'])
    assert 0<int(row['completed'])<=int(row['arrived'])
    lines[key].append(row)
for k,rows in lines.items():
    assert len(rows)==20
    def total(col):return sum(float(r[col]) for r in rows)
    print('queue',k,int(total('arrived')),int(total('completed')),
          'elapsed %.6f found %.6f waiting %.6f'%(total('elapsed_sum')/total('completed'),
          total('found_sum')/total('arrived'),total('waiting_sum')/total('arrived')),
          'between-trial sd %.6f'%stats.stdev(float(r['mean_elapsed']) for r in rows))
arcs=group('arcs_17_12.csv',('n','d'),'max')
fig,axes=plt.subplots(2,3,figsize=(6.17,3.42),sharey='row')
with open('arc_hist_17_12.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['n','d','k','observations'])
    for j,n in enumerate([1000,10000,100000]):
        for i,d in enumerate([1,2]):
            a=axes[i,j]
            v=arcs[n,d]; u=Counter(v)
            assert len(v)==256
            print('arcs',n,d,'mean',stats.mean(v),dict(sorted(u.items())))
            xs=range(min(u),max(u)+1)
            w.writerows((n,d,k,u[k]) for k in xs)
            a.bar(list(xs),[u[k] for k in xs],width=.78 if d==1 else .58,color='#087971' if d==1 else '#a94b27')
            a.set_title('$n=10^%d$'%(3+j),pad=3,fontsize=9)
            a.spines[['top','right']].set_visible(False)
            a.set_axisbelow(True)
            a.tick_params(length=2,pad=2)
            a.grid(axis='y',color='#dae5e9',lw=.6)
            a.xaxis.set_major_locator(MaxNLocator(nbins=5,integer=True))
            if d==2:a.set_xticks(list(xs))
            if j==0:a.set_ylabel('$d=%d$'%d)
            a.set_xlabel('$k$',labelpad=0)
fig.subplots_adjust(left=.09,right=.99,bottom=.115,top=.92,wspace=.16,hspace=.64)
fig.savefig("arcs_17_12.pdf",bbox_inches='tight',pad_inches=.03,metadata={'CreationDate':None})
