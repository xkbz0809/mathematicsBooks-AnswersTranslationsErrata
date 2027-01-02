from itertools import product
from math import ceil
def simulate(x,c,t):
 a=['>']+list(x);i=0;state='s';trace=[]
 while True:
  if i>=len(a):a.append('_')
  trace.append((state,''.join(a[:i+1]),''.join(a[i+1:])))
  if state in ('yes','no','h'):return trace
  s=a[i]
  st,write,v=c(state,s)
  assert (s!='>' or (write=='>' and v==1)) and i>=0
  a[i]=write;i+=v;state=st
  assert len(trace)<=t
def shift(q,s):
 if q=='s':return ('q',s,-1) if s=='_' else (q,s,1)
 if q=='q':return ('h','>',1) if s=='>' else ('q'+s,'_',1)
 return ('s',q[1],-1)
def incr(q,s):
 if q=='s':return ('q',s,-1) if s=='_' else ('s',s,1)
 if s=='>':return ('h','>',1)
 return ('h','1',0) if s=='0' else ('q','0',-1)
def pal(q,s):
 if q=='s':
  if s=='>':return ('s','>',1)
  return ('yes','_',0) if s=='_' else ('q'+s,'>',1)
 if q in ('q0','q1'):return (q+"'",s,-1) if s=='_' else (q,s,1)
 if q in ("q0'","q1'"):
  if s=='>':return ('yes','>',1)
  return ('q','_',-1) if s==q[1] else ('no','1',0)
 return ('s',s,1) if s=='>' else ('q',s,-1)
def double(x):
 a=['>']+list(x)+['_'];b=['>']+['_']*(len(x)+1);i=j=t=0;q='s'
 while q not in ('yes','no'):
  t+=1;u,v=a[i],b[j]
  if q=='s':
   if u=='_':q='q';i-=1
   else:b[j]=u;i+=1;j+=1
  elif q=='q':
   if u=='>':q='p';i+=1;j-=1
   else:i-=1
  elif u=='_' and v=='>':q='yes'
  elif u!=v:q='no'
  else:i+=1;b[j]='_';j-=1
 return t,q
for n in range(13):
 hi=hi2=0
 for t in product('01',repeat=n):
  x=''.join(t)
  a=simulate(x,shift,4*n+3);s,w,u=a[-1];assert (w+u)[1:].rstrip('_')==('_'+x if x else '')
  a=simulate(x,incr,2*n+4);s,w,u=a[-1];assert int((w+u)[1:].rstrip('_') or '0',2)==(int(x or '0',2)+1)%(2**n)
  a=simulate(x,pal,3*(n+1)**2);s,w,u=a[-1]
  b,v=double(x);assert s==v==('yes' if x==x[::-1] else 'no')
  hi=max(hi,len(a)-1);hi2=max(hi2,b)
  if x in ['101','0010']:print(x,a)
 assert hi==(n+1)*(n+2)//2+1 and hi2==3*n+4
 print(n,hi,hi2)
