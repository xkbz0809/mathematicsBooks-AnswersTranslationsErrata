from pathlib import Path as P
from collections import defaultdict
def get(i):
 d={};L=[]
 for line in P('ram'+str(i)).read_text().strip().splitlines():
  code,_,detail=line.partition(' | ')
  k,op,*args=code.split();arg=args[0] if args else ''
  d[k]=(op,arg);L.append((k,op,arg,detail))
 return d,L
def machine(d,inp):
 r=defaultdict(int);a=0;k='1';steps=0;keys=list(d);nxt=dict(zip(keys,keys[1:]))
 while True:
  op,v=d[k];r[0]=a;steps+=1
  if steps>5000:raise RuntimeError(k)
  if op=='HALT':return a,steps
  m=int(v.lstrip('=@')) if v else 0
  if v.startswith('@'):m=r[m]
  val=m if v.startswith('=') else r[m]
  if op=='READ':
   if m<1 or m>len(inp):raise RuntimeError(('bad address',m,k))
   a=inp[m-1]
  if op=='STORE':r[m]=a
  if op=='LOAD':a=val
  if op=='ADD':a+=val
  if op=='SUB':a-=val
  if op=='HALF':a//=2
  if op=='MPLY':a*=val
  k=v if op=='JUMP' or (op=='JPOS' and a>0) or (op=='JZERO' and a==0) else nxt[k]
def emit(i):
 d,L=get(i)
 def table(L):
  lines=[r'\begin{tabular}{@{}r@{\enskip}l@{\enskip}l@{}}',r'\toprule']
  for k,op,v,comment in L:
   if v:v='$'+v.replace('@',r'\uparrow ')+'$'
   if k[-1].isalpha():k=r'\textcolor{note}{'+k+'}'
   lines.append(k+r'. & \texttt{'+op+r'} '+v+' & '+comment.replace('图 2.7','@f2.7')+r'\\')
  lines+=[r'\bottomrule',r'\end{tabular}']
  return '\n'.join(lines)
 if i==7:return table(L)
 return r'\footnotesize'+'\n'+table(L[:30])+r'\hfill'+'\n'+table(L[30:])
if __name__=='__main__':
 multiply=get(7)[0];reach=get(8)[0]
 for a in range(128):
  for b in range(128):assert machine(multiply,(a,b))[0]==a*b
 print('16384 multiplication cases OK')
 for n in range(1,5):
  for m in range(1<<(n*n)):
   mat=[(m>>i)&1 for i in range(n*n)]
   a=machine(reach,[n]+mat)[0]
   S={0}
   for i in range(n):
    S|={j for u in S for j in range(n) if mat[u*n+j]}
   assert a==int(n-1 in S),(m,n)
  print(n,1<<(n*n),'graphs OK')
