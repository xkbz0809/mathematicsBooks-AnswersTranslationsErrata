"""Interval check of E190, Theorem 9.11. Python 3, mpmath."""
from mpmath import iv
iv.dps = 45
x = list(map(iv.mpf, ('.8', '-.8', '-2', '0')))
a,b,c,d = map(iv.mpf, ('.1', '-1.8', '.7', '.5'))
def f(y,m,s):
    # Omit the common 1/sqrt(2 pi) from every component.
    return iv.exp(-((y-m)/s)**2/2)/s
def ell(g,a,b,c,d):
    return sum(iv.ln(g*f(y,a,c)+(1-g)*f(y,b,d)) for y in x)
p = [f(y,a,c)/(f(y,a,c)+f(y,b,d)) for y in x]
q = [1-r for r in p]
g = sum(p)/len(x)
def fit(p):
    m = sum(r*y for r,y in zip(p,x))/sum(p)
    return m,iv.sqrt(sum(r*(y-m)**2 for r,y in zip(p,x))/sum(p))
u,s = fit(p)
v,t = fit(q)
old = ell(iv.mpf('.5'),a,b,c,d)
mid = ell(g,a,b,c,d)
new = ell(g,u,v,s,t)
print('gamma, mu1, mu2, sigma1, sigma2',g,u,v,s,t,sep='\n')
print('Log likelihoods up to n/2 log(2*pi)',old,mid,new,sep='\n')
assert old < new and new < mid
