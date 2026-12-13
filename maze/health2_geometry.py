#!/usr/bin/env python3
"""Independent graph-space collision oracle and actual ROM RIOT fixtures.
Preserve the original nearest-tile contract; supplement simultaneous swept contact.
No RAM writes in natural campaign (separate script)."""
import sys,json,hashlib,itertools,collections
from pathlib import Path
from stella_maze import WALK,neighbors,verify,score
from stella import Stella,NEUTRAL,UP,DOWN,LEFT,RIGHT
X=(0,8,16,24,40,48,56,64)
def coords(tile):return X[tile%8],8*(tile//8)
def actor(r,i):
 return (r[0],r[107],r[108]) if not i else (r[i],r[45+i],r[49+i]&7)
def point(a):
 p,d,f=a;x,y=coords(p)
 if not f:return x,y
 u,v=coords(d);return x+(u-x)*f//8,y+(v-y)*f//8
def node(a,player=False):
 p,d,f=a
 if player and f in (3,4,5) and p//8==d//8 and {p%8,d%8}=={3,4}:return None
 return d if f>=4 else p
def swept(p0,p1,q0,q1):
 # Solve relative 2D motion for common time t, 0<t<=1. Exact integer arithmetic.
 a=tuple(x-y for x,y in zip(p0,q0));b=tuple(x-y for x,y in zip(p1,q1));v=tuple(y-x for x,y in zip(a,b))
 if not any(v):return not any(a)
 i=0 if v[0] else 1;n=-a[i];d=v[i]
 if d<0:n,d=-n,-d
 return 0<n<=d and all(x*d+y*n==0 for x,y in zip(a,v))
def contacts(old,new):
 p0,p1=actor(old,0),actor(new,0)
 return [i for i in range(1,5) if node(p1,True)==node(actor(new,i)) or swept(point(p0),point(p1),point(actor(old,i)),point(actor(new,i)))]
def expected_hit(old,new):return bool(old[19]<=1 and contacts(old,new))
def dircode(a,b):return {-8:0,8:1,-1:2,1:3}[b-a]
def encoded(a,b,f):return 0 if not f else f+(8 if b-a==8 else 16 if b-a==-8 else 0)
def setup(r,p,q,pf,a,b,rf,life=3,grace=0,load=0,clock=1,rival=1,others=None,money=None):
 # Three unrelated stationary rivals; exclude both endpoints and checkout/stock when possible.
 other=iter(others or sorted(WALK-{p,q,a,b,59},key=lambda k:(abs(k//8-p//8)+abs(k%8-p%8),k),reverse=True)[:3]);r[0]=p
 for i in range(1,5):
  x=a if i==rival else next(other);r[i]=x;r[45+i]=b if i==rival and rf else x;r[49+i]=encoded(a,b,rf) if i==rival else 0
 for j in range(8):r[5+j]=0 if j<load else 255
 for j in range(5):r[13+j]=load if not j else 0;r[85+j]=255
 r[18]=life;r[19]=grace;r[20]=clock;r[21]=0x50;r[22]=1;r[23]=1;r[111]=0;r[29]=0;r[30]=0;r[31]=0;r[83]=0xA7;r[84]=0;r[94]=0
 r[107]=q if pf else p;r[108]=pf;r[109]=255;r[110]=node((p,q,pf),True) if node((p,q,pf),True)!=None else 255;r[118]=dircode(p,q) if p!=q else 0
 if money:r[28],r[29]=money
 return list(r)
def run():
 rom,core,out=sys.argv[1:4];m=Stella(core,rom,False);r=m.ram
 for _ in range(20):m.step(NEUTRAL)
 counts=collections.Counter();failures=[];edges=[(p,q) for p in sorted(WALK) for q,_ in neighbors(p)]
 def trial(label,p,q,pf,a,b,rf,action=NEUTRAL,**kw):
  old=setup(r,p,q,pf,a,b,rf,**kw);m.step(action);new=list(r);hit=expected_hit(old,new);actual=new[18]==old[18]-1
  counts['cases']+=1;counts[label]+=1;counts['expected_hit']+=hit;counts['actual_hit']+=actual
  if hit!=actual or actual and (new[19]!=60 or new[13] or score(new)!=score(old)):
   if len(failures)<30:failures.append(dict(label=label,p=actor(old,0),q=actor(old,kw.get('rival',1)),old=old[:32],new=new[:32],after=[actor(new,i) for i in range(5)],expected=hit,actual=actual,contact=contacts(old,new),action=action))
   counts['mismatch']+=1
  verify(new)
 for p,q in edges:
  # Every oriented legal edge; all 49 in-transit phase pairs, opposing and same direction.
  for pf,rf in itertools.product(range(1,8),repeat=2):
   trial('opposite',p,q,pf,q,p,rf)
   trial('same_direction',p,q,pf,p,q,rf)
   # Physical player reversal, against either direction of the rival.
   reverse={-8:DOWN,8:UP,-1:RIGHT,1:LEFT}[q-p]
   trial('reverse_opposite',p,q,pf,q,p,rf,reverse)
   trial('reverse_same',p,q,pf,p,q,rf,reverse)
  for pf in range(1,8):
   for a in (p,q):trial('stationary_rival',p,q,pf,a,a,0)
  for rf in range(1,8):
   for a in (p,q):trial('stationary_player',a,a,0,p,q,rf)
  # Isolated rule boundaries, varied rival, phase clocks and cargo/lives.
  for j in range(1,5):
   trial('grace_expiry',p,q,3,q,p,3,grace=1,rival=j,load=4)
   trial('grace_protected',p,q,3,q,p,3,grace=2,rival=j,load=4)
   trial('last_life',p,q,3,q,p,3,life=1,rival=j,load=4)
  for a,b in edges:
   if {a,b}.isdisjoint((p,q)) and min(abs(p%8-a%8)+abs(p//8-a//8),abs(q%8-b%8)+abs(q//8-b//8))<=1:
    trial('disjoint_edges',p,q,3,a,b,3)
 m.close();data={'rom_sha256':hashlib.sha256(Path(rom).read_bytes()).hexdigest(),'oriented_edges':len(edges),'counts':dict(counts),'failures':failures};Path(out).write_text(json.dumps(data,indent=2));print(json.dumps(data,indent=2));assert not counts['mismatch'],counts
if __name__=='__main__':run()
