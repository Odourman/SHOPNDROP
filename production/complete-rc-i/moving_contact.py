from campaign import *
import itertools
from fractions import Fraction as F
cmd=['STEP FRAME','STEP FRAME','BREAK SP 0xf3'];cases=[]
def hit(p,q,k):return abs((p[1]&254)-((q[1]&254)+(k==2)))<6 and abs(p[0]-q[0])<(7 if k==2 else 6)
def interval(a,b,threshold):
 if a==b:return (F(0),F(1)) if abs(a)<threshold else None
 return tuple(sorted([F(-threshold-a,b-a),F(threshold-a,b-a)]))
def continuous(old,new,k):
 def delta(pos):return (pos[0][0]-pos[k][0],(pos[0][1]&254)-((pos[k][1]&254)+(k==2)))
 a,b=delta(old),delta(new);ix=interval(a[0],b[0],7 if k==2 else 6);iy=interval(a[1],b[1],6)
 if ix is None or iy is None:return False
 return max(F(0),ix[0],iy[0])<min(F(1),ix[1],iy[1]) or (abs(a[0])<(7 if k==2 else 6) and abs(a[1])<6) or (abs(b[0])<(7 if k==2 else 6) and abs(b[1])<6)
def case(label,positions,routes,key,pnew,rnew,moving=(1,2),grace=0,latched=0):
 for k,v in dict(mode=0,fireHeld=0,lives=3,grace=grace,latched=latched,timerFault=0,minTimer=255,scoreLo=8,scoreHi=0,turnReq=255,turnTime=0,moving=0,soundTime=0,lastEvent=0,frame=0).items():cmd.append(poke(k,v))
 for i,((x,y),route) in enumerate(zip(positions,routes)):
  for k,v in [('px',x),('py',y),('route',route),('phase',11 if i==0 or i in moving else 0),('owner',i+1),('cargo',1)]:cmd.append(poke(k,v,i))
 cmd.extend(stick(key));cmd.extend(frame);old=positions;new=[pnew,*rnew];intermediate=[pnew,*old[1:]]
 assert all(p in legal for p in old+new),(label,old,new)
 flags=[any(hit(pos[0],pos[k],k) for k in [1,2]) for pos in [old,intermediate,new]];contact=any(continuous(old,new,k) for k in (1,2));newhit=contact and grace<=1 and not latched
 cases.append(dict(label=label,old=old,expected_pos=new,flags=flags,expected_hit=newhit,expected_contact=contact,grace=grace,latched=latched))
for k in (1,2):
 for delta,key in itertools.product(range(-8,9),['LEFT','RIGHT',None]):
  x,y=40,174;step=1 if k==1 else -1;px=x+delta;dx={'LEFT':-1,'RIGHT':1,None:0}[key];pos=[(px,y),(140,40),(140,40)];pos[k]=(x,y);routes=[0,7,7];routes[k]=17 if k==1 else 16;new=list(pos[1:]);new[k-1]=(x+step,y);case(f'horizontal{k}_{delta}_{key}',pos,routes,key,(px+dx,y),new,(k,))
for delta,dy in itertools.product(range(1,9),range(1,9)):
 pos=[(100,98+dy),(100-delta,98),(140,40)];case(f'perpendicular1_{delta}_{dy}',pos,[0,10,7],'UP',(100,97+dy),[(101-delta,98),(140,40)],(1,))
 pos=[(100+delta,98),(140,40),(100,98+dy)];case(f'perpendicular2_{delta}_{dy}',pos,[0,7,10],'LEFT',(99+delta,98),[(140,40),(100,97+dy)],(2,))
 pos=[(100,98+dy),(100-delta,98),(140,40)];case(f'away1_{delta}_{dy}',pos,[0,10,7],'DOWN',(100,99+dy),[(101-delta,98),(140,40)],(1,))
 pos=[(100+delta,98),(140,40),(100,98+dy)];case(f'away2_{delta}_{dy}',pos,[0,7,10],'RIGHT',(101+delta,98),[(140,40),(100,97+dy)],(2,))
case('cpu_pair_overlap',[(60,174),(100,98),(100,98)],[0,9,11],None,(60,174),[(99,98),(101,98)],(1,2))
for g,l in [(0,0),(20,0),(0,1)]:case('three_overlap',[(100,98),(100,98),(100,98)],[0,9,11],None,(100,98),[(99,98),(101,98)],(1,2),g,l)
a,b,e=run(cmd,'moving_contact',180);assert len(a)==len(b)==len(cases),(len(a),len(b),len(cases),e)
for c,r,l in zip(cases,a,b):
 o=sample(r,l);pos=list(zip(o['px'],o['py']));c['observed']=o;c['pass']=pos==c['expected_pos'] and o['contactDuring']==c['expected_contact'] and o['hitNow']==c['expected_hit'] and o['lives']==(2 if c['expected_hit'] else 3) and o['owner']==([0,2,3] if c['expected_hit'] else [1,2,3]) and o['scoreLo']==8 and l==262 and not o['timerFault'] and o['minTimer']>1
res=dict(total=len(cases),passed=sum(c['pass'] for c in cases),minTimer=min(c['observed']['minTimer'] for c in cases),errors=e,continuous_interior_only=sum(c['expected_contact'] and not c['flags'][0] and not c['flags'][2] for c in cases),failures=[c for c in cases if not c['pass']][:5]);(D/'moving_contact.json').write_text(json.dumps(dict(summary=res,cases=cases),indent=2));print(res)
