from fractions import Fraction as F
from itertools import product
import json
def interval(a,b,threshold):
 if a==b:return (F(0),F(1)) if abs(a)<threshold else None
 return tuple(sorted([F(-threshold-a,b-a),F(threshold-a,b-a)]))
def continuous(old,new,k):
 # Rendered y origins are quantized; this interpolation is a mathematical comparison, not native motion.
 def delta(pos):return (pos[0][0]-pos[k][0],(pos[0][1]&254)-((pos[k][1]&254)+(k==2)))
 a,b=delta(old),delta(new);ix=interval(a[0],b[0],7 if k==2 else 6);iy=interval(a[1],b[1],6)
 if ix is None or iy is None:return False
 return max(F(0),ix[0],iy[0])<min(F(1),ix[1],iy[1]) or (abs(a[0])<(7 if k==2 else 6) and abs(a[1])<6) or (abs(b[0])<(7 if k==2 else 6) and abs(b[1])<6)

steps=[(0,0),(1,0),(-1,0),(0,1),(0,-1)]
def flags(p,k):
 x=p[0][0]-p[k][0];y=(p[0][1]&254)-((p[k][1]&254)+(k==2));return int(abs(x)<(7 if k==2 else 6))|2*int(abs(y)<6)
count=bad=interior=0
for k,dx,dy,par,ps,rs in product((1,2),range(-10,11),range(-10,11),(0,1),steps,steps):
 old=[(80,80+par),(80+dx,80+par+dy),(80+dx,80+par+dy)];new=old.copy();new[0]=tuple(a+b for a,b in zip(old[0],ps));new[k]=tuple(a+b for a,b in zip(old[k],rs));a,b=flags(old,k),flags(new,k);got=(a|b)==3;want=continuous(old,new,k);count+=1;bad+=got!=want;interior+=want and a!=3 and b!=3
print(json.dumps(dict(cases=count,disagreements=bad,interior_only=interior)))
