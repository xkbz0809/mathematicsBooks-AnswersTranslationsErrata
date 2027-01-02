from itertools import product
rows=[]
for x,y,z in product((0,1),repeat=3):
 def I(x,y):return not x or y
 pairs=[(x or y,y or x),(x and y,y and x),(not not x,x),((x or y)or z,x or(y or z)),((x and y)and z,x and(y and z)),((x and y)or z,(x or z) and (y or z)),((x or y)and z,(x and z) or (y and z)),(not(x or y), not x and not y),(not(x and y), not x or not y),(x or x,x),(x and x,x)]
 assert all(a==b for a,b in pairs)
 rows.append(''.join(str(int(a)) for a,b in pairs))
 r=[x or not x,I(x,x and y),I(y,x) or x,I((x and y)==(y or z),not y),not((x and y)==(x and (y or z))),I(x and y,z)==(x or (y and z)),I(I(I(x,y),I(y,z)),I(x,z))]
 assert r==[1,I(x,y),I(y,x),not(x and y),x and z and not y,(x or y) and I(y,z),I(x,y or z)]
 a=(x or y) and (not x or not y)
 assert ((z and not a)or (not z and a))==(x+y+z)%2
 print(x,y,z,rows[-1],''.join(map(str,map(int,r))))
print([''.join(c) for c in zip(*rows)])
