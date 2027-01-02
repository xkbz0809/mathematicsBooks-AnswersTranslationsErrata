"""Check the small components and the TSP reduction in 13.4.8(d)."""
from itertools import product, combinations,chain
from math import e
from collections import Counter
import numpy as np
import scipy.optimize as so
from scipy.sparse import lil_matrix, csr_matrix, vstack
class nx:
 class Graph:
  def __init__(self):self.edges=[];self.adj={}
  def __len__(self):return len(self.adj)
  def __iter__(self):return iter(self.adj)
  def add_nodes_from(self,X):
   for x in X:self.adj.setdefault(x,set())
  def has_edge(self,a,b):return a in self.adj.get(b,())
  def add_edge(self,a,b):
   if self.has_edge(a,b):return
   self.adj.setdefault(a,set()).add(b);self.adj.setdefault(b,set()).add(a);self.edges.append((a,b))
  def add_edges_from(self,E):
   for a,b in E:self.add_edge(a,b)
  def degree(self,x):return len(self.adj[x])
  def number_of_edges(self):return len(self.edges)
 @staticmethod
 def comp(G,x):
  seen={x};q=[x]
  for a in q:
   for y in G.adj[a]-seen:seen.add(y);q.append(y)
  return seen
 @staticmethod
 def has_path(G,x,y):return y in nx.comp(G,x)
 @staticmethod
 def cycle_basis(G):
  # The ILP bounds every degree by 2, so cycles are connected components.
  S=set(G);out=[]
  while S:
   C=nx.comp(G,next(iter(S)));S-=C
   if all(G.degree(x)==2 for x in C):out.append(C)
  return out
import random
random.seed(122923)
assert e*(10*e)**.8/2**6.2 > .5
assert e*(10**.1*(10/9)**.9)**8/2**6.2 < .5
def graph(clauses):
 G=nx.Graph()
 occ={}; var={}; cports=[]; split=[]
 def forced(a,b):
  j=len(split);p=('d',j,0);q=('d',j,1);split.append((a,p,q,b))
  G.add_edges_from([(a,p),(p,q),(q,b)])
 for j,c in enumerate(clauses):
  items=[]
  for l,x in enumerate(c):
   a,b,c1,d=((j,l,q) for q in 'abcd');items.append((c1,d))
   occ.setdefault(x,[]).append((a,b))
   G.add_edges_from([(a,b),(a,c1),(b,d),(c1,d)])
  for k,(_,d) in enumerate(items):forced(d,items[(k+1)%len(items)][0])
  cports.append(items)
 start='s'
 for i in sorted({abs(q)for q in occ}):
  u,v=('x',i,0),('x',i,1); forced(start,u);start=v;var[i]={}
  for x in [i,-i]:
   r=u;legs=[]
   for a,b in occ.get(x,[]):G.add_edge(r,a);legs.append((r,a));r=b
   G.add_edge(r,v);legs.append((r,v));var[i][x]=legs
 forced(start,'t')
 return G,var
def sat(clauses):
 k=max(abs(v)for c in clauses for v in c)
 return min(sum(not any((z>0)==a[abs(z)-1]for z in c)for c in clauses)for a in product([0,1],repeat=k))
def pathcover(G):
 # integer program on unit edges with lazy subtour cuts
 nodes=list(G);idx={v:i for i,v in enumerate(nodes)};n=len(nodes)
 E=list(G.edges);m=len(E);A=lil_matrix((n,m))
 for i,(a,b) in enumerate(E):A[idx[a],i]=1;A[idx[b],i]=1
 A=A.tocsr();cap=[2]*n
 for j in range(500):
  r=so.milp(-np.ones(m),integrality=1,bounds=so.Bounds(0,1),constraints=so.LinearConstraint(A,-np.inf,cap))
  assert r.success
  H=nx.Graph();H.add_nodes_from(G);H.add_edges_from(ed for ed,k in zip(E,r.x)if k>.5)
  cycles=nx.cycle_basis(H)
  if not cycles:return n-int(round(-r.fun)),H
  for cy in cycles:
   sub=set(cy)
   row=csr_matrix([[1 if u in sub and v in sub else 0 for u,v in E]])
   A=vstack([A,row]);cap.append(len(cy)-1)
 raise RuntimeError()
def check(clauses):
 G,var=graph(clauses)
 u=sat(clauses)
 assert max(Counter(abs(v)for c in clauses for v in c).values())<=3
 k,H=pathcover(G)
 assert k==u+1,(clauses,k,u)
 def verify(F):
  t={}
  for i,legs in var.items():
   y,z=[sum(1 for l in range(len(B)-1) if F.has_edge(*B[l])or F.has_edge(*B[l+1])) for B in legs.values()]
   t[i]=y>=z
  miss=sum(not any((z>0)==t[abs(z)]for z in c)for c in clauses)
  assert 1+miss<=len(G)-F.number_of_edges()
 verify(H)
 for _ in range(50):
  E=list(G.edges);random.shuffle(E)
  F=nx.Graph();F.add_nodes_from(G)
  for a,b in E:
   if F.degree(a)<2 and F.degree(b)<2 and not nx.has_path(F,a,b):F.add_edge(a,b)
  verify(F)
 print(clauses,'n',len(G),'opt2',k,'lost',u,flush=True)
for f in [[(1,)],[(1,),(-1,)],[(1,),(-1,),(1,)],[(1,1),(-1,)],[(1,2),(-1,),(-2,)],[(1,2),(-1,-2),(1,),(-2,)],[(1,2,3),(-1,),(-2,),(-3,)],[(1,2),(-1,-2),(3,),(-3,),(4,),(-4,)]]:check(f)
for _ in range(8):
 n=random.randint(2,5);items=[i*random.choice([-1,1])for i in range(1,n+1)for _ in range(3)];random.shuffle(items)
 c=[]
 while items:
  k=random.randint(1,3);c.append(tuple(items[:k]));items=items[k:]
 check(c)
print('all exact path-cover optima and decoder bounds passed')
