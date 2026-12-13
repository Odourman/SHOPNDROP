#!/usr/bin/env python3
"""Additional intersection, schedule, event-priority and continuity ROM tests."""
import sys,collections,json,hashlib,itertools
from pathlib import Path
from health2_geometry import actor,point,contacts,expected_hit,setup,dircode
from stella_maze import WALK,neighbors,verify,score
from stella import Stella,NEUTRAL,UP,DOWN,LEFT,RIGHT
rom,core,out=sys.argv[1:4];m=Stella(core,rom,False);r=m.ram
for _ in range(20):m.step(NEUTRAL)
counts=collections.Counter();details=[];edges=[(p,q) for p in sorted(WALK) for q,_ in neighbors(p)]
D={UP:0,DOWN:1,LEFT:2,RIGHT:3};inv={i:a for a,i in D.items()}
def player_model(old,action):
 p,q,f=actor(old,0);d=old[118];queued=old[109]
 if action in D:
  new=D[action]
  if f and (new^1)==d:p,q,f,d=q,p,8-f,new;queued=255
  elif f and new==d:queued=255
  else:queued=new
 if f:
  f+=1
  if f==8:p=q;f=0
 elif queued<4:
  d=queued;queued=255
  n=next((v for v,a in neighbors(p) if D[a]==d),p)
  if n!=p:q=n;f=1
 return p,q,f,queued,d
def check(old,action,label):
 m.step(action);new=list(r);verify(new);hit=expected_hit(old,new);actual=new[18]==old[18]-1;expected=player_model(old,action);p,q,f,queued,d=expected
 assert (new[0],new[108],new[109],new[118])==(p,f,queued,d) and (not f or new[107]==q),(label,old,new,expected)
 assert actual==hit,(label,old,new,contacts(old,new));counts[label]+=1;counts['total']+=1;counts['hits']+=hit
 if hit:assert new[19]==60 and new[13]==0 and score(new)==score(old),(label,old,new)
 return new
# Shared junction: all ordered arms and phase pairs, including one or both at center.
for j in sorted(WALK):
 ns=[p for p,_ in neighbors(j)]
 for p,q in itertools.permutations(ns,2):
  for pf,rf in itertools.product(range(1,8),repeat=2):
   old=setup(r,p,j,pf,q,j,rf);check(old,NEUTRAL,'intersection_approach')
   old=setup(r,j,p,pf,q,j,rf);check(old,NEUTRAL,'intersection_departure')
  # Buffer perpendicular turn at phase7, continue without teleport across the junction.
  if dircode(p,j)!=dircode(j,q):
   old=setup(r,p,j,7,q,q,0,grace=60);n=check(old,inv[dircode(j,q)],'buffered_turn_arrival');check(n,NEUTRAL,'buffered_turn_start')
# Scheduled ticks across all stages and rival identities, player begins an edge.
for p,q in edges:
 for stage,clock in ((0,3),(4,7),(12,1)):
  for a in (p,q):
   old=setup(r,p,p,0,a,a,0,clock=clock,rival=1);r[94]=stage;old=list(r);check(old,inv[dircode(p,q)],'scheduled_start')
# Full cart contact at checkout before receipt and money contact before pickup.
for label,p,q,money in [('checkout_priority',58,59,None),('money_priority',17,16,(16,100))]:
 old=setup(r,p,q,7,q,q,0,load=4,money=money);new=check(old,NEUTRAL,label)
 assert new[18]==2 and new[13]==0 and score(new)==-150
 if money:assert new[29]==99
 details.append(dict(label=label,old=old[:32],new=new[:32]))
# Four simultaneous opponents, disjoint reservations; only one qualifying rival.
old=setup(r,57,58,3,58,57,3,load=4,others=[16,20,23]);new=check(old,NEUTRAL,'multiple_rivals');assert new[18]==2
m.close();data=dict(rom_sha256=hashlib.sha256(Path(rom).read_bytes()).hexdigest(),counts=dict(counts),details=details);Path(out).write_text(json.dumps(data,indent=2));print(json.dumps(data,indent=2))
