"""Finite sanity checks for the explicit countermodel (the proof covers all integers)."""
import itertools
def h(y):i,k=y;return (i+2 if i>0 else 2,k)
def succ(x):return (x[0],x[1]+1)
def add(x,y):return (x[0],x[1]+y[1]) if y[0]==0 else h(y)
def mul(x,y):
 if x==(0,0) or y==(0,0):return (0,0)
 if x[0]:return h(x)
 return (int(y[0]!=0),x[1]*y[1])
def power(x,y):
 if y[0]:return (0,0)
 a=(0,1)
 for _ in range(y[1]):a=mul(a,x)
 return a
if __name__=='__main__':
 U=[(i,n) for i in [-1,0,1,2,3,4,5] for n in range(-5,6) if i or n>=0]
 z=(0,0);s=(0,1)
 for x in U:
  assert succ(x)!=z and (x==z or (x[0],x[1]-1)<x) and x<succ(x)
  assert add(x,z)==x and mul(x,z)==z and power(x,z)==s
  for y in U:
   assert (succ(x)==succ(y))==(x==y) and (not x<y or succ(x)<=y)
   assert add(x,succ(y))==succ(add(x,y)) and mul(x,succ(y))==add(mul(x,y),x)
   assert power(x,succ(y))==mul(power(x,y),x)
 for y in U:
  rem={}
  for w,r in itertools.product(U,repeat=2):
   if r<y:
    val=add(mul(y,w),r)
    assert rem.setdefault(val,r)==r
 print('Sampled elements:',len(U),'all tested recurrence and remainder pairs pass')
 print('Noncommutativity',add(z,(-1,0)),add((-1,0),z))
