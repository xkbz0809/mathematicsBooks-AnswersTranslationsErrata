"""《伽罗瓦理论》算例与等式复算。Python 3.10+，依赖 sympy。
运行 python 数学复算.py 。使用本地符号运算和高精度数值比较，逐项打印结果。
本文件核对有限个等式和例子。一般命题的证明见各题解。
"""
from itertools import permutations,product
from math import factorial
import sympy as s

if not __debug__:
    raise RuntimeError("请去掉 -O 后运行，以免关闭核查断言。")

def check(key, a,b=0):
    if isinstance(a,s.MatrixBase):
        ok=a==b
    else:
        ok=s.cancel(s.expand(a-b))==0
    assert ok,(key,a,b)
    print('通过',key)

def reduce_mod(f,g,X):return s.rem(s.expand(f),g,X)
x,y,z,r=s.symbols('x y z r')
a,b,c,d,A,B,C,D=s.symbols('a b c d A B C D')
p,q,t,u,v,w=s.symbols('p q t u v w')
# 对称式的置换求和
def every(i,j,k):
    return sum(x**r*y**s*z**t for r,s,t in set(permutations((i,j,k))))
sig1=x+y+z;sig2=x*y+x*z+y*z;sig3=x*y*z
root_sub={b:-sig1,c:sig2,d:-sig3}
entries=[
((1,0,0),-b),((2,0,0),b*b-2*c),((3,0,0),-b**3+3*b*c-3*d),
((1,1,0),c),((2,1,0),-b*c+3*d),((3,1,0),b*b*c-2*c*c-b*d),
((2,2,0),c*c-2*b*d),((3,2,0),-b*c*c+2*b*b*d+c*d),((3,3,0),c**3-3*b*c*d+3*d*d),
((1,1,1),-d),((2,1,1),b*d),((3,1,1),-b*b*d+2*c*d),((2,2,1),-c*d),
((3,2,1),b*c*d-3*d*d),((3,3,1),-c*c*d+2*b*d*d),((2,2,2),d*d),((3,2,2),-b*d*d),
((3,3,2),c*d*d),((3,3,3),-d**3)]
for i,(ex,poly) in enumerate(entries,1):
    check('§9 牛顿公式（%s）'%i,every(*ex),poly.subs(root_sub))
P=-d**3+B*c*d**2-B**2*b*d**2+B**3*d**2-C*c**2*d+2*C*b*d**2+B*C*b*c*d-3*B*C*d**2-B**2*C*c*d-C**2*b**2*d+2*C**2*c*d+B*C**2*b*d-C**3*d-3*D*b*c*d+3*D*d**2+2*D*B*b**2*d+D*B*c*d
P=P-P.xreplace({b:B,B:b,c:C,C:c,d:D,D:d})
f=x**3+b*x**2+c*x+d;g=x**3+B*x**2+C*x+D
check('第一组 8 结式',s.resultant(f,g,x),P)
check('第一组 8 单项式数',len(s.Poly(P).terms()),34)
check('第一组 9 双齐次化',s.resultant(f+(a-1)*x**3,g+(A-1)*x**3,x),a**3*A**3*P.xreplace({b:b/a,c:c/a,d:d/a,B:B/A,C:C/A,D:D/A}))
check('第一组 26 结式及判别式',P.xreplace({B:b+3,C:c+2*b,D:d+c}),-s.discriminant(f,x))
check('第一组 28 标准形',sig1**2-sig2-sig1*(x+y)+x*y,z*z)
# 逐项比较幂和、递推、韦林公式
E=[0,*s.symbols('p q r s t v y z')]
ans=[0,-p,p**2-2*q,-p**3+3*p*q-3*r,
 p**4-4*p**2*q+4*p*r-4*E[4]+2*q**2,
 -p**5+5*p**3*q-5*p**2*r+5*p*E[4]-5*t-5*p*q**2+5*q*r,
 p**6-6*p**4*q+6*p**3*r-6*p**2*E[4]+6*p*t-6*v+9*p**2*q**2-12*p*q*r+6*q*E[4]-2*q**3+3*r*r,
 -p**7+7*p**5*q-7*p**4*r+7*p**3*E[4]-7*p*p*t+7*p*v-7*y-14*p**3*q*q+21*p*p*q*r+7*p*q**3-14*p*q*E[4]-7*p*r*r-7*q*q*r+7*q*t+7*r*E[4],
 p**8-8*p**6*q+8*p**5*r-8*p**4*E[4]+8*p**3*t-8*p*p*v+8*p*y-8*z+20*p**4*q**2-32*p**3*q*r-16*p*p*q**3+24*p*p*q*E[4]+12*p*p*r*r+24*p*q*q*r-16*p*q*t-16*p*r*E[4]+2*q**4-8*q*q*E[4]-8*q*r*r+8*q*v+8*r*t+4*E[4]**2]
for k in range(1,9):
    check(f'第一组 16 第{k}幂',ans[k],-k*E[k]-sum(E[j]*ans[k-j]for j in range(1,k)))
    val=0
    for part in s.utilities.iterables.partitions(k):
        m=sum(part.values())
        coef=(-1)**m*s.Rational(k*factorial(m-1),s.prod(factorial(j) for j in part.values()))
        val+=coef*s.prod(E[i]**j for i,j in part.items())
    check(f'第一组 27 第{k}幂',ans[k],val)
# 第二组的预解式
wt=w*w+w+1
U=x+w*y+w**2*z;V=x+w**2*y+w*z
check('第二组 2 预解式立方和',reduce_mod(U**3+V**3,wt,w),2*sig1**3-9*sig1*sig2+27*sig3)
check('第二组 3 预解式乘积',reduce_mod(U*V,wt,w),sig1**2-3*sig2)
S1=x+y+z+r;S2=sig2+r*sig1;S3=sig3+r*sig2;S4=sig3*r
H=(x-z)**2+(y-r)**2
H2=(x-y)**2+(z-r)**2;H3=(x-r)**2+(y-z)**2
t0=x-z+s.I*(y-r);tt=x-z-s.I*(y-r)
check('第二组 4 共轭的形式分量',s.I*(t0+tt)*(t0-tt)/2,H2-H3)
check('第二组 4 二次方程',t0**8-(2*H**2-4*(H2-H3)**2)*t0**4+H**4)
check('第二组 5 对称乘积',(x-y+z-r)*(x+y-z-r)*(x-y-z+r),S1**3-4*S1*S2+8*S3)
# 第三组七次与十七次单位根
def cn(j,n):return x**(j%n)+x**((-j)%n)
a1,a2,a3=[cn(j,7)for j in range(1,4)]
def cyc7(expr):return reduce_mod(reduce_mod(expr,wt,w),sum(x**i for i in range(7)),x)
tr=a1+w*a2+w*w*a3
ts=a1+w*a3+w*w*a2
check('第三组 11 七次单位根',cyc7(tr**3-7*(2+3*w)))
check('第三组 11 预解式乘积',cyc7(tr*ts-7))
check('§25 系数域反例',cyc7(ts**3-7*(2+3*w*w)))
def cyc17(expr):return reduce_mod(expr,sum(x**i for i in range(17)),x)
cs=[cn(i,17)for i in range(9)]
T=[(1,4),(2,8),(3,5),(6,7)]
A0,B0,C0,D0=[cs[i]+cs[j]for i,j in T]
for (i,j),e in zip(T,(C0,D0,B0,A0)):
    check(f'第三组 13 余弦 {i}、{j} 的乘积',cyc17(cs[i]*cs[j]-e))
for label,expr in [('AB',A0*B0+1),('CD',C0*D0+1),('PQ',(A0+B0)*(C0+D0)+4)]:
    check('第三组 12 周期积 '+label,cyc17(expr))
T17=s.sqrt(17);U17=s.sqrt(34-2*T17);V17=s.sqrt(34+2*T17)
a17=(-1+T17+U17)/4;b17=(-1+T17-U17)/4;c17=(-1-T17+V17)/4;d17=(-1-T17-V17)/4
for (i,j),v1,v2 in zip(T,(a17,b17,c17,d17),(c17,d17,b17,a17)):
    for k,sgn in [(i,1),(j,-1)]:
        error=abs(s.N((v1+sgn*s.sqrt(v1*v1-4*v2))/4-s.cos(2*s.pi*k/17),50))
        assert error < s.Float('1e-45')
        print('通过 第三组 13 余弦分支',k,'（用 50 位精度复算）')
# 第四、五组
F=t**6+6*p*t**4+9*p**2*t**2+4*p**3+27*q**2
co=-(t**4+5*p*t*t+4*p*p)/(9*q)
roots=[(t-co)/2,(-t-co)/2,co]
check('第四组 12 三次式分裂',reduce_mod(s.prod((x-j)for j in roots)-x**3-p*x-q,F,t))
check('第五组 6 降次公式',reduce_mod(co-(u*t-2*p*t*t-4*p*p)/(9*q),t**3+3*p*t+u,t))
check('第五组 8 根差',reduce_mod((3*a*a+p)*(6*p*a*a-9*q*a+4*p*p),a**3+p*a+q,a),4*p**3+27*q*q)
P,Q,R=x*y+z*r,x*z+y*r,x*r+y*z
check('第六组 2 二阶对称式',P*Q+Q*R+R*P,S1*S3-4*S4)
check('第六组 2 三阶对称式',P*Q*R,S1*S1*S4+S3*S3-4*S2*S4)
check('第六组 3 根差乘积',(P-Q)*(P-R)*(Q-R),(x-y)*(x-z)*(x-r)*(y-z)*(y-r)*(z-r))
d4=256*r**3-128*p*p*r*r+144*p*q*q*r-27*q**4+16*p**4*r-4*p**3*q*q
check('第六组 3 四次判别式',s.discriminant(x**4+p*x*x+q*x+r,x),d4)
check('第六组 3 预解三次式判别式',s.discriminant(x**3-p*x*x-4*r*x+4*p*r-q*q,x),d4)
check('第七组 6 多项式分解',(2*x*x+4*x+3)*(x*x+2*x-1),2*x**4+8*x**3+9*x*x+2*x-3)
check('第七组 7 原多项式',(x+1)*(x*x-x+2),x**3+x+2)
check('第七组 7 二次域范数',s.Matrix([[1,2],[-4,3]]).det(),11)
check('第七组 7 三维商代数范数',s.Matrix([[1,2,0],[0,1,2],[-4,-2,1]]).det(),-11)
check('第七组 7 建议三次域范数',s.Matrix([[1,2,0],[0,1,2],[-4,2,1]]).det(),-19)
check('第八组 1 通常行列式',s.Matrix([[1,2*s.I],[2*s.I,-1]]).det(),3)
check('第八组 1 变换后行列式',s.Matrix([[1,s.I],[s.I,-1]]).det())
# 检查附录1的20个排列。
rows='abcde bcdea cdeab deabc eabcd acebd cebda ebdac bdace daceb aedcb edcba dcbae cbaed baedc adbec dbeca becad ecadb cadbe'.split()
assert len(set(rows))==20 and set(rows)=={''.join('abcde'[(i*a+b)%5]for i in range(5)) for a in range(1,5)for b in range(5)}
print('通过 附录1的20个仿射排列')

# 复核中补入或改写的等式，以及正特征下的若干小素数算例。
# 探索小素数并不构成普遍证明，普遍情形见相应正文、校记或题解。
X,Y,U0,U4 = s.symbols("X Y U_0 U_4")
check("E067 六次预解方程", (X**3-U0**3)*(X**3-U4**3),
      X**6-(U0**3+U4**3)*X**3 + U0**3*U4**3)
letters=s.symbols("a_1:6")
check("E068 五个字母的降幂式",s.prod(X-h for h in letters),
      sum((-1)**j*s.symmetric_poly(j,*letters)*X**(5-j) for j in range(6)))
zz=-x-y
pp=x*y+(x+y)*zz
qq=-x*y*zz
check("E069 三对根差的平方积",((x-y)*(y-zz)*(zz-x))**2,-4*pp**3-27*qq**2)
check("第四组 9 固定根后相乘",(X-x+y)*(X-x+zz),X**2-3*X*x+3*x**2+pp)
L=t**2+p
check("第四组 9 公因子计算余式",s.rem(Y**3+p*Y+q,3*Y**2-3*t*Y+L,Y),(2*L*Y+3*q-t*L)/3)
check("第四组 10 两个三次根的差",reduce_mod((x*(1-w))**6+27*x**6,wt,w))
check("第六组 1 预解式立方差",reduce_mod(U**3-V**3-3*(w-w**2)*(x-y)*(x-z)*(y-z),wt,w))
vv=x+y-z-r
L0=x+y
M0=z+r
check("第六组 2 配对平方",vv**2,4*P+S1**2-4*S2)
check("第六组 2 第一对的积",L0*P-S3,vv*x*y)
check("第六组 2 第二对的积",S3-M0*P,vv*z*r)
check("E043 三个共轭因子的乘积",s.resultant(Y**3-2,X**2+3*Y**2,Y),X**6+108)
phi7=sum(X**j for j in range(7))
ss=X+X**2+X**4
sb=X**6+X**5+X**3
check("E081 两个七次周期的和",reduce_mod(ss+sb+1,phi7,X))
check("E081 两个七次周期的积",reduce_mod(ss*sb-2,phi7,X))
check("E085 添根与添根积的区别",reduce_mod(Y**2*Y-2,Y**3-2,Y))
# E012 的两个周期与六个不同的像，按幂指数模 7 逐一计算。
def orbit_power(e,j):
    return X**((e*pow(3,j,7))%7)
images=[reduce_mod(sum(orbit_power(i,j) for i in (1,2,4,1,6)),phi7,X) for j in range(6)]
check("E012 六个像的数目",len(set(images)),6)
check("E012 零预解式",reduce_mod(sum(w**j*m for j,m in enumerate(images)),w**2-w+1,w))
for prime in [2,3,5,7,11,13]:
    th=s.symbols(f"u0:{prime}")
    phip=sum(X**j for j in range(prime))
    weighted=sum(th[i]*X**((i*j)%prime) for i in range(prime) for j in range(1,prime))
    check(f"E082 各权之和 p={prime}",reduce_mod(weighted,phip,X),prime*th[0]-sum(th))
    # S theta_j = theta_{j+1}，比较系数模 p。
    shift=sum(j*(th[(j+1)%prime]-th[j])+th[j] for j in range(prime))
    check(f"第八组 14 平移等式 p={prime}",s.Poly(shift,*th,modulus=prime).as_expr())
    eisenstein=X**(prime-1)+sum(s.binomial(prime,j)*X**(j-1) for j in range(1,prime))
    check(f"第八组 8 二项式展开 p={prime}",X*eisenstein,(X+1)**prime-1)
