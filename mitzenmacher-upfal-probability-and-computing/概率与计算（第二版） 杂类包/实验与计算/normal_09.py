"""Exercises 9.7-9.9, Python 3 + Matplotlib + NumPy + SciPy.
ECDF and difference from exact CDF use all observations, including the data in tails.
Regenerates two answer figures and the joint summary table in the current folder."""
import random,math,csv
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from scipy.special import ndtr
mpl.rcParams.update({'pdf.fonttype':42,'font.family':'DejaVu Serif','mathtext.fontset':'cm',
                     'font.size':9,'axes.linewidth':.6,'text.color':'#142f41',
                     'axes.edgecolor':'#476879','path.simplify':False})
def experiment(q):
    seed=90000+q
    rng=random.Random(seed)
    xs=[]
    trials=0
    while len(xs)<200000:
        trials+=1
        u,v=rng.random(),rng.random()
        if u==0 or v==0: continue
        if q==7:
            r=math.sqrt(-2*math.log(v))
            a=2*math.pi*u
            xs.extend((r*math.cos(a),r*math.sin(a)))
        else:
            s=u*u+v*v
            if not (0<s<1): continue
            a=math.sqrt(-2*math.log(s)/s)
            xs.extend((u*a,v*a))
    x=np.sort(xs)
    y=np.arange(1,len(xs)+1)/len(xs)
    f=ndtr(x) if q==7 else 2*ndtr(x)-1
    print('9.'+str(q),'seed =',seed,'trials =',trials,'min/max =',x[0],x[-1],
          'D =',max(max(y-f),max(f-y+1/len(xs))))
    for k in range(1,5):
        p=math.erf(k/math.sqrt(2))
        n=np.count_nonzero(abs(x)<=k)
        w.writerow([q,seed,trials,k,n,len(xs)*p,math.sqrt(len(xs)*p*(1-p))])
        print(k, n, p*len(xs), math.sqrt(len(xs)*p*(1-p)))
    fig,(ax,bx)=plt.subplots(1,2,figsize=(6.25,1.94))
    left,right=((-5,5) if q==7 else (-.2,5))
    xg=np.linspace(left,right,1001)
    fg=ndtr(xg) if q==7 else np.maximum(2*ndtr(xg)-1,0)
    ax.step(np.r_[left,x,right],np.r_[0,y,1],where='post',color='#067F77',lw=1.8,
            rasterized=True,label=r'$\widehat F$')
    ax.plot(xg,fg,'--',color='#b34b2e',lw=1,label='$F$')
    ax.legend(loc='lower right',frameon=False,fontsize=9,handlelength=2)
    ax.set(ylim=(-.04,1.04),yticks=[0,.25,.5,.75,1])
    # Show the right limits of the discrepancy at each observation.
    bx.axhline(0,color='#b34b2e',lw=.7)
    bx.plot(x,1000*(y-f),color='#167673',lw=.45,rasterized=True)
    bx.set_title(r'$10^3\,(\widehat F-F)$',pad=3,fontsize=10)
    for a in ax,bx:
        a.set_xlim(left,right)
        a.spines[['top','right']].set_visible(False)
        a.grid(axis='y',color='#e0e9ec',lw=.5)
        a.tick_params(length=3,width=.6)
        a.set_xlabel('$x$',labelpad=0)
    fig.subplots_adjust(left=.075,right=.985,bottom=.22,top=.856,wspace=.25)
    fig.savefig(f'ecdf_09_0{q}.pdf',dpi=420,pad_inches=.03,bbox_inches='tight')
    plt.close(fig)
with open("counts_09.csv","w",newline='') as out:
    w=csv.writer(out)
    w.writerow(['exercise','seed','pair_trials','k','count','expected','sd'])
    experiment(7)
    experiment(8)
for rho in (.4,.6,1,-1):
    p=ndtr(.5/math.sqrt(.2225+.2*rho))
    print(rho,p,1-p,ndtr(-.5/math.sqrt(.2225-.2*rho)))
