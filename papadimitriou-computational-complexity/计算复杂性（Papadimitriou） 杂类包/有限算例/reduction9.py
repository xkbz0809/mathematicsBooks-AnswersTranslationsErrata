from itertools import product, permutations, combinations
from collections import Counter
def clause(t):
 return any(t) and not all(t)
for x,y,z in product([0,1],repeat=3):
 counts=[]
 for w in [0,1]:
  counts.append(sum([x,y,z,w,not(x and y),not(y and z),not(z and x),x or not w,y or not w,z or not w]))
 assert max(counts)==6+int(any([x,y,z]))
 assert any(all(a!=b for a,b in zip((x,y,z),p)) for p in permutations([0,1,2]))==clause([x,y,z])
for a,b,g in product([0,1],repeat=3):
 assert (clause([1-g,a,0]) and clause([1-g,b,0]) and clause([1-a,1-b,g]))==(g==a*b)
 assert (clause([1-a,g,0]) and clause([1-b,g,0]) and clause([a,b,1-g]))==(g==(a or b))
for n in (2,3,4):
 count=0
 edges=[(i,i+6) for i in range(1,5)]+[(i,i+1) for i in range(5)]+[(i+6,i+7) for i in range(5)]
 ways=set()
 for b in product([0,1],repeat=10):
  a=[x for x,y in zip(edges,[1]*4+list(b)) if y]
  degree=Counter(u for e in a for u in e)
  if any(degree[i]!=2 for i in [1,2,3,4,7,8,9,10]):continue
  parent=list(range(12))
  def root(i):return i if parent[i]==i else root(parent[i])
  for i,j in a:
   if root(i)==root(j):break
   parent[root(i)]=root(j)
  else:ways.add(tuple(j for j in (0,5,6,11) if degree[j]))
 assert ways=={(0,5),(6,11)}
 print('degree + acyclicity, local modes of 9.5:',ways)
 break
def cut(edges,side):
 return sum(side[u]!=side[v] for u,v in edges)
def naegraph(cs):
 edges=[]
 for row in cs:
  edges +=[(a,b) for a,b in combinations(row,2) if a!=b]+[(a,-a) for a in row]
 return edges
for cs in [((1,2,2),(-1,2,2)),((1,2,2),(1,-3,-3),(-1,-2,3))]:
 edges=naegraph(cs)
 vs=sorted(set(j for p in edges for j in p))
 ds=[(cut(edges,dict(zip(vs,q))),sum(q)) for q in product([0,1],repeat=len(vs))]
 best=max(ds)[0]
 sizes=sorted(set(n for v,n in ds if v==best))
 print(cs,'edges',len(edges),'opt',best,'sizes',sizes)
 assert ((best,sizes)==(8,[1,2,3]) if len(cs)==2 else best==15)
print('MAX2SAT, NAESAT and 3-colorability tables verified')
# Supplementary tests of the planar Hamiltonian, SAT and restricted-factor gadgets
from itertools import combinations_with_replacement
def valid_square(q):
 a,b,c,d,ab,bd,dc,ca=q
 return a+ab+ca==b+bd+ab==c+ca+dc==d+dc+bd==2 and c==d==1
sq={q for q in product([0,1],repeat=8) if valid_square(q)}
print('junctions',sorted(sq))
assert len(sq)==3 and sorted(q[0:2] for q in sq)==[(0,0),(1,1),(1,1)]
A=[(i,j) for j in range(3) for i in range(3)]
adj=[[i+1 for i,(x,y) in enumerate(A) if abs(x-u)+abs(y-v)==1] for (u,v) in A]
M={(1,4),(2,3),(6,9),(7,8)}
def hp(a,b):
 if len(a)==9:
  if a[-1]==b and M.issubset({tuple(sorted(pair)) for pair in zip(a,a[1:])}):yield a
 elif b not in a:
  for j in adj[a[-1]-1]:
   if j not in a:yield from hp(a+[j],b)
for i,j in combinations((1,3,9,7),2):assert len(list(hp([i],j)))>0
def enforcer(t,a,b,c,d):
 return (t or not a or d) and (t or not a or not d) and (t or a or not b) and (a or b or not c) and (b or c or d) and (b or c or not d)
assert set(q[0] for q in product([0,1],repeat=5) if enforcer(*q))=={1}
R=set()
for q in product([0,1],repeat=5):
 legs=tuple(2-q[i-1]-q[i] for i in range(5))
 if set(legs)<={0,1} and legs[4]==0 and sum(legs)>0:R.add(legs[:4])
assert R=={(1,1,0,0),(0,1,1,0),(0,0,1,1),(1,1,1,1)}
signals={(x[0],x[3],y[0],y[3]) for x,y in product(R,repeat=2) if x[1]+y[1]==x[2]+y[2]==1}
assert signals=={(1,0,0,1),(0,1,1,0)}
print('pentagon',R,'paired ports',signals)
assert [q for q in combinations_with_replacement((1,2,4,8),4) if sum(q)==15]==[(1,2,4,8)]
assert all(sum(d*j for d,j in zip((1,1,-2),q))==0 for q in [(0,0,0),(1,1,1)])
for q in product((0,1),repeat=3):assert (q[0]+q[1]-2*q[2]==0)==(len(set(q))==1)
assert [j for j in sorted(sum([[4,6,7],[1,3,8],[2,9,12],[5,10,11]],[]))]==list(range(1,13))
print('SAT bound, grid turns at clusters, packing sums and exact cover sample OK')
# 9.5.28 — all extensions of a center-colored gadget
G=[(0,1+i) for i in range(4)]+[(1+i,1+(i+1)%4) for i in range(4)]+[(1+i,5+i) for i in range(4)]+[(1+i,9+i) for i in range(4)]+[(5+i,9+i) for i in range(4)]+[(5+(i+1)%4,9+i) for i in range(4)]
possible=set()
def colour(s):
 if len(s)==13:possible.add(tuple(s[5:9]));return
 for t in range(3):
  if all(s[v if w==len(s) else w]!=t for v,w in G if max(v,w)==len(s)):
   colour(s+[t])
colour([])
assert possible=={(a,b,a,b) for a,b in product(range(3),repeat=2)}
print('planar crossover',len(possible),'terminal colorings')
# 9.5.29 (e) — exact external paths remaining in a switch
edges=['Ba','ab','bD','Bc','ce','eD','Cd','dc','cA','Cf','fa','aA','Yb','bd','dZ','We','ef','fX']
def paths(a,s=''):
 if a in 'ADXZ':yield s+a;return
 for l,r in edges:
  if l==a and r not in s: yield from paths(r,s+a)
routes={x:list(paths(x)) for x in 'BCYW'}
safe=[]
for p in routes['B']:
 for q in sum(routes.values(),[]):
  if q[-1]=='A' and not set(p)&set(q):
   rest=[r for r in routes['W']+routes['Y'] if not (set(p+q)&set(r))]
   safe.append((p,q,rest))
print('switch outcomes',safe)
assert sorted(safe)==[('BabD','CdcA',['WefX']),('BceD','CfaA',['YbdZ'])]
E=['pm','mx','xy','yq','pb','bq','pn','nq','su','uy','sb','bt','xt','yo','ox']
def walk(w,t,banned):
 if w[-1]==t:yield w;return
 for a,b in E:
  if a==w[-1] and b not in w and b not in banned:yield from walk(w+b,t,banned)
for masked in product([0,1],repeat=3):
 ban=''.join(q for q,b in zip('mon',masked) if b)
 R=any(not set(a)&set(b) for a in walk('p','q',ban) for b in walk('s','t',ban))
 assert R==(len(ban)<3),(ban,R)
print('planar OR all eight port configurations verified')
