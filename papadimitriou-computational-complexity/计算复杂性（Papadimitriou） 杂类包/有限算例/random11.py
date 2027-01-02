"""Small finite checks for Ch.11. Run from the project directory."""
from itertools import product
from math import gcd
from collections import Counter
import sympy as sp
x,y,z,w=sp.symbols("x y z w")
assert sp.Matrix([[1,3,2,5],[1,7,-2,4],[-1,-3,-2,2],[0,1,6,2]]).det()==-196
assert sp.simplify(sp.Matrix([[x,w,z],[z,x,w],[y,z,0]]).det()+(y*z*(x**2-z*w)+(z*x-w*y)*(w*x-z**2))/x)==0
print("Fig 11.1--11.2 verified")
N=[*range(2,21),561]
a=[sum(pow(i,n-1,n)==1 for i in range(1,n))for n in N]
assert a==[1,2,1,4,1,6,1,2,1,10,1,12,1,4,1,16,1,18,1,320]
print("Fermat table",list(zip(N,a)))
for a in [17,19,23,29,31,37,41,43]:
 for b in [3,5,7,11,13]:
  l=sum((i*b)//a for i in range(1,1+(a-1)//2))
  r=sum((i*a)//b for i in range(1,1+(b-1)//2))
  assert l+r==((a-1)//2)*((b-1)//2)
  assert sp.legendre_symbol(b,a)==(-1)**l
assert sp.jacobi_symbol(163,511)==-1
for n in range(3,502,2):
 if sp.isprime(n): continue
 m=n-1;k=0
 while m%2==0:m//=2;k+=1
 passes=sum(pow(a,m,n)==1 or any(pow(a,m*2**i,n)==n-1 for i in range(k))for a in range(1,n))
 assert passes*2<=n-1
print("Quadratic reciprocity, symbols, odd composite samples: OK")
# integer-only checks for 11.5.27(a)
sieve=bytearray([1])*(2**18+1);sieve[:2]=b'\0\0'
count=S=0
for i in range(2,len(sieve)):
 if sieve[i]:
  for j in range(i*i,len(sieve),i):sieve[j]=0
  count+=1;S+=(i**16).bit_length()
 assert 35*S <=896*i
 assert count*(i**16).bit_length() <= 32*i
print('π and theta finite bounds verified through',len(sieve)-1,'π =',count)
print('Chebyshev floor remainders', [r-r//2-r//3-r//5+r//30 for r in range(30)])
