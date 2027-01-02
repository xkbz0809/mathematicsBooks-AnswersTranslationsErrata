"""Exercises 16.9–11. Python 3, NumPy and matplotlib. Runs in the output folder.
Levels in CSV are NOT binned. A row per rank, counts at all degrees and survival
counts are supplied. Zero counts are kept in the tables and omitted on log axes."""
import math, random, collections, csv, bisect, array
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
mpl.rcParams.update({'pdf.fonttype':42,'font.family':'DejaVu Serif','mathtext.fontset':'cm',
                     'font.size':9,'axes.linewidth':.6,'text.color':'#142f41',
                     'axes.edgecolor':'#476879','path.simplify':False})
N=10**6
def axes():
    fig,ab=plt.subplots(1,2,figsize=(6.25,2.24))
    for a in ab:
        a.set(xscale='log',yscale='log',ylim=(.75,1.7e6))
        a.spines[['top','right']].set_visible(False)
        a.grid(which='major',color='#e0e9ec',lw=.55)
        a.tick_params(length=3,width=.55)
        a.tick_params(which='minor',length=1.2,width=.4)
    fig.subplots_adjust(left=.076,right=.98,bottom=.22,top=.88,wspace=.26)
    return fig,ab
def finish(fig,num):
    fig.savefig('power_16_%02d.pdf'%num,dpi=450,bbox_inches='tight',pad_inches=.035,
                metadata={'CreationDate':None})
    plt.close(fig)
def typing():
    fig,ab=axes()
    for j,ax in enumerate(ab):
        rng=random.Random(160901+j)
        cuts=[(i+1)/10 for i in range(8)] if j==0 else sorted(.8*rng.random() for _ in range(7))+[.8]
        probabilities=np.diff([0.]+cuts)
        print('16.9',j+1,'seed',160901+j,'letter probabilities',probabilities.tolist())
        freq=collections.Counter()
        for _ in range(N):
            # A leading 1 followed by an octal digit for each letter.
            x=1
            while True:
                a=bisect.bisect_right(cuts,rng.random())
                if a==8:break
                x=x*8+a
            freq[x]+=1
        words=sorted(freq,key=lambda x:(-freq[x],x))
        counts=[freq[x] for x in words]
        with open('words_16_09_%d.csv'%(j+1),'w',newline='') as out:
            w=csv.writer(out)
            w.writerow(['rank','word (letters 0 through 7)','count'])
            for rank,x in enumerate(words,1):
                w.writerow([rank,format(x,'o')[1:],freq[x]])
        assert sum(counts)==N
        print('distinct',len(freq),'max length',(max(freq).bit_length()-1)//3,
              'empty',freq[1],'singletons',counts.count(1),
              'frequencies at ranks 2 9 10 73 74 585 586 1000 10000',
              [counts[q-1] for q in (2,9,10,73,74,585,586,1000,10000)])
        ax.plot(range(1,len(freq)+1),counts,lw=1.15,color='#087971',rasterized=True)
        ax.set(xlim=(.86,410000),ylim=(.79,510000),xlabel=r'$r$',
               title=r'$n_{(r)}\quad(\mathrm{%s})$'%('I' if j==0 else 'II'))
    finish(fig,9)
def attachment(d):
    seed=161000+d
    rng=random.Random(seed)
    # Each position is the endpoint of one old directed edge.
    links=array.array('I',[(v+k)%4 for v in range(4) for k in range(1,d+1)])
    for t in range(4,N):
        for _ in range(d):
            endpoint=rng.randrange(t) if rng.getrandbits(1) else links[rng.randrange(t*d)]
            links.append(endpoint)
    deg=np.bincount(links,minlength=N)
    counts=np.bincount(deg)
    surv=np.cumsum(counts[::-1])[::-1]
    assert int(np.sum(deg))==d*N and surv[0]==N
    num=10 if d==1 else 11
    print('16.'+str(num),'seed',seed,'outdegree',d,'max degree',len(counts)-1,
          'occupied levels',sum(counts>0),'counts',counts[:12],'survival',
          [(j,surv[j]) for j in (1,2,3,10,20,50,100,200,500) if j<len(surv)])
    with open('degrees_16_%02d.csv'%num,'w',newline='') as out:
        w=csv.writer(out)
        w.writerow(['indegree','count','count_at_least'])
        w.writerows((j,counts[j],surv[j]) for j in range(len(counts)))
    fig,(a,b)=axes()
    x=np.arange(1,len(counts))
    keep=counts[1:]>0
    a.scatter(x[keep],counts[1:][keep],s=4,linewidth=0,color='#087971',rasterized=True)
    b.step(x,surv[1:],where='post',lw=1.3,color='#087971',rasterized=True)
    # Leading-order degree law, not fitted values.
    xg=np.geomspace(1,len(counts)-1,200)
    for ax,ref,title in ((a,2*d*(d+1)*N/((xg+d)*(xg+d+1)*(xg+d+2)),r'$N_j$'),
                         (b,d*(d+1)*N/((xg+d)*(xg+d+1)),r'$N_{\geq k}$')):
        ax.plot(xg,ref,'--',color='#b34b2e',lw=.95)
        ax.set(xlim=(.85,1.2*len(counts)),xlabel='$j$' if ax is a else '$k$',title=title)
    finish(fig,num)
typing()
attachment(1)
attachment(3)
