from run_native import *
import itertools
N='A3_classic_C15';S=syms(N);cmd=['STEP FRAME','BREAK SP 0xf3'];cases=[]
def poke(k,v,i=0):cmd.append(f'POKE 0x{S[k]+i:04x} 0x{v:02x}')
# All moving cases have legal initial positions, one-unit moves; direction is emulated joystick input.
# P1 test route 5 east in bottom aisle; P2 route 1 west in right middle aisle.
def hit(p,q,k):return abs((p[1]&254)-((q[1]&254)+(k==2)))<6 and abs(p[0]-q[0])<(7 if k==2 else 6)
from fractions import Fraction as F
def interval(a,b,threshold):
 if a==b:return (F(0),F(1)) if abs(a)<threshold else None
 return tuple(sorted([F(-threshold-a,b-a),F(threshold-a,b-a)]))
def continuous(old,new,k):
 # Rendered y origins are quantized; this interpolation is a mathematical comparison, not native motion.
 def delta(pos):return (pos[0][0]-pos[k][0],(pos[0][1]&254)-((pos[k][1]&254)+(k==2)))
 a,b=delta(old),delta(new);ix=interval(a[0],b[0],7 if k==2 else 6);iy=interval(a[1],b[1],6)
 if ix is None or iy is None:return False
 return max(F(0),ix[0],iy[0])<min(F(1),ix[1],iy[1]) or (abs(a[0])<(7 if k==2 else 6) and abs(a[1])<6) or (abs(b[0])<(7 if k==2 else 6) and abs(b[1])<6)

def case(label,positions,routes,key,pnew,rnew,moving=(1,2),grace=0,latched=0):
 for k,v in dict(runFlag=1,demo=0,fireInject=2,fireHeld=0,lives=3,grace=grace,latched=latched,timerFault=0,minTimer=255,scoreLo=8,scoreHi=0).items():poke(k,v)
 for i,((x,y),route) in enumerate(zip(positions,routes)):
  for k,v in [('px',x),('py',y),('route',route),('phase',11 if i==0 or i in moving else 0),('owner',i+1)]:poke(k,v,i)
 cmd.extend('STICK LEFT '+k for k in ('NOLEFT','NORIGHT','NOUP','NODOWN'))
 if key:cmd.append('STICK LEFT '+key)
 cmd.extend(['STEP FRAME','TV FRAME','RAM']);old=positions;new=[pnew,*rnew];intermediate=[pnew,*old[1:]]
 flags=[any(hit(pos[0],pos[k],k) for k in [1,2]) for pos in [old,intermediate,new]];contact=any(continuous(old,new,k) for k in (1,2));newhit=contact and grace<=1 and not latched
 cases.append(dict(label=label,old=old,expected_pos=new,flags=flags,expected_hit=newhit,expected_contact=contact,grace=grace,latched=latched))
for k in (1,2):
 for delta,key in itertools.product(range(-8,9),['LEFT','RIGHT',None]):
  x,y=(60,174) if k==1 else (100,80);step=1 if k==1 else -1;px=x+delta;dx={'LEFT':-1,'RIGHT':1,None:0}[key];pos=[(px,y),(36,26),(124,44)];pos[k]=(x,y);routes=[0,0,0];routes[k]=5 if k==1 else 1;new=list(pos[1:]);new[k-1]=(x+step,y);case(f'horizontal{k}_{delta}_{key}',pos,routes,key,(px+dx,y),new,(k,))
# Perpendicular moving encounter around top node, includes quantized parity and exact co-location.
for delta,dy in itertools.product(range(1,9),range(1,9)):
 pos=[(80,26+dy),(80-delta,26),(124,44)];case(f'perpendicular1_{delta}_{dy}',pos,[0,16,0],'UP',(80,25+dy),[(81-delta,26),(124,44)],(1,))
for delta,dy in itertools.product(range(1,9),range(1,9)):
 pos=[(80+delta,26),(36,26),(80,26+dy)];case(f'perpendicular2_{delta}_{dy}',pos,[0,0,3],'LEFT',(79+delta,26),[(36,26),(80,25+dy)],(2,))
# Perpendicular movement where one axis enters and the other leaves.
for delta,dy in itertools.product(range(1,9),range(1,9)):
 pos=[(80,26+dy),(80-delta,26),(124,44)];case(f'away1_{delta}_{dy}',pos,[0,16,0],'DOWN',(80,27+dy),[(81-delta,26),(124,44)],(1,))
for delta,dy in itertools.product(range(1,9),range(1,9)):
 pos=[(80+delta,26),(36,26),(80,26+dy)];case(f'away2_{delta}_{dy}',pos,[0,0,3],'RIGHT',(81+delta,26),[(36,26),(80,25+dy)],(2,))
# CPU/CPU exact overlap independent opposite routes, player remote: no life lost.
case('cpu_pair_overlap',[(80,152),(80,26),(80,26)],[0,17,4],None,(80,152),[(79,26),(81,26)],(1,2))
# Both rivals contact player, only one life, and grace/latch variants.
for g,l in [(0,0),(20,0),(0,1)]:case('three_overlap',[(80,26),(80,26),(80,26)],[0,17,4],None,(80,26),[(79,26),(81,26)],(1,2),g,l)
a,b,e,log=run(N,cmd,'moving_contact',180);assert len(a)==len(b)==len(cases),(len(a),len(b),len(cases),e)
for c,r,l in zip(cases,a,b):
 def get(k,n=1):return list(r[S[k]-128:S[k]-128+n]) if n!=1 else r[S[k]-128]
 pos=list(zip(get('px',3),get('py',3)));obs=dict(pos=pos,contact=get('contactDuring'),hit=get('hitNow'),lives=get('lives'),owner=get('owner',3),scoreLo=get('scoreLo'),minTimer=get('minTimer'),timerFault=get('timerFault'),raster=l);c['observed']=obs;expected=c['expected_hit'];c['pass']=pos==c['expected_pos'] and obs['contact']==c['expected_contact'] and obs['hit']==expected and obs['lives']==(2 if expected else 3) and obs['owner']==([0,2,3] if expected else [1,2,3]) and obs['scoreLo']==8 and l==262 and not obs['timerFault']
res={'cases':cases,'total':len(cases),'passed':sum(c['pass'] for c in cases),'errors':e,'minTimer':min(c['observed']['minTimer'] for c in cases),'intermediate_only':sum(c['flags']==[False,True,False] for c in cases),'continuous_interior_only':sum(c['expected_contact'] and not c['flags'][0] and not c['flags'][2] for c in cases),'old_only':sum(c['flags']==[True,False,False] for c in cases),'new_only':sum(c['flags']==[False,False,True] for c in cases)}
(D/N/'moving_contact.json').write_text(json.dumps(res,indent=2));print({k:v for k,v in res.items() if k!='cases'});print([c for c in cases if not c['pass']][:4])
